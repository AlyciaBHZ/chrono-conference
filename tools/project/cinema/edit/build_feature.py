"""Assemble the ten v12 chapters with the original reflected music handles."""
import subprocess as sp
import numpy as np

from common import WORK
from edit import module_audio
from master import chapter_files, chapters, writejson
from qa import ff, measure, probe, verify


def mix_chapters(audios, rows):
    mixed = np.concatenate(audios)
    at = 0
    half = 960
    angle = np.linspace(0,np.pi/2,half*2)[:,None]
    for left,right,row,next_row in zip(audios,audios[1:],rows,rows[1:]):
        if any(cue['end']>len(left)-half for cue in row['cues']):
            raise ValueError(f"Chapter edge overlaps narration in {row['id']}")
        at += len(left)
        if next_row['id']=='M10':
            # End the join on the Books side so Taiji starts on its first source sample.
            phase = np.linspace(0,np.pi/2,half)[:,None]
            mixed[at-half:at] = left[-half:]*np.cos(phase)+right[half-1::-1]*np.sin(phase)
            continue
        outgoing = np.concatenate((left[-half:],left[-2:-half-2:-1]))
        incoming = np.concatenate((right[half:0:-1],right[:half]))
        mixed[at-half:at+half] = outgoing*np.cos(angle)+incoming*np.sin(angle)
    return mixed


def build():
    work = WORK/'edit'
    destination = work/'feature'
    destination.mkdir(parents=True, exist_ok=True)
    rows = chapters()
    frames = rows[-1]['end_frame_exclusive']
    if frames != 29354 or sum(len(r['cues']) for r in rows) != 105:
        raise ValueError('Seed timing differs from the ten-module v12 master')
    chapter_files(destination,rows)
    audios = []
    concat = ['ffconcat version 1.0']
    configs = set()
    for index,row in enumerate(rows,1):
        mid = row['id']
        picture = work/(mid+'.picture.mp4')
        normalized = destination/(mid+'.pic.mp4')
        ff('-i',picture,'-an','-c:v','copy','-bsf:v','h264_redundant_pps','-video_track_timescale','48000',normalized)
        configs.add(probe(normalized)['streams'][0]['extradata_hash'])
        concat.extend([f"file '{normalized.name}'",f"duration {row['frame_count']/30:.9f}"])
        samples = row['frame_count']*1600
        raw = sp.check_output(['ffmpeg','-nostdin','-v','error','-i',module_audio(10 if index==9 else 9 if index==10 else index),
                               '-f','f32le','-ac','2','-ar','48000','-'])
        wave = np.frombuffer(raw,dtype='<f4').reshape(-1,2)
        delta = samples-len(wave)
        if abs(delta)>800 or (delta<0 and any(cue['end']>samples for cue in row['cues'])):
            raise ValueError('Audio and picture differ at '+mid)
        audios.append(np.pad(wave,((0,delta),(0,0)),mode='reflect') if delta>0 else wave[:samples])
        details = verify(work/'modules'/(mid+'.mp4'),1920,818,row['frame_count'])
        row.update(details,start_s=row['start_frame']/30,end_s=row['end_frame_exclusive']/30,
                   audio_adjustment_samples=delta)
    if len(configs)!=1:
        raise ValueError('Chapter AVC configurations differ')
    (destination/'pics.txt').write_text('\n'.join(concat)+'\n',encoding='utf-8')
    mixed = mix_chapters(audios, rows)
    mixed.astype('<f4',copy=False).tofile(destination/'mix.f32')
    ff('-f','f32le','-ar','48000','-ac','2','-i',destination/'mix.f32','-c:a','pcm_s24le',destination/'mix.wav')
    ff('-i',destination/'mix.wav','-c:a','aac','-ar','48000','-b:a','384k','-movie_timescale','48000',destination/'mix.m4a')
    flags = ['-movie_timescale','48000','-video_track_timescale','48000','-movflags','+faststart','-metadata:s:a:0','language=eng']
    hd = destination/'launch-keynote_feature-2026_1080p.mp4'
    web = destination/'launch-keynote_feature-2026_720p.mp4'
    ff('-f','concat','-auto_convert','0','-safe','0','-i',destination/'pics.txt','-i',destination/'mix.m4a',
       '-f','ffmetadata','-i',destination/'chapters.ffmeta',
       '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-c','copy',*flags,hd)
    ff('-threads','6','-i',hd,'-map','0:v','-map','0:a','-map_chapters','0','-filter_threads','3',
       '-vf','scale=1280:546:flags=lanczos,setsar=1','-c:v','libx264','-preset','veryfast','-threads','8',
       '-crf','16','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709',
       '-color_trc','bt709','-c:a','copy',*flags,web)
    levels = measure(hd)
    if not (-14.8 <= float(levels['input_i']) <= -13.2 and float(levels['input_tp']) < -1.2):
        raise ValueError(f'Feature loudness is outside the v12 window: {levels}')
    report = {
        label:verify(path,width,height,frames,chapters=10,scan=True)
        for label,path,width,height in [('1080p',hd,1920,818),('720p',web,1280,546)]
    }
    writejson(destination/'feature-manifest.json',dict(
        modules=rows,feature=report,frame_count=frames,duration_s=frames/30,loudness=levels))


if __name__ == '__main__':
    build()
