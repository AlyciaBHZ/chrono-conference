from pathlib import Path
import os,sys,subprocess as sp, numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from common import WORK, SEED, font, media, metric, label_count, read_json

D=WORK/'edit/trailer'
D.mkdir(parents=True,exist_ok=True)
cfg=read_json(SEED/'trailer/edit.json')
b=next(r for r in cfg['cues'] if r['id']=='T11b')
src=[media(WORK/'live-ui',f'm09_ui{i:02d}_') for i in range(1,3)]
zh=font(40,'zh');en=font(29,'sans');head=font(135);sans=font(38,'sans');mono=font(22,'mono')
# First 94 frames introduce the library. The following 195 cover all three live views.
shots=[(0,30,94,label_count(metric('books','books')),'Research monographs','Living verified monographs'),(0,392,63,label_count(metric('books','lean_verified')),'Lean-verified theorems','Four-color truth contract'),(1,92,74,label_count(metric('books','labs')),'Interactive laboratories','Bloch sphere · State vector'),(1,478,30,'Math Ω','Exact fractions','Two-Lens experiment'),(1,618,28,'ℝ','Classical reals','Two-Lens experiment')]
cmd=['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x818','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-preset','veryfast','-threads','4','-crf','14','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','48000',str(D/'books-sequence.mp4')]
proc=sp.Popen(cmd,stdin=sp.PIPE);cv2.setNumThreads(1);t=0
for index,at,count,stat,label,desc in shots:
    reader=cv2.VideoCapture(str(src[index]),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);reader.set(1,at)
    im=Image.new('RGB',(1920,818),'#071222');d=ImageDraw.Draw(im)
    d.rectangle((0,701,1919,817),fill='#071220');d.line((0,700,1919,700),fill='#426077')
    d.text((56,60),'books.trureturing.org',font=sans,fill='#EFF8FF')
    d.line((56,125,603,125),fill='#487082');d.text((56,161),'THE OMEGA INSTITUTE',font=mono,fill='#A4E9FF')
    d.text((52,213),stat,font=font(110,'zh') if stat in ['ℝ','Math Ω'] else head,fill='#EFF8FF')
    if label=='Lean-verified theorems':d.text((400,355),'LEAN ✓',font=font(31,'zh'),fill='#94E4BF')
    d.text((56,396),label,font=sans,fill='#EFF8FF');d.line((56,480,603,480),fill='#487082')
    d.text((56,504),desc,font=en,fill='#A4E9FF')
    d.rectangle((670,5,1905,701),fill='#7093A5')
    for text,ft,y,col in [(b['zh'],zh,732,'#EFF9FF'),(b['en'],en,783,'#D9EFFA')]:
        assert d.textlength(text,font=ft)<1860
        d.text((960,y),text,font=ft,fill=col,anchor='mm')
    totals=f"{label_count(metric('books','films'))} FILMS · {label_count(metric('books','experiment_cards'))} EXPERIMENT CARDS"
    d.text((56,572),totals,font=font(17,'mono'),fill='#A4E9FF')
    stage=np.array(im);target=stage[8:701,672:1904]
    for j in range(count):
        ok,f=reader.read();assert ok
        target[:]=cv2.cvtColor(cv2.resize(f,(1232,693),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_BGR2RGB)
        end=56+int(547*(t+1)/289);stage[657:660,56:end]=[126,215,238]
        proc.stdin.write(memoryview(stage));t+=1
    reader.release()
proc.stdin.close();assert proc.wait()==0 and t==289
