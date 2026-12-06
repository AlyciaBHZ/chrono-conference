"""Render a silent plate. Run with Python 3.12, skia-python, numpy and Pillow."""
from studio import ROOT,Art
from importlib import import_module
from PIL import Image
import sys, subprocess

CLIPS={
 'hub':('m03_ui01_everywhere_surfaces',24),
 'persona':('m03_ui02_memory_persona_soul',30),
 'mission':('m03_ui03_workflow_learning_revoke',28),
 'fleet':('m04_ui01_fleet_32_hosts',24),
 'canvas':('m04_ui02_canvas_27_cli_collab',32),
 'registry':('m04_ui03_ornn_163_portable_skills',22)}

def render(key,seconds=None):
    slug,duration=CLIPS[key]; out=ROOT/slug[:3]
    out.mkdir(parents=True, exist_ok=True)
    a=Art(); frame=import_module(key).draw
    if seconds is not None:
        frame(a,seconds); path=ROOT/'.work'/f'{key}-{seconds}.jpg'
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(a.pix[:,:,:3]).save(path,quality=95)
        return
    path=out/(slug+'.partial.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-framerate','30','-i','-','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p,setsar=1','-filter_threads','3','-c:v','libx264','-threads','6','-preset','fast','-crf','15','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i in range(duration*30):
            frame(a,i/30)
            enc.stdin.write(memoryview(a.pix))
        enc.stdin.close()
        if enc.wait(): raise RuntimeError('Video encoding failed')
    path.replace(out/(slug+'.mp4'))
    print(slug,duration*30,flush=True)

if __name__=='__main__':
    if len(sys.argv) == 1:
        for clip in CLIPS:
            render(clip)
    else:
        render(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else None)
