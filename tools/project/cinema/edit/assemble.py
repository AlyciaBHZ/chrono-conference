from collections import OrderedDict
from functools import lru_cache
import math
import cv2,numpy as np
from PIL import Image,ImageDraw
from common import WORK, SEED, archive_media, font, label_count, media, metric

CAMERA = {'entry':'v11_s01_', 'ascent':'v11_s07_', 'arena':'v11_screen2_arena_spatial',
          'ops':'v11_screen2_arena_ops', 'bay':'v11_screen3_', 'orbit':'v11_screen4_',
          'nyxid':'v11_screen1_lobby_nyxid', 'heca':'v11_screen1_lobby_ornn_heca'}
PLATES = {'lobby3':'m03_screen1_', 'lobby4':'m04_screen1_', 'hub':'m03_ui01_',
          'persona':'m03_ui02_', 'mission':'m03_ui03_', 'fleet':'m04_ui01_',
          'canvas':'m04_ui02_', 'registry':'m04_ui03_'}

def source(key):
    if key in CAMERA:
        return media(WORK/'camera',CAMERA[key])
    if key in PLATES:
        return media(WORK/'deep-assets'/PLATES[key][:3],PLATES[key])
    if key.startswith('deck'):
        return media(WORK/'decks','v11_'+key+'_*_cinema')
    if key in ('c02','ui05'):
        return archive_media(key)
    if key in ('p3','m2','m5','m6'):
        if any((SEED/'archive').glob(key+'_*.mp4')):
            return media(SEED/'archive',key+'_')
        return media(WORK/('live-ui' if key=='p3' else 'camera'),key+'_')
    return media(WORK/'live-ui',key+'_')
cv2.setNumThreads(1)
def mix(a,b,u):return cv2.addWeighted(a,1-u,b,u,0)
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def push(im,z,x=960,y=409):
    if abs(z-1)<1e-7:return im
    return cv2.warpAffine(im,np.float32([[z,0,x*(1-z)],[0,z,y*(1-z)]]),(1920,818),borderMode=cv2.BORDER_REFLECT_101)
def fit(im):
    if im.shape[:2]==(818,1920):return im
    a=cv2.resize(im,(1454,818),interpolation=cv2.INTER_AREA)
    return cv2.copyMakeBorder(a,0,0,233,233,cv2.BORDER_CONSTANT,value=(14,8,5))
class Reader:
    def __init__(self,key):
        self.key=key;self.c=cv2.VideoCapture(str(source(key)),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);self.cache=OrderedDict();self.pos=0;self.n=round(self.c.get(7))
        assert self.n,key
    def frame(self,i):
        i=max(0,min(self.n-1,i))
        if i not in self.cache:
            if self.pos>i or i-self.pos>30:
                self.pos=max(0,i-15) if self.pos>i else i;self.c.set(1,self.pos)
            while self.pos<=i:
                ok,img=self.c.read();assert ok,(self.key,i)
                self.cache[self.pos]=img;self.pos+=1
                if len(self.cache)>20:self.cache.popitem(last=False)
        return self.cache[i]
    def sample(self,x):
        i=math.floor(x+1e-7);u=x-i
        return self.frame(i) if u<1e-6 else mix(self.frame(i),self.frame(i+1),u)
def paint(im,layer):
    # Composite straight alpha in RGB only in the layer's occupied rectangle.
    box,pix,a=layer;x,y,x2,y2=box
    roi=im[y:y2,x:x2]; im[y:y2,x:x2]=cv2.add(cv2.multiply(roi,1-a,dtype=cv2.CV_8U),pix)
def ready(im):
    box=im.getbbox();ar=np.array(im.crop(box));a=np.repeat(ar[:,:,3:4]/255.,3,axis=2).astype('f4')
    return box,np.uint8(ar[:,:,:3][:,:,::-1]*a+.5),a
