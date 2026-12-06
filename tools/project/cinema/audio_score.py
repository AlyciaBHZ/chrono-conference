"""Generate five instrumental movements and master the original eight-minute arrangement."""

import argparse
from importlib import import_module
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

from common import WORK, read_json

INSTRUMENTAL = 'Original wordless instrumental film underscore. Entirely played by instruments. Clean wide studio mix, controlled low end, clear transient detail, room for a keynote narrator. No choir, vocal chops, whispers, speech, or crowd sounds.'
MOVEMENTS = {
    1: (104, 112, 'D minor', 6291,
        'Anticipatory electronic keynote pulse. A four-note piano and glass mallet figure over a quiet repeating analog sequence. At 30 seconds the harmony opens into soaring warm orchestral strings, bright piano octaves and cinematic toms for a panoramic Marina Bay skyline. Sustain an expansive, uplifting second half with real contour and rolling motion.'),
    2: (171, 120, 'D minor', 6292,
        'Precision product demonstration underscore. Start with a dry dark obsidian groove of clean syncopated kick, rim clicks, and muted sixteenth-note synth and marimba. Clear tight bass. Add tactile brushed textures and tuned percussion in the midsection, then progressively add warmer Rhodes chords and a gently hopeful high counterline around 98 seconds for a domestic scene. Maintain a clear forward-running pulse with a single recurring motif.'),
    3: (91, 124, 'D major', 6293,
        'Energetic live-operations and arena reveal. Playful bouncing analog bass, running cello ostinato, tight punchy drum kit and syncopated mallet piano, bright warm D major. Introduce rising strings and crisp fills as the arena opens. Keep the energy moving throughout the last third with a triumphant edge.'),
    4: (141, 112, 'D minor', 6294,
        'Noble solemn orchestral-electronic Hall of Honor anthem. Open with resonant solo cello, soft low piano and a very short swell into wide recorded orchestral strings. Broad dignified melodic intervals, half-time pulse, slow ceremonial timpani and muted French horns, a restrained analog bass and glass high notes. Build in long waves with a quiet interlude giving way to a four-part medal ceremony with bright rising brass and strings. Noble, moving, spacious and human, no choir.'),
    5: (43, 120, 'D major', 6295,
        'Anthemic end-title finale in D major with an actual ending. Broad rising theme on soaring strings, warm French horns and piano octaves over a deep but clean electronic pulse. Reach the high point around 28 seconds. Drums drop out, clear dominant to tonic progression, and land on a warm held D major final chord with piano and wide strings around 38 seconds. Let the final chord ring and decay, finish completely.'),
}
THIRD_ALT = (
    98, 124, 'D major',
    'Studio instrumental underscore for a high-energy arena and live demonstration. '
    'Start on beat one with an immediate upbeat syncopated drum-kit groove, analog bassline and bright staccato '
    'electric piano hook. Driving and warm without aggressive distortion. D major with crisp repeated piano notes, '
    'bright pluck, wide string ostinatos and orchestral accent hits. At 40 seconds rise to a second theme with '
    'greater momentum and punch. Full rhythm continues through 85 seconds. Clean wide stereo and narrator-friendly mids.',
)
BOUNDS = [0, 85.171, 237.147, 315.288, 440.589, 480]
NARRATION_BREAK = (316.288, 317.145, 317.745)

sr = 48000

def samples(sec):
    return round(sec*sr)

def db(dbfs):
    return 10**(dbfs/20)

def phase(n):
    return np.linspace(0, np.pi/2, n, dtype=np.float32)[:,None]

def ease(n):
    return np.sin(phase(n))**2

def load(work, name):
    data,rate = sf.read(work/f'{name}.wav',dtype='float32',always_2d=True)
    if rate != sr or data.shape[1] != 2 or not np.isfinite(data).all():
        raise ValueError(f"{name}.wav must be finite stereo PCM at 48 kHz")
    return sosfiltfilt(butter(2, 28, 'highpass', fs=sr, output='sos'),data,axis=0).astype(np.float32)

def shape(data, points):
    times, gains = np.array(points).T
    for (left,right), (a,b) in zip(zip(times,times[1:]),zip(gains,gains[1:])):
        start, stop = samples(left), min(len(data),samples(right))
        if start < stop:
            p = ease(samples(right)-start)[:stop-start]
            data[start:stop] *= np.power(10, (a+(b-a)*p)/20)
    return data

def segment(src, start, length, target):
    part = src[start:start+length].copy()
    if len(part) != length:
        raise ValueError(f"Score stem ends before sample {start+length}")
    power = np.einsum('ij,ij->',part,part,dtype=np.float64)/part.size
    if power <= 0:
        raise ValueError("Score stem is silent in its selected interval")
    part *= db(target)/np.sqrt(power)
    return part

