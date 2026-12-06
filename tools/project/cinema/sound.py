"""Replace only the two indicated narration cue windows on the 48 kHz clock."""
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf


def read(path, channels):
    audio, rate = sf.read(path,dtype='float32',always_2d=True)
    if rate!=48000 or audio.shape[1]!=channels or not np.isfinite(audio).all():
        raise ValueError(f'Expected finite 48 kHz, {channels}-channel PCM in {path}')
    return audio if channels==2 else audio[:,0]


def insert(data, start, end, old, new, old_gain, new_gain):
    if not (0<=start<end<=len(data) and len(old)==end-start and 0<len(new)<=len(old)):
        raise ValueError('Replacement take must fit the original sample window at 1.000x')
    correction = data[start:end]
    prior = correction.copy()
    correction -= (old*old_gain)[:,None]
    correction[:len(new)] += (new*new_gain)[:,None]
    return dict(start_sample=start,end_sample=end,previous_take_samples=len(old),
                revised_take_samples=len(new),cue_tail_padding_samples=len(old)-len(new),
                playback_speed=1.0,rms_delta=float(np.mean((prior-correction)**2)**.5))


def books_gain(score, mix, old):
    # Independent stereo sides estimate the ducked score. The mono residual
    # identifies the narration gain without estimating the score phase.
    dif = np.diff(score,axis=1)[:,0]
    mixdif = np.diff(mix,axis=1)[:,0]
    if len(old)<481 or score.shape!=mix.shape or len(score)!=len(old):
        raise ValueError('Cue and stereo residual windows differ')
    centers = np.arange(480,len(old),480)
    gains = []
    for n in centers:
        region = slice(max(0,n-480),min(len(old),n+480))
        gains.append(float(dif[region]@mixdif[region]/max(1e-10,dif[region]@dif[region])))
    duck = np.interp(np.arange(len(old)),centers,gains)
    residual = mix.mean(axis=1)-score.mean(axis=1)*duck
    gain = float(old@residual/max(1e-10,old@old))
    error = float(np.sqrt(np.mean((residual-old*gain)**2)))
    if gain<=0 or error>=.03:
        raise ValueError(f'Books stems do not match their residual. Gain {gain}, RMS {error}')
    return gain,error


def teaser_gain(voice):
    rms = max(1e-10,float(np.sqrt(np.mean(voice*voice))))
    return 10**(np.clip(-19-20*np.log10(rms),-4,4)/20)


def write_pcm(path, audio):
    temporary = path.with_suffix('.partial.wav')
    try:
        sf.write(temporary,audio,48000,subtype='FLOAT')
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def replacement(prepared, runner, model, text, folder):
    if prepared:
        return read(prepared,1)
    if text is None or model is None or not model.is_file():
        raise ValueError('A readable cue text file and local ONNX model are required for synthesis')
    path = folder/'voice.wav'
    path.unlink(missing_ok=True)
    subprocess.run([runner,'--model',model,'--output',path],input=text.read_text(encoding='utf-8'),
                   text=True,check=True)
    return read(path,1)


def patch(args, seed, output):
    from common import read_json
    books = seed/'books'
    trailer = seed/'trailer'
    timing = read_json(books/'m09-timeline.json')
    bcue = next(c for c in timing['cues'] if c['id']=='M09-08')
    tcue = next(c for c in read_json(trailer/'edit.json')['cues'] if c['id']=='T11b')
    output.mkdir(parents=True,exist_ok=True)
    if not args.books_voice or not args.trailer_voice:
        if not args.voice_command or not args.voice_model:
            raise ValueError('Supply both replacement WAVs or a local voice command and model')
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        folder = Path(temporary)
        new_book = replacement(args.books_voice,args.voice_command,args.voice_model,args.books_text,folder)
        new_trailer = replacement(args.trailer_voice,args.voice_command,args.voice_model,args.trailer_text,folder)
    mix = read(books/'M09_mix.wav',2)
    score = read(books/'m09_score.wav',2)
    old = read(books/'M09-08.wav',1)
    start,end = bcue['start_sample'],bcue['end_sample']
    gain,error = books_gain(score[start:end],mix[start:end],old)
    book_notes = insert(mix,start,end,old,new_book,gain,gain)
    book_notes.update(voice_gain=gain,old_mix_residual_rms=error)
    teaser = read(trailer/'teaser-premix.wav',2)
    old = read(books/'t11b_books.wav',1)
    teaser_notes = insert(teaser,tcue['start'],tcue['end'],old,new_trailer,teaser_gain(old),teaser_gain(new_trailer))
    write_pcm(output/'M09-patched.wav',mix)
    write_pcm(output/'trailer-patched.wav',teaser)
    if args.feature_pcm:
        feature = np.memmap(args.feature_pcm,dtype='<f4',mode='r').reshape(-1,2)
        if len(feature)!=29354*1600:
            raise ValueError('Expected 29,354 frames of interleaved stereo float32 feature PCM')
        modules = read_json(seed/'audio/modular-timings.json')['modules']
        offset = ((modules[7]['global_end_sample']+800)//1600)*1600
        path = output/'feature-patched.wav'
        temporary = path.with_suffix('.partial.wav')
        try:
            with sf.SoundFile(temporary,'w',48000,2,'FLOAT') as dst:
                dst.write(feature[:offset+start])
                dst.write(mix[start:end])
                dst.write(feature[offset+end:])
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    (output/'audio-receipt.json').write_text(json.dumps(
        {'M09-08':book_notes,'T11b':teaser_notes},indent=2)+'\n',encoding='utf-8')
