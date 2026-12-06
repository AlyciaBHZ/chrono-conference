"""Replace only the two indicated narration cue windows on the 48 kHz clock."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

CUE_SCOPES = {
    'observatory': ('M07-08',),
    'books': ('M09-07', 'M09-08', 'M09-10'),
    'trailer': ('T11b',),
}

def read(path, channels):
    audio, rate = sf.read(path,dtype='float32',always_2d=True)
    if rate!=48000 or audio.shape[1]!=channels or not np.isfinite(audio).all():
        raise ValueError(f'Expected finite 48 kHz, {channels}-channel PCM in {path}')
    return audio if channels==2 else audio[:,0]


def insert(data, start, end, old, new, old_gain, new_gain):
    if not (0<=start<end<=len(data) and len(old)==end-start and 0<len(new)<len(old)):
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


def voice_envelope(score, mix, voice):
    # Subtract the common-mode narration independently of the ducking and master limiter.
    score = score.astype('float64')
    mix = mix.astype('float64')
    divisor = voice*(score[:,1]-score[:,0])
    valid = np.flatnonzero(np.abs(divisor) > max(1e-8,np.max(np.abs(divisor))*.0004))
    if not len(valid):
        raise ValueError('Score stereo separation is too low to recover the voice envelope')
    gain = (mix[valid,0]*score[valid,1]-mix[valid,1]*score[valid,0])/divisor[valid]
    if np.quantile(gain,.01)<=0 or np.quantile(gain,.99)>4:
        raise ValueError('Recovered narration gain is inconsistent with the original mix')
    return np.interp(np.arange(len(voice)),valid,gain).astype('float32')


def peak_safe_gain(bed, voice, gain):
    # Solve the permissible gain on a 4× oversampled sum, with headroom for AAC.
    padded = np.pad(voice,(0,len(bed)-len(voice)))
    source = np.column_stack((bed,padded,padded)).astype('<f4')
    result = subprocess.run(['ffmpeg','-nostdin','-v','error','-f','f32le','-ar','48000',
                             '-ch_layout','quad','-i','-','-af','aresample=192000',
                             '-f','f32le','-'],input=source.tobytes(),capture_output=True,check=True)
    upsampled = np.frombuffer(result.stdout,dtype='<f4').reshape(-1,4)
    residual, dry = upsampled[:,:2],upsampled[:,2:]
    ceiling = 10**(-1.85/20)
    active = np.abs(dry)>1e-6
    limit = (ceiling-residual[active]*np.sign(dry[active]))/np.abs(dry[active])
    gain = min(gain,float(limit.min()))
    if gain<=0:
        raise ValueError('Original score residual leaves no peak headroom for the new take')
    return gain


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


def numbered_cues(observatory, books, trailer):
    from common import label_count, metric
    rows = {}
    changes = {
        'M07-08': [('19,022', 'observatory', 'truth_nodes')],
        'M09-07': [('1,100', 'books', 'lean_verified'), ('3,081', 'books', 'cited_declarations')],
        'M09-08': [('135', 'books', 'labs'), ('725', 'books', 'experiment_cards')],
        'M09-10': [('83', 'books', 'films')],
        'T11b': [('135', 'books', 'labs'), ('83', 'books', 'films'), ('1,100', 'books', 'lean_verified')],
    }
    groups = ((observatory, 'observatory'), (books, 'books'), (trailer, 'trailer'))
    for timeline, scope in groups:
        for cue in timeline['cues']:
            if cue['id'] in CUE_SCOPES[scope]:
                rows[cue['id']] = cue
    for cue in list(rows.values()):
        name = cue['id']
        caption = {language:cue[language] for language in ('en','zh')}
        if name == 'M09-07':
            caption['en'] = caption['en'].replace('Over ', '').replace('pinned declarations', 'cited declarations')
            caption['zh'] = caption['zh'].replace('逾', '').replace('锁定', '引用')
        if name == 'T11b':
            caption['zh'] = caption['zh'].replace('超千条', '逾1,100条')
        for before, section, key in changes[name]:
            value = metric(section,key)
            if name == 'T11b' and key == 'lean_verified':
                value = value//100*100
            caption = {language:line.replace(before,label_count(value)) for language,line in caption.items()}
        rows[name] = caption
    return rows


def spoken_cues():
    from common import metric
    nodes = metric('observatory','truth_nodes')
    boxes = metric('books','lean_verified')
    declarations = metric('books','cited_declarations')
    labs = metric('books','labs')
    cards = metric('books','experiment_cards')
    films = metric('books','films')
    return {
        'M07-08': f'Pull back from the station into the cosmos. Eight spiral Truth Galaxies span {nodes:,} live nodes.',
        'M09-07': f'Violet marks paper proofs with a D O I and a live formalization request. Crimson marks open problems. {boxes:,} verified theorem boxes cite {declarations:,} declarations.',
        'M09-08': f'The book comes alive under your fingers. Beside the sentence you just read is a live lab. {labs} interactive labs and {cards} experiment cards.',
        'M09-10': f'In the prelude, play {films} code-generated bilingual explainer films. Over four and a half hours of documentaries rendered on Canvas alongside 241 computed figures.',
        'T11b': f'Books dot True Re-Turing dot org, {labs} live laboratories, {films} films, and over {boxes//100} hundred Lean-verified theorems.',
    }


def synthesize(model_dir, cues, captions, output):
    from common import REPO
    with tempfile.TemporaryDirectory(dir=output) as staging:
        book = Path(staging)/'launch-keynote'
        film = book/'films/virtual-launch-2026'
        film.mkdir(parents=True)
        cache = Path(staging)/'cache'
        cache.mkdir()
        (cache/'models').symlink_to(model_dir.resolve(),target_is_directory=True)
        shutil.copyfile(REPO/'books/launch-keynote/book.toml',book/'book.toml')
        (film/'film.json').write_text('{}',encoding='utf-8')
        script = dict(voice='af_heart',speed=1.0,scenes=[
            dict(id='revised_cues',lead=0,tail=0,lines=[[line,captions[key]['zh']] for key,line in cues.items()])
        ])
        (film/'script.json').write_text(json.dumps(script,ensure_ascii=False),encoding='utf-8')
        subprocess.run([sys.executable,REPO/'theme/film/tts.py',film],cwd=REPO,check=True,
                       env={**os.environ,'FILM_CACHE':str(cache)})
        for index,key in enumerate(cues):
            (film/'out/tts'/f'line{index:02d}.wav').replace(output/(key+'.wav'))


def patch_live(args, seed, output):
    from common import timing as read_timing
    from hashlib import file_digest

    modules = read_timing('feature',seed)['modules']
    observatory = next(m for m in modules if m['id']=='M07')
    books = read_timing('books',seed)
    trailer = read_timing('trailer',seed)
    captions = numbered_cues(observatory,books,trailer)
    narration = spoken_cues()
    output.mkdir(parents=True,exist_ok=True)
    synthesize(args.model_dir,narration,captions,output)
    receipt = {}
    for label, timeline, original, stem, voice in (
        ('M07', observatory, seed/'audio/modules/M07_mix.wav', args.feature_score, args.voice_dir/'M07'),
        ('M09', books, seed/'books/M09_mix.wav', seed/'books/m09_score.wav', seed/'books'),
        ('trailer', trailer, seed/'trailer/teaser-premix.wav', None, seed/'books'),
    ):
        mix = read(original,2)
        source = mix.copy()
        score = read(stem,2) if stem else None
        offset = observatory['global_start_sample'] if label=='M07' else 0
        windows = []
        for cue in timeline['cues']:
            key = cue['id']
            if key not in captions:
                continue
            start,end = (cue['start'],cue['end']) if label=='trailer' else (cue['start_sample'],cue['end_sample'])
            old = read(voice/('t11b_books.wav' if label=='trailer' else key+'.wav'),1)
            new = read(output/(key+'.wav'),1)
            if len(new)>=end-start:
                raise ValueError(f'{key} take has {len(new)} samples, window has {end-start}')
            if score is None:
                original_gain = teaser_gain(old)
                replacement_gain = teaser_gain(new)
            else:
                original_gain = voice_envelope(score[offset+start:offset+end],mix[start:end],old)
                bed = mix[start:end]-(old*original_gain)[:,None]
                replacement_gain = peak_safe_gain(bed,new,float(np.median(original_gain)))
            notes = insert(mix,start,end,old,new,original_gain,replacement_gain)
            notes.update(original_voice_gain_median=float(np.median(original_gain)),
                         replacement_voice_gain=float(replacement_gain),caption=captions[key],narration=narration[key])
            if stem:
                with stem.open('rb') as handle:
                    notes['score_sha256'] = file_digest(handle,'sha256').hexdigest()
            receipt[key] = notes
            windows.append((start,end))
        destination = output/(label+'-patched.wav')
        write_pcm(destination,mix)
        checked = read(destination,2)
        end = 0
        for start, stop in [*windows,(len(mix),len(mix))]:
            if not np.array_equal(source[end:start].view('u4'),checked[end:start].view('u4')):
                raise ValueError(f'{label} samples outside replacement windows differ')
            end = stop
        for cue in timeline['cues']:
            if cue['id'] in receipt:
                receipt[cue['id']]['unchanged_pcm_outside_windows'] = True
    (output/'audio-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def patch(args, seed, output):
    if args.model_dir:
        if not args.voice_dir or not args.feature_score:
            raise ValueError('--model-dir needs --voice-dir and --feature-score for the live cue patch')
        return patch_live(args,seed,output)
    from common import timing as read_timing
    books = seed/'books'
    trailer = seed/'trailer'
    timing = read_timing('books',seed)
    bcue = next(c for c in timing['cues'] if c['id']=='M09-08')
    tcue = next(c for c in read_timing('trailer',seed)['cues'] if c['id']=='T11b')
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
        modules = read_timing('feature',seed)['modules']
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
