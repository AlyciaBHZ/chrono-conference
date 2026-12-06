"""Synthesize and mix the fixed feature and teaser cues at native speaking speed."""

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d

from common import ASSETS, REPO, SPECS, WORK, read_json
from sound import read, synthesize, teaser_gain, write_pcm

RATE = 48000
FRAME = RATE // 30
MUSIC = REPO/'books/launch-keynote/films/virtual-launch-2026/music'


def decode(path):
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:a:0',
        '-ar', str(RATE), '-ac', '2', '-f', 'f32le', '-',
    ])
    return np.frombuffer(raw, dtype='<f4').reshape(-1, 2)


def take_id(module_id, cue):
    return f"{module_id}-{cue['id']}"


def narration(module, work, length, trailer=False):
    voice = np.zeros(length, dtype=np.float32)
    start_key, end_key = ('start', 'end') if trailer else ('start_sample', 'end_sample')
    previous = 0
    for cue in module['cues']:
        key = take_id(module['id'], cue)
        start, end = cue[start_key], cue[end_key]
        if not previous <= start < end <= length:
            raise ValueError(f'Invalid sample window for {key}')
        previous = end
        take = read(work/(key+'.wav'), 1)
        if len(take) > end-start:
            # The film synthesizer and the original cue exporter retain different silence handles.
            active = np.flatnonzero(np.abs(take) >= .004)
            if not active.size or active[-1] - active[0] + 1 > end-start:
                raise ValueError(f'{key}: spoken audio exceeds its window at 1.000x ({len(take)} vs {end-start} samples)')
            excess = len(take) - (end-start)
            trim_start = min(int(active[0]), max(0, excess - (len(take)-int(active[-1])-1)))
            take = take[trim_start:trim_start+end-start]
        voice[start:start+len(take)] = take * teaser_gain(take)
    return voice


def mix(score, voice, score_db):
    hop = 480
    padded = np.pad(voice, (0, -len(voice) % hop))
    rms = np.sqrt(np.mean(padded.reshape(-1, hop)**2, axis=1))
    desired = maximum_filter1d(np.clip((20*np.log10(np.maximum(1e-7, rms))+50)*.44, 0, 11.2), 11)
    envelope = np.empty_like(desired)
    level = 0.
    for index, target in enumerate(desired):
        period = .028 if target > level else .24
        level += (target-level)*(1-np.exp(-.01/period))
        envelope[index] = level
    gain = np.interp(np.arange(len(voice)), np.arange(len(desired))*hop+hop//2,
                     10**((score_db-envelope)/20))
    return score*gain[:, None]+voice[:, None]


def fit_music(audio, count):
    """Fit a score phrase while preserving pitch. Apply this only to instrumental audio."""
    rate = len(audio)/count
    result = subprocess.run([
        'ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '2',
        '-i', '-', '-af', f'atempo={rate},apad=whole_len={count},atrim=end_sample={count}',
        '-f', 'f32le', '-',
    ], input=audio.astype('<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(result.stdout, dtype='<f4').reshape(count, 2)


def trailer_bed(score, edit):
    target = edit['frame_count']*FRAME
    if len(score) == target:
        return score
    if len(score) != 68*RATE:
        raise ValueError('Trailer score must be the 68-second source or the conformed 74.5-second bed')
    a, b = edit['music_phrase_samples']
    insert = edit['books_frames']*FRAME
    warp = 45*RATE
    prefix = fit_music(score[:warp], warp + target - len(score) - insert)
    segue = 19200
    phase = np.linspace(0, np.pi, segue)[:, None]
    blend = (1-np.cos(phase))/2
    middle = score[warp:b].copy()
    middle[-segue:] = middle[-segue:]*(1-blend)+score[a-segue:a]*blend
    return np.concatenate((prefix, middle, fit_music(score[a:b], insert), score[b:]))


def master(path, audio, scratch, target=-14.2):
    from qa import ff, measure
    raw = scratch/'premix.wav'
    write_pcm(raw, audio)
    gain = target-float(measure(raw)['input_i'])
    pending = path.with_suffix('.partial.wav')
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        ff('-i', raw, '-af', f'volume={gain}dB,aresample=192000,'
           'alimiter=limit=0.800:level=0:attack=5:release=60:latency=1,aresample=48000',
           '-c:a', 'pcm_f32le', pending)
        if len(read(pending, 2)) != len(audio):
            raise ValueError(f'Mastering changed the sample count for {path.name}')
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def build(args):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent/'edit'))
    modular = read_json(SPECS/'modular-timings.json')['modules']
    books = read_json(SPECS/'m09-timeline.json')
    trailer = {'id': 'trailer', **read_json(SPECS/'trailer-edit.json')}
    feature = [*modular[:-1], books, modular[-1]]
    groups = [*feature, trailer]
    captions = {}
    lines = {}
    for group in groups:
        identity = group.get('feature_id',group['id'])
        for cue in group['cues']:
            key = take_id(identity, cue)
            captions[key] = cue
            lines[key] = cue['tts_input']
    if len(lines) != 118 or len(trailer['cues']) != 13:
        raise ValueError('Expected 105 feature and 13 trailer cues')
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output) as folder:
        work = Path(folder)
        synthesize(args.model_dir, lines, captions, work)
        score = decode(args.score)
        expected = sum(row['duration_samples'] for row in feature)
        if abs(len(score)-expected) > FRAME//2:
            raise ValueError(f'Feature score has {len(score)} samples, expected {expected} at 48 kHz')
        if len(score) < expected:
            score = np.pad(score, ((0,expected-len(score)),(0,0)), mode='reflect')
        offset = 0
        for row in feature:
            size = row['duration_samples']
            identity = row.get('feature_id',row['id'])
            voice = narration({**row, 'id': identity}, work, size)
            path = 'books/M09_mix.wav' if row is books else f"audio/modules/{row['id']}_mix.wav"
            master(args.output/path, mix(score[offset:offset+size], voice, -1.5), work)
            offset += size
        bed = trailer_bed(decode(args.trailer_score), trailer)
        voice = narration(trailer, work, trailer['frame_count']*FRAME, trailer=True)
        master(args.output/'trailer/teaser-premix.wav', mix(bed, voice, -3), work)
    print(f'Produced 105 feature and 13 trailer cues at 1.000x in {args.output}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=WORK/'seed')
    parser.add_argument('--model-dir', type=Path, required=True)
    parser.add_argument('--score', type=Path, default=MUSIC/'score.mp3')
    parser.add_argument('--trailer-score', type=Path, default=ASSETS/'trailer_score.mp3')
    build(parser.parse_args())


if __name__ == '__main__':
    main()
