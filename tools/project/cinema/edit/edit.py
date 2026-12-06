from pathlib import Path
import os, sys, math, subprocess as sp
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
import cv2, numpy as np
import assemble as ref
from common import WORK, SEED, metric, label_count, read_json, timing
from sound import CUE_SCOPES

cv2.setNumThreads(1)

@lru_cache
def modules():
    timeline = timing('feature',SEED)
    for module in timeline['modules']:
        if module['id'] == 'M07':
            update_captions(module, 'observatory')
        if module['title'].startswith('Taiji United'):
            module['cues'][-1].update(en='We build glory together.', zh='与智能体共创荣耀。')
    return timeline['modules']

@lru_cache
def revised_captions():
    receipt = os.environ.get('CINEMA_AUDIO_RECEIPT')
    return read_json(receipt) if receipt else {}

def update_captions(timeline, scope):
    allowed = CUE_SCOPES[scope]
    changes = revised_captions()
    for cue in timeline['cues']:
        if cue['id'] not in allowed:
            continue
        change = changes.get(cue['id'], {}).get('caption')
        if change:
            cue.update(en=change['en'], zh=change['zh'])
    return timeline

def nearest(sample): return (sample+800)//1600
def bounds(m):
    start=nearest(m['global_start_sample'])
    return start,nearest(m['global_end_sample'])-start
def cueframe(m,c,k='start'):return nearest(c['global_'+k+'_sample'])-bounds(m)[0]
def edit(i):
    m=modules()[i-1]; base,N=bounds(m)
    def c(j):return cueframe(m,m['cues'][j-1])
    q=[]
    def to(end,key,a,b,fx='',fade=0):
        q.append((int(end),key,float(a),float(b),fx,fade))
    # Source endpoints in seconds, first included and last excluded.
    if i==1:
        to(c(5)-105,'entry',0,21.4);to(c(5),'ui01',1,4.5)
        to(c(8),'deck00',.5,15.4,'',13);to(N,'entry',17.5,30,'flow',15)
    if i==2:
        to(c(3),'entry',18,30,'glass');to(c(4),'c02',0,5.8,'raw',8)
        to(c(5)-95,'c02',5.85,26,'rebuild');to(c(5),'v3',1,4.5)
        to(c(6),'deck01',0,13.98,'',8)
        to(c(7),'ui02',5,10.8,'live');to(c(8),'ui03',3,9,'live')
        to(c(9),'arena',2,10,'',9);to(N,'m2',28.7,35.7,'',8)
    if i==3:
        to(c(3)-125,'lobby3',0,13);to(c(3),'nyxid',3,8)
        to(c(4),'deck02',0,10);to(c(5),'v1',1,13);to(c(6),'hub',0,24)
        to(c(8),'persona',0,11.2);to(c(9),'persona',11.2,21);to(c(10),'persona',21,30)
        to(c(11),'mission',0,11);to(c(12),'mission',11,19)
        to(c(13),'mission',19,23.5);to(c(14),'mission',23.5,28);to(N,'lobby3',12,18,'retreat',12)
    if i==4:
        to(c(3)-125,'lobby4',0,15);to(c(3),'heca',2,7)
        to(c(4),'deck03',0,10);to(c(5),'fleet',0,24)
        to(c(6),'canvas',0,5.5);to(c(7),'canvas',5.5,9)
        to(c(8),'canvas',9,12.7);to(c(9),'canvas',12.7,23.0);to(c(10),'canvas',23,32)
        to(c(10)+125,'fleet',16.6,21);to(c(11),'ui05',8,14.2,'live')
        to(c(12),'registry',0,6.65);to(c(13),'registry',6.65,13);to(c(14),'registry',13,22)
        to(N,'lobby4',11,18,'retreat',12)
    if i==5:
        to(c(3),'entry',18,30);to(c(5),'deck04',0,19.99,'',12);to(N,'bay',0,16,'',13)
    if i==6:
        to(c(3),'ops',0,13.5);to(c(4),'deck05',0,12,'',10)
        to(c(6),'ui04',0,16,'live');to(c(7),'deck05',14,21.95,'',9)
        to(c(8),'m2',27,35.7,'',10);to(N-660,'entry',12,23.5,'',12)
        to(N-540,'v2',0,4)
        to(N,'ascent',0,18,'blue')
    if i==7:
        to(c(2),'ascent',17.5,18,'star');to(c(4),'orbit',0,16,'',12)
        to(c(5),'o1',.5,12.5,'station',12)
        to(c(8)-720-85,'c08',.5,10,'rails',10)
        to(c(8)-720,'deck06',12.7,15.52,'',8)
        to(c(8),'ui06',0,24,'modes')
        to(c(9),'o2',0,10,'galaxies',12);to(c(11),'o4',3.5,25.2,'galaxies',12)
        to(N,'o1',27,38,'galaxies',12)
    if i==8:
        to(c(3),'o2',0,18,'intro')
        to(c(4),'o4',1,13,'honor1',10);to(c(5),'p3',12,24,'witness')
        to(c(6),'o2',1,10,'honor2',10);to(c(7),'v4',1,10.2,'dag')
        to(c(8),'o4',11,20,'honor3',10);to(c(9),'p3',0,9.2,'atlas')
        to(c(11),'o2',0,18,'honor4',10)
        to(c(11)+226,'p3',24.1,31.64,'books');to(N,'o4',23,27,'',12)
    if i==9:
        to(c(2),'o4',9,17.1);to(c(4),'m5',0,16,'sapphire',12)
        to(c(5),'m6',8,14.6,'',14);to(N,'m6',.1,26,'final',15)
    assert q[-1][0]==N and all(b[0]>a[0] for a,b in zip(q,q[1:]));return q

