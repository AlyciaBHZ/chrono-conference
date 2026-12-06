from pathlib import Path
import os,json,subprocess as sp,hashlib,re,numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
from common import WORK, SEED, font, read_json
from qa import ff, verify, measure
from master import writejson

D=WORK/'edit/trailer'
cfg=read_json(SEED/'trailer/edit.json')
old=SEED/'trailer/picture.mp4'
select='not('+'+'.join(f'between(n,{a},{b-1})' for a,b in cfg['drops_old_frame_intervals'])+')'
filter=f"[0:v:0]split=2[before][after];[before]trim=end_frame={cfg['old_cut']},select='{select}',setpts=N/(30*TB)[pre];[1:v]setpts=N/(30*TB)[books];[after]trim=start_frame={cfg['old_cut']},setpts=N/(30*TB)[end];[pre][books][end]concat=n=3:v=1:a=0,setpts=N/(30*TB),setsar=1[v]"
base='launch-keynote_viral-teaser-2026_'
hd=D/(base+'1080p.mp4');web=D/(base+'720p.mp4')
flags=['-c:v','libx264','-preset','fast','-crf','15','-threads','8','-pix_fmt','yuv420p','-r','30','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','copy','-metadata:s:a:0','language=eng','-movflags','+faststart','-video_track_timescale','48000','-movie_timescale','48000']
ff('-threads','4','-i',old,'-i',D/'books-sequence.mp4','-i',D/'new.m4a','-filter_complex_threads','3','-filter_complex',filter,'-map','[v]','-map','2:a:0',*flags,hd)
ff('-threads','4','-i',hd,'-map','0:v:0','-map','0:a:0','-filter_threads','3','-vf','scale=1280:546:flags=lanczos,setsar=1',*flags,web)
checks={label:verify(file,width,height,cfg['frame_count'],scan=True)
        for label,file,width,height in [('1080p',hd,1920,818),('720p',web,1280,546)]}
levels=measure(hd)
assert -15<=float(levels['input_i'])<=-13 and float(levels['input_tp'])<-1,levels
writejson(D/'trailer-manifest.json',dict(formats=checks,loudness=levels))
