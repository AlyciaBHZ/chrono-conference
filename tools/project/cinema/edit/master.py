"""Shared 48 kHz chapter clock for the ten-module feature."""
from pathlib import Path
import json
import math

from common import SEED, WORK, read_json
from edit import bounds, modules, nearest, update_captions

ZH = [
    '序幕：有血有肉与品味觉醒', '空间数字世界：念起成界',
    'NyxID 深度篇：无处不在的连接、持久记忆与鲜活灵魂',
    'heca + Ornn 深度篇：海量开发设备互联与多 CLI 协同交响',
    '现实世界全天候守护', '九大 AI 岗位、星潮剧场与轨道跃迁',
    '星穹轨道空间站与真值星空深度导览', '群星四座原创丰碑',
    '交互式数学专著：从四色定理框到实时实验室', '终幕：太极合璧，想象力是最后的疆界',
]
POLARITY = ['daylight']*5 + ['daylight-to-deep-space','deep-space','deep-space','deep-space','taiji']


def writejson(path, obj):
    tmp = path.with_suffix('.partial.json')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    tmp.replace(path)


def tc(seconds):
    h, ms = divmod(math.floor(seconds*1000+.5), 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms,1000)
    return f'{h:02d}:{m:02d}:{s:02d}.{ms:03d}'


def chapters():
    rows = []
    position = 0
    books = update_captions(read_json(SEED/'books/m09-timeline.json'))
    for i, source in enumerate([*modules()[:8],books,modules()[-1]]):
        n = nearest(source['duration_samples']) if i==8 else bounds(source)[1]
        cues = []
        for cue in source['cues']:
            if cue.get('effective_speed_factor',1) != 1 or cue.get('raw_tts_speed',1) != 1:
                raise ValueError('Expected original-speed narration in '+cue['id'])
            a,b = cue['start_sample'],cue['end_sample']
            if not 0 <= a < b <= n*1600:
                raise ValueError('Cue outside chapter: '+cue['id'])
            if i==8:
                first,last = nearest(a),nearest(b)
            else:
                start = bounds(source)[0]
                first = nearest(cue['global_start_sample'])-start
                last = nearest(cue['global_end_sample'])-start
            cues.append(dict(id=cue['id'],en=cue['en'],zh=cue['zh'],start=a,end=b,
                             start_frame=first,end_frame_exclusive=last,speed=1.0))
        rows.append(dict(id=f'M{i+1:02d}',title_en=source['title'],title_zh=ZH[i],polarity=POLARITY[i],
                         start_frame=position,end_frame_exclusive=position+n,frame_count=n,cues=cues))
        position += n
    return rows


def chapter_files(folder, rows):
    lines = ['WEBVTT','']
    meta = [';FFMETADATA1','title=The Age of Shared Glory']
    for row in rows:
        a,b = row['start_frame'],row['end_frame_exclusive']
        title = row['title_en']
        lines.extend([row['id'],tc(a/30)+' --> '+tc(b/30),title+' | '+row['title_zh'],''])
        escaped = title.replace('\\','\\\\').replace('=','\\=').replace('#','\\#').replace(';','\\;')
        meta.extend(['[CHAPTER]','TIMEBASE=1/48000',f'START={a*1600}',f'END={b*1600}',f"title={row['id']} · {escaped}"])
    (folder/'chapters.vtt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (folder/'chapters.ffmeta').write_text('\n'.join(meta)+'\n',encoding='utf-8')
