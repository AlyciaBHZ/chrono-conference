"""Rebuild the v12 library chapter on its original 30 Hz edit clock."""
import os
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw
from common import SEED, WORK, font, label_count, media, metric, read_json
from edit import band, caption, module_audio, mux_module, nearest, orbital_palette, track_ui, update_captions
import assemble as ref

# Each source and destination interval is half-open and measured in frames.
CUTS = (
    ('o4',84,480,0,396),
    ('m09_ui01',0,180,396,611), ('m09_ui01',180,360,611,1321),
    ('m09_ui01',360,492,1321,1527), ('m09_ui01',492,720,1527,1935),
    ('m09_ui01',720,960,1935,2403),
    ('m09_ui02',0,390,2403,2827), ('m09_ui02',390,780,2827,3164),
    ('m09_ui02',780,1140,3164,3588),
    ('m09_ui03',0,420,3588,4072), ('m09_ui03',420,660,4072,4445),
    ('m09_ui03',660,900,4445,4806),
)


def callout(key, label):
    im = Image.new('RGBA',(1920,818))
    draw = ImageDraw.Draw(im)
    title = f"{label_count(metric('books',key))}  {label}"
    draw.rounded_rectangle((25,604,332,659),radius=8,fill=(8,24,41,230),outline='#426077')
    face = font(18,'mono')
    while draw.textlength(title,font=face)>285:
        face=font(face.size-1,'mono')
    draw.text((36,632),title,font=face,fill='#E8F8FF',anchor='lm')
    return ref.ready(im)


def render():
    timing = update_captions(read_json(SEED/'books/m09-timeline.json'))
    n = nearest(timing['duration_samples'])
    if n != CUTS[-1][-1]:
        raise ValueError(f'M09 needs {CUTS[-1][-1]} frames on the v12 timeline, got {n}')
    captions = np.full(n,-1)
    layers = []
    for index,cue in enumerate(timing['cues']):
        captions[nearest(cue['start_sample']):nearest(cue['end_sample'])] = index
        layers.append(caption(cue['zh'],cue['en'])[0])
    badges = {
        2:callout('books','MONOGRAPHS'), 3:callout('lean_verified','LEAN-VERIFIED BOXES'),
        6:callout('labs','INTERACTIVE LABS'), 7:callout('experiment_cards','EXPERIMENT CARDS'),
        8:callout('films','FILMS'),
    }
    folder = WORK/'edit'
    folder.mkdir(parents=True,exist_ok=True)
    path = folder/'M09.picture.mp4'
    tmp = path.with_suffix('.partial.mp4')
    args = ['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x818',
            '-framerate','30','-i','pipe:0','-an','-filter_threads','1','-vf',
            'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',
            '-c:v','libx264','-preset','veryfast','-crf','15','-threads','3','-g','60',
            '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-video_track_timescale','48000','-movie_timescale','48000',tmp]
    try:
        with subprocess.Popen(args,stdin=subprocess.PIPE) as encoder:
            for index,(key,first,last,start,end) in enumerate(CUTS):
                clip = ref.Reader(key)
                try:
                    if last > clip.n:
                        raise ValueError(f'M09 source {key} has {clip.n} frames and needs {last}')
                    for frame in range(start,end):
                        local = frame-start
                        shot = clip.sample(first + (last-first-1)*local/max(1,end-start-1))
                        if index==0:
                            img=orbital_palette(shot[125:943]).copy()
                            tail=img
                        else:
                            img=track_ui(shot,False,(local-(end-start-1)/2)*.12)
                            if index==1 and local<21:
                                img=ref.mix(tail,img,ref.smooth((local+1)/21))
                            if index in badges:
                                ref.paint(img,badges[index])
                        band(img)
                        cue = captions[frame]
                        if cue>=0:
                            ref.paint(img,layers[cue])
                        encoder.stdin.write(np.ascontiguousarray(img).data)
                finally:
                    clip.c.release()
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError('M09 encoder failed')
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    mux_module(path,module_audio(10),'M09',timing,n)


if __name__ == '__main__':
    render()