@lru_cache
def card(kind):
    im=Image.new('RGBA',(1920,818));d=ImageDraw.Draw(im)
    if kind.startswith('honor') or kind=='intro':
        index=['intro','honor1','honor2','honor3','honor4'].index(kind)
        header=['ORBITAL ARCHIVE','HONOR   I','HONOR   II','HONOR   III','HONOR   IV'][index]
        title=['Four original breakthroughs','The Refutation Star','The Logic Ratchet','The Endurance Ribbon','The Fellowship Citation'][index]
        figure=['THE OMEGA INSTITUTE','> 2.00034 ebits','2 frozen theorems','720 unbroken hours','127 decade-old problems'][index]
        detail=[f"{metric('observatory','galaxies')} TRUTH GALAXIES",'766 refutations   /   1,512 proofs','Verified truth persists. Blind spots shrink.',f"{label_count(metric('decks','frozen_theorems',223231))} frozen theorems",'223 scholars   /   32 joint papers   /   oldest 47 years'][index]
        d.rounded_rectangle((84,241,1017,650),radius=13,fill=(5,8,14,222),outline='#326274',width=2)
        d.line((84,282,84,609),fill='#38BDF8',width=5)
        d.text((135,284),header,font=font(25,'mono'),fill='#53D7F5');d.text((134,330),title,font=font(68),fill='#F1F5F9')
        d.line((135,437,958,437),fill='#315364');d.text((135,461),figure,font=font(48,'sans'),fill='#8AF2CE')
        d.text((135,566),detail,font=font(29,'sans'),fill='#D8EAF4')
    elif kind=='final':
        d.rectangle((0,0,1919,79),fill='#05080E');d.text((60,35),'◐   CHRONOAI   /   MARINA BAY',font=font(22,'mono'),fill='#D5F5FF',anchor='lm')
        d.text((1860,35),'THE OMEGA INSTITUTE   /   ORBITAL STATION',font=font(22,'mono'),fill='#9BDEF6',anchor='rm')
        d.rectangle((0,492,959,817),fill='#F4F1EE');d.rectangle((960,492,1919,817),fill='#05080E')
        d.line((960,80,960,492),fill='#70DCFA',width=3)
        d.ellipse((921,451,999,529),fill='#F4F1EE',outline='#38BDF8',width=2);d.pieslice((935,465,985,515),90,270,fill='#0B1220');d.ellipse((935,465,985,515),outline='#0B1220',width=2)
        title = 'We build glory together.'
        face = font(83)
        while face.getlength(title)>842:
            face = font(face.size-1)
        d.text((58,524),title,font=face,fill='#0B1220')
        d.text((1012,522),'与智能体共创荣耀',font=font(62,'zh'),fill='#F1F5F9')
        d.rectangle((0,627,1919,817),fill='#05080E')
        d.text((960,661),'Street Corner · Dec 17 · 10:00 a.m. SGT · live.trureturing.org · nyxid.ai · contact@chrono-ai.fun',font=font(27,'mono'),fill='#ADEBFF',anchor='mm')
        d.line((64,695,1856,695),fill='#2C5667')
    return ready(im)
def fx_frame(img,fx,progress,j,length,r,a,b):
    if img.shape[0]==1080:
        if fx=='witness':img=cv2.resize(img[105:881,50:1870],(1920,818))
        elif r.key.startswith(('ui','p','v','c08')):img=fit(img)
        else:img=img[125:943].copy()
    if fx=='glass':img=push(img,1.05+.12*progress,1300,390)
    if fx=='retreat':img=push(img,1+.06*(1-progress),890,390)
    if fx=='rebuild':
        img=img.copy();cv2.rectangle(img,(55,41),(399,92),(31,18,11),-1);cv2.putText(img,f'COMMIT   {1+round(86*progress):02d} / 87',(75,77),cv2.FONT_HERSHEY_DUPLEX,1,(245,229,197),1,cv2.LINE_AA)
    if fx=='star':
        img=r.frame(525+j) if j<15 else push(r.frame(539),1+.00047*(j-14),410,240)
    if fx=='slash' and j<8:
        img=img.copy();x=round(1850*j/8);cv2.line(img,(x,590),(x+160,200),(105,37,255),6,cv2.LINE_AA)
    if fx in ('atlas','books','witness','dag'):img=push(img,1+.009*progress,960,409) if fx!='dag' else img
    if fx=='sapphire':
        # The return starts on the same blue horizon as the outbound leg.
        g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        grade=cv2.merge((cv2.addWeighted(g,1.21,g,0,4),cv2.addWeighted(g,1.05,g,0,1),cv2.addWeighted(g,.65,g,0,0)));img=mix(grade,img,smooth((progress-.55)/.45))
    if fx.startswith('honor') or fx=='intro':
        img=img.copy();paint(img,card(fx))
    return img
class Shot:
    def __init__(self,rec,start):
        self.end,key,self.a,self.b,self.fx,self.fade=rec;self.r=Reader(key);self.start=start;self.length=self.end-start
        if self.fx=='final':self.orbit=Reader('o1');self.gal=Reader('o4')
        self.flow_cache=None
    def frame(self,n):
        j=n-self.start;p=max(0,min(1,j/max(1,self.length-1)));r=self.r
        a=self.a*30;b=self.b*30
        a,b=(a,b-1) if a<b else (a-1,b)
        x=a+(b-a)*p
        img=r.sample(x) if self.fx!='native' else r.frame(j)
        if self.fx=='flow':
            k=math.floor(x);u=x-k
            if 1e-5<u<.99999 and k<r.n-1:
                la,lb=r.frame(k),r.frame(k+1)
                if self.flow_cache is None or self.flow_cache[0]!=k:
                    gs=[cv2.resize(cv2.cvtColor(m,cv2.COLOR_BGR2GRAY),(480,205)) for m in (la,lb)]
                    mv=cv2.calcOpticalFlowFarneback(*gs,None,.5,3,13,2,5,1.1,0);mv=cv2.resize(mv,(1920,818))*4
                    self.flow_cache=(k,mv)
                mv=self.flow_cache[1];grid=xy()
                img=mix(cv2.remap(la,grid-u*mv,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(lb,grid+(1-u)*mv,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),u)
        img=fx_frame(img,self.fx,p,j,self.length,r,a,b)
        return img
@lru_cache
def xy():return np.stack(np.meshgrid(np.arange(1920,dtype='f4'),np.arange(818,dtype='f4')),axis=-1)
