"""Export and check both deliveries of the rendered teaser."""
from master import writejson
from qa import ff, measure, verify


def finish(hd, web, flags, config):
    temporary = web.with_suffix('.partial.mp4')
    ff('-threads','4','-i',hd,'-map','0:v','-map','0:a','-filter_threads','3',
       '-vf','scale=1280:546:flags=lanczos,setsar=1',*flags,temporary)
    temporary.replace(web)
    frames = config['frame_count']
    formats = {label:verify(path,w,h,frames,scan=True)
               for label,path,w,h in (('1080p',hd,1920,818),('720p',web,1280,546))}
    loudness = measure(hd)
    if not -14.8 <= float(loudness['input_i']) <= -13.2 or float(loudness['input_tp']) >= -1.2:
        raise ValueError(f'Teaser loudness outside delivery limits: {loudness}')
    cues = [{key:cue[key] for key in ('id','start','end','en','zh','speed')} for cue in config['cues']]
    writejson(hd.parent/'trailer-manifest.json',dict(formats=formats,loudness=loudness,cues=cues,
              books_start_frame=config['books_start_frame'],books_frames=config['books_frames']))
