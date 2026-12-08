"""Validate encoded timing, streams and decoded pixels."""
from fractions import Fraction
import hashlib
import json
import re
import subprocess


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def ff(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-xerror', *map(str,args)], check=True)


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format',
        '-show_chapters', '-show_data_hash', 'sha256', '-of', 'json', path,
    ]))


def measure(path):
    result = subprocess.run(
        ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0',
         '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        stderr=subprocess.PIPE, text=True, check=True,
    )
    return json.loads(result.stderr[result.stderr.rindex('{'):result.stderr.rindex('}')+1])


def verify(path, width, height, frames, audio=True, chapters=None, scan=False, info=None):
    data = info if info is not None else probe(path)
    video = next(s for s in data['streams'] if s['codec_type']=='video')
    expected = (width, height, str(frames), '30/1', '30/1', 'yuv420p', 'bt709')
    fields = ('width','height','nb_frames','avg_frame_rate','r_frame_rate','pix_fmt','color_space')
    if tuple(video.get(key) for key in fields) != expected:
        raise ValueError(f'Unexpected video contract for {path}: {video}')
    tracks = [s for s in data['streams'] if s['codec_type']=='audio']
    if audio:
        if len(tracks) != 1 or any(tracks[0].get(k) != v for k,v in
                                   [('codec_name','aac'),('sample_rate','48000'),('channels',2)]):
            raise ValueError(f'Expected stereo AAC at 48 kHz in {path}')
        samples = int(tracks[0]['duration_ts']) * Fraction(tracks[0]['time_base']) * 48000
        if abs(samples-frames*1600) > 1:
            raise ValueError(f'Audio length {samples} differs from {frames*1600} samples in {path}')
    elif tracks:
        raise ValueError(f'Expected a silent plate in {path}')
    if chapters is not None and len(data['chapters']) != chapters:
        raise ValueError(f'Expected {chapters} chapters in {path}')
    report = dict(file=path.name,sha256=digest(path),width=width,height=height,frame_count=frames,
                  frame_rate='30/1',bytes=path.stat().st_size,duration_s=frames/30)
    if scan:
        run = subprocess.run([
            'ffmpeg','-nostdin','-hide_banner','-nostats','-loglevel','info','-threads','3','-i',path,
            '-map','0:v:0','-an','-filter_threads','2','-vf','blackframe=amount=98:threshold=23',
            '-c:v','rawvideo','-threads','2','-fps_mode','passthrough',
            '-enc_time_base','1/48000','-f','framehash','-hash','md5','-',
        ],capture_output=True,text=True,check=True)
        rows = [line.split(',') for line in run.stdout.splitlines() if line and not line.startswith('#')]
        if len(rows)!=frames or any(int(row[2])!=n*1600 or int(row[3])!=1600 for n,row in enumerate(rows)):
            raise ValueError(f'Decoded frame cadence differs in {path}')
        black = re.findall(r'Parsed_blackframe[^\n]+frame:(\d+)', run.stderr)
        if black:
            raise ValueError(f'Black frames in {path}: {black}')
        report['decoded_cfr'] = True
        report['black_frames'] = 0
    return report