def overlap(incoming, outgoing, seconds):
    length = samples(seconds)
    incoming[:length] *= np.sin(phase(length))
    outgoing[-length:] *= np.cos(phase(length))
    incoming[:length] += outgoing[-length:]
    return outgoing[:-length],incoming


def python_generator(handler_path, root, checkpoint, device):
    module, name = handler_path.split(':', 1)
    handler = getattr(import_module(module), name)()
    api = import_module(module.rpartition('.')[0]+'.inference')
    message, ready = handler.initialize_service(
        project_root=str(root.resolve()), config_path=checkpoint, device=device,
    )
    if not ready:
        raise RuntimeError(message)

    def render(path, seconds, tempo, key, seed, caption):
        params = api.GenerationParams(
            duration=seconds, bpm=tempo, keyscale=key, timesignature='4',
            caption=caption, lyrics='[Instrumental]', instrumental=True,
            thinking=False, use_cot_metas=False, use_cot_caption=False,
            use_cot_language=False,
        )
        config = api.GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed])
        result = api.generate_music(handler, None, params, config)
        if not result.success or len(result.audios) != 1:
            raise RuntimeError(result.error or result.status_message)
        take = result.audios[0]
        sf.write(path, take['tensor'].detach().cpu().numpy().T, take['sample_rate'], subtype='FLOAT')

    return render


def command_generator(command):
    def render(path, seconds, tempo, key, seed, caption):
        subprocess.run([*command, '--output', str(path), '--duration', str(seconds),
                        '--bpm', str(tempo), '--key', key, '--seed', str(seed),
                        '--caption', caption], check=True)

    return render


def generate(work, render, selections, third_seed):
    for take in selections:
        if take == '3-alt':
            seconds, tempo, key, caption = THIRD_ALT
            seed = third_seed
        else:
            seconds, tempo, key, seed, caption = MOVEMENTS[int(take)]
        path = work/f'm{take}.wav'
        pending = path.with_suffix('.partial.wav')
        try:
            render(pending, seconds, tempo, key, seed, f'{caption} {INSTRUMENTAL}')
            data, rate = sf.read(pending, dtype='float32', always_2d=True)
            if rate != sr or data.shape != (samples(seconds), 2) or not np.isfinite(data).all():
                raise ValueError(f'Take {take} must be {seconds} seconds of finite stereo PCM at 48 kHz')
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def verify_timeline(timeline):
    scenes = timeline['scenes']
    one_more = next(line for line in timeline['lines'] if line['en'] == 'One more thing.')
    release = timeline['lines'][one_more['i']+1]['start']
    bounds = [0, *(scenes[i]['start'] for i in (2, 5, 7, 9)), timeline['duration']]
    if bounds != BOUNDS:
        raise ValueError('Expected the original 480-second movement clock')
    if (one_more['start'], one_more['end'], release) != NARRATION_BREAK:
        raise ValueError('Expected the original narration break before movement 4')