@lru_cache
def subtitle(mid,idx):
    cue=modules()[mid-1]['cues'][idx]
    return caption(cue['zh'],cue['en'])

@lru_cache
def caption(zh,en):
    cue={'zh':zh,'en':en}
    layer=Image.new('RGBA',(1920,818));draw=ImageDraw.Draw(layer);ext=[]
    for role,face,size,y in [('zh','zh',40,729),('en','sans',29,784)]:
        line=cue[role];assert '\n' not in line
        while True:
            font=ref.font(size,face);box=draw.textbbox((960,y),line,font=font,anchor='mm',stroke_width=1)
            if box[0]>=35 and box[2]<=1885:break
            size-=1
        draw.text((960,y),line,font=font,fill='#F3F8FC',anchor='mm',stroke_width=1,stroke_fill='#16212D');ext.append((size,box))
    assert ext[0][1][1]>=697 and ext[0][1][3]+4<ext[1][1][1] and ext[1][1][3]<813,ext
    return ref.ready(layer),ext

@lru_cache
def badge(name):
    im=Image.new('RGBA',(1920,818));d=ImageDraw.Draw(im)
    if name=='modes':
        x,y=34,302;lines=['4 LIVE MODES','ORBITAL GUIDE']
        d.rounded_rectangle((x,y,x+268,y+91),10,fill=(6,19,33,226),outline='#365666')
        for j,t in enumerate(lines):d.text((x+18,y+15+j*32),t,font=ref.font(21,'mono'),fill=['#A4DFEE','#EAF5FF'][j])
    else:
        if name == 'rails':
            t=f"ORBITAL STATION · {label_count(metric('observatory','station_relays'))} STATION RELAYS"
        elif name == 'station':
            t=f"ORBITAL STATION · EYE OF AKASHA · {metric('observatory','departments')} DEPARTMENTS"
        else:
            t=f"{metric('observatory','galaxies')} TRUTH GALAXIES · {label_count(metric('observatory','truth_nodes'))} LIVE NODES"
        x,y=54,619;width=math.ceil(d.textlength(t,font=ref.font(21,'mono')))+44
        d.rounded_rectangle((x,y,x+width,y+48),8,fill=(4,13,23,216),outline='#385967')
        d.text((x+20,y+23),t,font=ref.font(21,'mono'),fill='#CFECF7',anchor='lm')
    return ref.ready(im)

