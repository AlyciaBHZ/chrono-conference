"""Cut the 74.5-second teaser directly on the fixed v12 narration clock."""
import os
from pathlib import Path
import subprocess

import cv2
import numpy as np

import assemble as ref
import books_shot
from common import SEED, WORK, read_json
from edit import aperture, band, caption, compose, nearest, orbital_palette, track_ui, update_captions
from qa import ff, measure
from trailer_final import finish

# Intervals use final picture frames. Source offsets are native 30 Hz frames.
MONTAGE = (
    (109,'entry',138), (176,'c02',0), (264,'entry',309),
    (345,'c02',150), (422,'arena',30), (484,'lobby3',42),
    (569,'hub',87), (726,'persona',155), (793,'lobby4',38),
    (894,'fleet',86), (1012,'canvas',110), (1126,'registry',73),
    (1202,'bay',42), (1295,'ops',53), (1354,'ascent',380),
    (1422,'orbit',24), (1487,'o1',85), (1560,'ui06',230),
    (1675,'o2',137), (1808,'o4',327),
)


def picture_frames(config):
    start = 0
    if MONTAGE[-1][0] != config['books_start_frame'] or config['books_frames'] != 289:
        raise ValueError('Books insert differs from the final v12 picture clock')
    if config['frame_count'] != 2235 or config['hold_start_frame'] != 2145:
        raise ValueError('Unexpected final teaser clock')
    for end,key,first in MONTAGE:
        reader = ref.Reader(key)
        try:
            if first+end-start > reader.n:
                raise ValueError(f'Teaser cut exceeds {key}')
            for i in range(end-start):
                frame = reader.frame(first+i)
                if key in ('hub','persona','fleet','canvas','registry'):
                    frame = track_ui(frame,True,.24*(i-(end-start-1)/2))
                elif key in ('c02','ui06','o1','o2','o4'):
                    if key in ('o1','o2','o4'):
                        frame = orbital_palette(frame)
                    frame = aperture(frame,key=='c02')
                else:
                    frame = frame.copy()
                yield frame
        finally:
            reader.c.release()
        start = end
    yield from books_shot.frames()
    start += config['books_frames']
    shot = ref.Shot((config['frame_count'],'entry',19,23.6,'final',0),start)
    yy,xx = np.ogrid[-83:84,-83:84]
    radius = np.sqrt(xx*xx+yy*yy)
    halo = np.maximum(0,1-np.abs(radius-42)/36)
    light = np.uint8(halo[:,:,None]*[56,35,13])
    try:
        for index in range(start,config['frame_count']):
            frame = compose(shot,index)
            region = frame[407:574,877:1044]
            intensity = min(1,(index-start+1)/(config['hold_start_frame']-start))
            cv2.add(region,np.uint8(light*intensity),dst=region)
            yield frame
    finally:
        for reader in (shot.r,shot.orbit,shot.gal):
            reader.c.release()


def build():
    output = WORK/'edit/trailer'
    output.mkdir(parents=True,exist_ok=True)
    config = update_captions(read_json(SEED/'trailer/edit.json'))
    if len(config['cues']) != 13 or any(cue['speed']!=1 for cue in config['cues']):
        raise ValueError('Expected the 13 original-speed teaser cue windows')
    frames = config['frame_count']
    captions = [None]*frames
    for cue in config['cues']:
        start, end = nearest(cue['start']),nearest(cue['end'])
        if not (0<=start<end<=frames) or any(captions[start:end]):
            raise ValueError(f"Invalid teaser cue window {cue['id']}")
        captions[start:end] = [caption(cue['zh'],cue['en'])[0]]*(end-start)

    premix = Path(os.environ.get('CINEMA_TRAILER_MIX', SEED/'trailer/teaser-premix.wav'))
    levels = measure(premix)
    audio = output/'new.m4a'
    ff('-i',premix,'-af',f"volume={-14-float(levels['input_i'])}dB,"
       'alimiter=limit=0.815:level=0:attack=5:release=60:latency=1',
       '-c:a','aac','-ar','48000','-ac','2','-b:a','256k','-movie_timescale','48000',audio)
    base = 'launch-keynote_viral-teaser-2026_'
    hd = output/(base+'1080p.mp4')
    temporary = hd.with_suffix('.partial.mp4')
    flags = ['-c:v','libx264','-preset','veryfast','-crf','15','-threads','5',
             '-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-color_range','tv','-c:a','copy','-metadata:s:a:0','language=eng','-movflags','+faststart',
             '-video_track_timescale','48000','-movie_timescale','48000']
    args = ['ffmpeg','-v','error','-nostdin','-xerror','-y','-f','rawvideo','-pix_fmt','bgr24',
            '-s','1920x818','-r','30','-i','pipe:0','-i',audio,'-map','0:v','-map','1:a',
            '-filter_threads','2','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1',
            *flags,temporary]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as encoder:
        count = 0
        for index,frame in enumerate(picture_frames(config)):
            if index < config['books_start_frame']+config['books_frames']:
                band(frame)
            if layer := captions[index]:
                ref.paint(frame,layer)
            encoder.stdin.write(np.ascontiguousarray(frame).data)
            count += 1
        encoder.stdin.close()
        if encoder.wait() or count != frames:
            raise RuntimeError(f'Teaser encoder wrote {count} of {frames} intended frames')
    temporary.replace(hd)
    finish(hd,output/(base+'720p.mp4'),flags,config)


if __name__=='__main__':
    build()