def master(work, m3_file, m3_in):
    s0,s1,s2,s3,s4,s5 = map(samples,BOUNDS)
    r = samples(NARRATION_BREAK[-1])
    over01,over12,over45 = .32,.36,.58
    m3_stem = load(work, m3_file)
    m3_pivot = 28.47
    m3_intro = load(work, 'm3')
    m3_intro_in = samples(14.15)
    intro_length = samples(m3_pivot)+samples(1.1)
    m3_open, m3_surge = overlap(m3_stem[samples(m3_in)+samples(m3_pivot):].copy(),
                                m3_intro[m3_intro_in:m3_intro_in+intro_length].copy(),1.1)
    m3_stem = np.concatenate((m3_open,m3_surge))
    m4_stem = load(work, 'm4')
    if len(m4_stem) != samples(141):
        raise ValueError("Movement 4 must contain exactly 141 seconds")
    m4_first, m4_later = overlap(m4_stem[samples(97.30):].copy(),m4_stem[:samples(87.82)].copy(),1.3)
    m4_stem = np.concatenate((m4_first,m4_later))
    m1 = segment(load(work, 'm1'),samples(6.6),s1-s0+samples(over01),-18.35)
    m2 = segment(load(work, 'm2'),samples(1.52),s2-s1+samples(over12),-19.6)
    m3 = segment(m3_stem,0,s3-s2,-18.2)
    m4 = segment(m4_stem,samples(2.25),s4-r+samples(over45),-18.2)
    m5 = segment(load(work, 'm5'),0,s5-s4,-17.6)

    m1[:samples(.55)] *= ease(samples(.55))
    shape(m1,[(0,-1.1),(22,-1.1),(29,0),(48,0),(58,1.35),(74,1.25),(82,.30),(86,0)])
    shape(m2,[(0,-.5),(29,-.5),(37,0),(88,0),(104,.8),(143,.8),(152,-.4),(153,-.4)])
    shape(m3,[(0,-.25),(10,.2),(21,.4),(29,0),(39,0),(47,.8),(70,.8),(79,-.2)])
    m3[-samples(1.2):] *= ease(samples(1.2))[::-1]
    shape(m4,[(0,-16),(.22,-9),(1.10,-2.7),(3.7,1.35),(14,0),(39,0),
              (43,1.7),(51,1.7),(58,0),(62,0),(66,.9),(81,.9),(88,0),(98,1.0),(107,1.2),
              (118,.2),(122.5,0),(124,0)])
    m4[:samples(.10)] *= ease(samples(.10))
    shape(m5,[(0,-.3),(14,0),(26,1),(31,1),(33,1.9),(36.25,1.9),(39.411,0)])
    # Keep the tonic decay clear across the narration and finish at the picture endpoint.
    m5[-samples(1.7):] *= ease(samples(1.7))[::-1]

    m1,m2 = overlap(m2,m1,over01)
    m2,m3 = overlap(m3,m2,over12)
    m4,m5 = overlap(m5,m4,over45)
    assert (len(m1),len(m2),len(m3),len(m4),len(m5)) == (s1,s2-s1,s3-s2,s4-r,s5-s4)
    program = np.concatenate((m1,m2,m3,np.zeros((r-s3,2),np.float32),m4,m5,
                              np.zeros((samples(1.5),2),np.float32)))
    sf.write(work/'premaster.wav',program,sr,subtype='FLOAT')


def encode(work, output):
    sys.path.insert(0, str(Path(__file__).resolve().parent/'edit'))
    from qa import ff, measure
    source = work/'premaster.wav'
    gain = -17.69-float(measure(source)['input_i'])+.18
    filt = (f'volume={gain:.4f}dB,aresample=192000,'
            'alimiter=limit=0.659:attack=4:release=65:level=0:latency=1,'
            'aresample=48000,volume=0.27dB,atrim=end_sample=23112000')
    pending = output.with_suffix('.partial.mp3')
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        ff('-i', source, '-af', filt, '-map_metadata', '-1', '-id3v2_version', '0',
           '-ar', str(sr), '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '160k', pending)
        pending.replace(output)
    finally:
        pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work-dir', type=Path, default=WORK/'score')
    commands = parser.add_subparsers(dest='command', required=True)
    synthesis = commands.add_parser('generate')
    synthesis.add_argument('--take', nargs='+', choices=('1','2','3','3-alt','4','5'),
                           default=['1','2','3','4','5'])
    synthesis.add_argument('--third-seed', type=int)
    synthesis.add_argument('--gpu-handler', metavar='MODULE:CLASS')
    synthesis.add_argument('--gpu-root', type=Path)
    synthesis.add_argument('--gpu-checkpoint')
    synthesis.add_argument('--gpu-device', default='auto')
    synthesis.add_argument('backend', nargs=argparse.REMAINDER, help='GPU synthesizer command after --')
    mastering = commands.add_parser('master')
    mastering.add_argument('--timeline', type=Path, help='Optionally verify the original narration clock')
    mastering.add_argument('--third-take', choices=('m3','m3-alt'), default='m3')
    mastering.add_argument('--third-in', type=float, default=0)
    mastering.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.work_dir.mkdir(parents=True, exist_ok=True)
    if args.command == 'generate':
        backend = args.backend[1:] if args.backend[:1]==['--'] else args.backend
        if '3-alt' in args.take and args.third_seed is None:
            synthesis.error('Supply --third-seed for take 3-alt')
        if backend:
            render = command_generator(backend)
        elif args.gpu_handler and args.gpu_root and args.gpu_checkpoint:
            render = python_generator(args.gpu_handler, args.gpu_root, args.gpu_checkpoint, args.gpu_device)
        else:
            synthesis.error('Supply the GPU handler, root and checkpoint, or a backend command after --')
        generate(args.work_dir, render, args.take, args.third_seed)
    else:
        if args.timeline:
            verify_timeline(read_json(args.timeline))
        master(args.work_dir, args.third_take, args.third_in)
        encode(args.work_dir, args.output)


if __name__ == '__main__':
    main()