def aperture(img,day):
    # Reserve the whole subtitle aperture, including between cues.
    bg=(238,241,244) if day else (14,8,5)
    out=np.full((818,1920,3),bg,dtype='u1')
    h,w=696,1238;x=(1920-w)//2
    out[:h,x:x+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
    edge=(207,211,214) if day else (51,36,25)
    out[:h,x-1]=out[:h,x+w]=edge
    return out

def track_ui(img,day,offset):
    # Continuous, constant-velocity rostrum pass across the architectural matte.
    # The entire source aperture travels together, including its two dividers.
    x=int(math.floor(341+offset));sub=341+offset-x
    bg=(238,241,244) if day else (14,8,5)
    out=np.full((818,1920,3),bg,'u1')
    a=cv2.resize(img,(1238,696),interpolation=cv2.INTER_AREA)
    edge=(207,211,214) if day else (51,36,25)
    panel=cv2.copyMakeBorder(a,0,0,1,1,cv2.BORDER_CONSTANT,value=edge)
    left=cv2.copyMakeBorder(panel,0,0,0,1,cv2.BORDER_CONSTANT,value=bg)
    right=cv2.copyMakeBorder(panel,0,0,1,0,cv2.BORDER_CONSTANT,value=bg)
    out[:696,x-1:x+1240]=cv2.addWeighted(left,1-sub,right,sub,0)
    return out
def cool(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    # Preserve source luminance contours across sunlit architecture and holographic Earth.
    return cv2.merge([cv2.LUT(g,BLUE_LUT[c]) for c in range(3)])
BLUE_LUT=np.uint8(np.clip(np.arange(256)[:,None]*[1.18,.99,.78]+[11,2,0],0,255)).T.copy()
def orbital_palette(img):
    b,g,r=cv2.split(img)
    return cv2.merge((cv2.max(b,r),g,cv2.min(b,r)))
def stars(img,j):
    # The photographed orbital sky continues drifting into the silence after lift-off.
    base=ref.push(img,1.018+.00065*j,320,205)
    # Broad, low-intensity sapphire limb outside frame. Increases separation of fine stars.
    g=np.maximum(0,.98-((np.arange(818)[:,None]+65)/950)**2-((np.arange(1920)[None,:]-2030+j*.28)/910)**2)
    base[:,:,0]=cv2.add(base[:,:,0],np.uint8(g*40))
    base[:,:,1]=cv2.add(base[:,:,1],np.uint8(g*19))
    return base
def band(im,ui=False):
    roi=im[696:]
    # Equal optical density over dark space, daylight imagery and the UI matte.
    cv2.addWeighted(roi,.14,np.full_like(roi,(18,12,7)),.86,0,dst=roi)
    return im
def framed_deck(im,night):
    # Protect all authored plate copy above the narration.
    w=1634;x=(1920-w)//2
    out=np.full((818,1920,3),(14,8,5) if night else (238,241,244),'u1')
    out[:696,x:x+w]=cv2.resize(im,(w,696),interpolation=cv2.INTER_AREA);return out

def compose(shot,j):
    t=j-shot.start;p=t/max(1,shot.length-1)
    key=shot.r.key;fx=shot.fx
    a,b=round(shot.a*30),round(shot.b*30)-1
    assert 0<=a<=b<shot.r.n,(key,a,b,shot.r.n)
    if fx=='flow':
        return shot.frame(j)
    img=shot.r.sample(a+(b-a)*p)
    if key.startswith('deck'):img=framed_deck(img,key=='deck06')
    elif key.startswith('ui') or key in ('hub','persona','mission','fleet','canvas','registry','p3','v1','v2','v3','v4','c08','c02'):
        if key in ('hub','persona','mission','fleet','canvas','registry','p3'):
            m=modules()[2] if key in ('hub','persona','mission') else modules()[3]
            def mark(q):return cueframe(m,m['cues'][q-1])
            if key=='persona':lo,hi=mark(6),mark(10)
            elif key=='canvas':
                # Reframe at the natural spatial handoffs between instruments, graph and review.
                lo,hi=mark(5),mark(10)
            elif key=='registry':lo,hi=mark(11),mark(14)
            elif key=='mission' and j<mark(12):lo,hi=mark(10),mark(12)
            elif key=='mission':lo=hi=mark(13)
            else:lo,hi=shot.start,shot.end-1
            direction=-1 if key in ('persona','registry','fleet') else 1
            rate=.205 if key=='canvas' else .27
            img=track_ui(img,key!='p3',direction*(j-(lo+hi)/2)*rate)
        else:img=aperture(img,key not in ('ui06','p3','v4','c08'))
    elif img.shape[0]==1080:img=img[125:943].copy()
    else:img=img.copy()
    if key in ('o1','o2','o4'):
        img=orbital_palette(img)
    if fx=='final':
        day=cv2.resize(img,(960,413),interpolation=cv2.INTER_AREA)
        station=shot.orbit.sample(15+420*p);gal=shot.gal.sample(60+580*p)
        night=cv2.resize(station[125:951],(960,413),interpolation=cv2.INTER_AREA)
        sky=cv2.resize(gal[130:956],(960,413),interpolation=cv2.INTER_AREA)
        img=np.zeros((818,1920,3),'u1');img[80:493,:960]=day;img[80:493,960:]=orbital_palette(cv2.addWeighted(night,.85,sky,.45,0))
        ref.paint(img,ref.card('final'))
    elif fx=='star':img=stars(img,t)
    elif fx=='blue':img=cool(img)
    elif fx in ('modes','station','rails','galaxies'):ref.paint(img,badge(fx))
    elif fx in ('retreat','glass','sapphire','intro','honor1','honor2','honor3','honor4','rebuild'):
        img=ref.fx_frame(img,fx,p,t,shot.length,shot.r,a,b)
    return img
def render(i):
    m=modules()[i-1];mid=f'M{i if i<9 else 10:02d}';base,N=bounds(m)
    picture_dir=WORK/'edit'
    picture_dir.mkdir(parents=True,exist_ok=True)
    path=picture_dir/(mid+'.picture.mp4')
    recs=edit(i); caption_at=np.full(N,-1)
    for j,c in enumerate(m['cues']):
        start,end=cueframe(m,c),cueframe(m,c,'end');caption_at[start:end]=j
        subtitle(i,j)
    tmp=path.with_suffix('.partial.mp4')
    cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x818','-r','30','-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-c:v','libx264','-preset','veryfast','-crf','15','-threads','3','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','48000','-movie_timescale','48000',str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        start=0;prior=None
        for rec in recs:
            shot=ref.Shot(rec,start)
            for j in range(start,shot.end):
                im=compose(shot,j)
                if prior is not None and j<start+shot.fade:
                    u=(j-start+1)/shot.fade
                    im=ref.mix(ref.push(prior,1+.00018*(j-start+1)),im,ref.smooth(u))
                if j==shot.end-1:tail=im.copy()
                if shot.fx!='final' or j<start+shot.fade:band(im)
                cap=int(caption_at[j])
                if cap>=0:ref.paint(im,subtitle(i,cap)[0])
                proc.stdin.write(np.ascontiguousarray(im).data)
            prior=tail;start=shot.end
            shot.r.c.release()
            del shot
        proc.stdin.close()
        if proc.wait():raise RuntimeError(mid)
    tmp.replace(path)
    wav=module_audio(i)
    mux_module(path, wav, mid, m, N)

def module_audio(index):
    if index==10:
        return Path(os.environ.get('CINEMA_BOOKS_MIX', SEED/'books/M09_mix.wav'))
    if index==7 and 'CINEMA_OBSERVATORY_MIX' in os.environ:
        return Path(os.environ['CINEMA_OBSERVATORY_MIX'])
    return SEED/'audio/modules'/(modules()[index-1]['id']+'_mix.wav')

def mux_module(path,wav,mid,m,frames):
    module_dir=WORK/'edit/modules'
    module_dir.mkdir(parents=True,exist_ok=True)
    module=module_dir/(mid+'.mp4')
    samples=frames*1600
    assert abs(samples-m['duration_samples'])<=800
    from qa import probe
    audio=probe(wav)['streams'][0]
    assert audio['sample_rate']=='48000' and audio['channels']==2
    assert abs(int(audio['duration_ts'])-m['duration_samples'])<=800
    bitrate = '384k' if mid=='M09' else '256k'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',path,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-af',f'apad=whole_len={samples},atrim=end_sample={samples}','-c:a','aac','-b:a',bitrate,'-ar','48000','-movie_timescale','48000','-video_track_timescale','48000','-movflags','+faststart','-metadata','title='+m['title'],module.with_suffix('.partial.mp4')],check=True)
    module.with_suffix('.partial.mp4').replace(module)
    print(f'{mid} delivered {frames} frames',flush=True)

if __name__=='__main__':
    if len(sys.argv)>1:ids=[int(i) for i in sys.argv[1:]]
    else:ids=[3,4,7,8,6,9,1,2,5]
    with ProcessPoolExecutor(max_workers=int(os.environ.get('CINEMA_JOBS','2'))) as pool:list(pool.map(render,ids))
