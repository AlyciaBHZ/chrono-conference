# Narration: script.json -> vo/lineNN.wav, vo/narration.wav and timeline.json (run from the film directory).
# Kokoro model files come from $KOKORO_MODEL_DIR (theme/film/setup.sh fetches them).
import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ['KOKORO_MODEL_DIR'] + '/'
os.makedirs('vo', exist_ok=True)
S=json.load(open('script.json')); k=Kokoro(M+'kokoro-v1.0.onnx', M+'voices-v1.0.bin')
SR=48000; GAP=0.45
def spoken(t):
    for a,b in S['say'].items(): t=t.replace(a,b)
    return t
def trim(x,thr=0.004):
    i=np.where(np.abs(x)>thr)[0]; return x[max(0,i[0]-240):i[-1]+2400] if len(i) else x
tl={'scenes':[],'lines':[]}; t=0.0; li=0; chunks=[]
for sc in S['scenes']:
    s0=t; t+=sc['lead']
    for j,(en,zh) in enumerate(sc['lines']):
        a,sr=k.create(spoken(en),voice=S['voice'],speed=S['speed'],lang='en-us')
        x=trim(np.asarray(a,np.float32)); n=int(round(len(x)*SR/sr))
        x=np.interp(np.arange(n)/SR,np.arange(len(x))/sr,x).astype(np.float32)
        sf.write(f'vo/line{li:02d}.wav',x,SR); d=len(x)/SR
        tl['lines'].append({'i':li,'scene':sc['id'],'start':round(t,3),'end':round(t+d,3),'en':en,'zh':zh})
        chunks.append((t,x)); t+=d
        if j<len(sc['lines'])-1: t+=GAP
        li+=1
    t+=sc['tail']; tl['scenes'].append({'id':sc['id'],'start':round(s0,3),'end':round(t,3)})
tl['duration']=round(t,3)
tot=np.zeros(int(np.ceil(t*SR))+SR,np.float32)
for st,x in chunks: a=int(round(st*SR)); tot[a:a+len(x)]+=x
sf.write('vo/narration.wav',tot,SR); json.dump(tl,open('timeline.json','w'),ensure_ascii=False,indent=1)
print('dur',t)
for s in tl['scenes']: print(f"{s['id']:8s} {s['start']:6.2f} {s['end']:6.2f} {s['end']-s['start']:5.2f}")
for l in tl['lines']: print(f"{l['i']:2d} {l['start']:6.2f} {l['end']:6.2f} {l['en'][:60]}")
