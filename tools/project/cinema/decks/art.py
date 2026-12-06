from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
import math
from functools import lru_cache
from pathlib import Path
from common import font as load_font
INK='#0B1220';MUT='#465E73';BLUE='#0279B5';CYAN='#06B6D4';GREEN='#078663';RED='#D41847';EDGE='#CBD5E1';ICE='#6BD8FC';DARK='#05080E';WHITE='#FFFFFF';MONO='mono';HEAD='head';SANS='sans';NAR='narrow';ZH='zh'

def font(size,face):
 return load_font(int(size), {HEAD:'head',NAR:'thin',SANS:'sans',MONO:'mono',ZH:'zh'}[face])
def txt(d,x,y,text,size,face=HEAD,color=INK,anchor='lt',maxw=None):
 text=str(text);f=font(size,face)
 if maxw and f.getlength(text)>maxw:f=font(int(size*maxw/f.getlength(text)),face)
 d.text((round(x),round(y)),text,font=f,fill=color,anchor=anchor)
def line(d,p,c,w=1):d.line(tuple(round(a) for a in p),fill=c,width=w)
def mix(a,b,u):return a+(b-a)*u
def smooth(u):
 u=max(0,min(1,u));return u*u*(3-2*u)
def count(n,t,offset=0,duration=1.8):return f'{round(n*smooth((t-offset+.15)/duration)):,}'
def taiji(d,x,y,r,ink=INK,bg=WHITE,right=False):
 b=(x-r,y-r,x+r,y+r);d.ellipse(b,fill=bg,outline=ink,width=2);d.pieslice(b,90 if not right else -90,270 if not right else 90,fill=ink)
def wave(d,x,y,w,h,t,c=CYAN,threads=10):
 for k in range(threads):
  u=k/max(1,threads-1);pts=[]
  for j in range(125):
   v=j/124;env=math.sin(math.pi*v)**.8;theta=v*math.pi*4.4+t*.83+(u-.5)*1.9
   off=math.sin(theta)*(.58+.26*math.sin(u*math.pi))+.19*math.sin(2*theta+.3)
   pts.append((x+w*v,y+h*(.5+.47*env*off)))
  d.line(pts,fill=c if k%3 else BLUE,width=2 if w>200 else 1)
def pill(d,x,y,text,c=BLUE,bg='#E7F5FD',size=17):
 f=font(size,MONO);w=math.ceil(f.getlength(text))+48;h=size+24
 d.rounded_rectangle((x,y,x+w,y+h),h//2,fill=bg,outline=c,width=1);d.ellipse((x+14,y+h//2-3,x+20,y+h//2+3),fill=c);txt(d,x+29,y+h//2,text,size,MONO,c,'lm');return w
def brackets(d,x,y,w,h,c,arm=19):
 for i,j,dx,dy in [(x,y,1,1),(x+w,y,-1,1),(x+w,y+h,-1,-1),(x,y+h,1,-1)]:
  line(d,(i,j,i+arm*dx,j),c,2);line(d,(i,j,i,j+arm*dy),c,2)
@lru_cache(None)
def field(h,night):
 y,x=np.ogrid[:h,:1920]
 if night:
  z=np.exp(-(((x-1420)/890)**2+((y-h*.52)/580)**2));a=np.uint8(np.clip(np.array([5,8,14])+z[...,None]*[4,15,25],0,255))
 else:
  z=np.exp(-(((x-1420)/890)**2+((y-h*.65)/520)**2));a=np.uint8(np.clip(np.array([250,252,255])-z[...,None]*[18,15,8],0,255))
 im=Image.fromarray(a);d=ImageDraw.Draw(im);grid='#162633' if night else '#DFE8F1'
 for xx in [38,70,482,960,1438,1850,1882]:line(d,(xx,75,xx,h-67),grid)
 for yy in range(106,h-68,92):
  line(d,(38,yy,1882,yy),grid)
  for xx in (70,482,960,1438,1850):
   line(d,(xx-3,yy,xx+3,yy),'#2A4555' if night else '#BCCDDC');line(d,(xx,yy-3,xx,yy+3),'#2A4555' if night else '#BCCDDC')
 if night:
  rng=np.random.default_rng(601)
  for xx,yy,b in zip(rng.integers(10,1910,1350),rng.integers(75,h-66,1350),rng.integers(32,117,1350)):
   d.point((xx,yy),fill=(int(b*.62),int(b*.85),int(b)))
 return im
def furniture(im,h,t,dur,section,night=False):
 d=ImageDraw.Draw(im);fg=WHITE if night else INK;mid='#9AB4C8' if night else MUT;accent=ICE if night else BLUE
 taiji(d,82,41,12,fg,DARK if night else WHITE,night)
 txt(d,108,41,'THE OMEGA INSTITUTE  ·  DEEP-SPACE POLARITY  ·  LIVE.TRURETURING.ORG' if night else 'CHRONOAI  ·  DAYLIGHT POLARITY',17,MONO,fg,'lm')
 txt(d,1850,41,section,19,MONO,mid,'rm')
 # Optical carrier in the header moves continuously through each edit.
 for i in range(63):
  xx=1270+i*4;envelope=math.sin(math.pi*i/62)**.60
  amplitude=2+envelope*(4+10*(.5+.5*math.sin(i*.18-t*4.2))**2+5*(.5+.5*math.sin(i*.31+t*5.0)))
  line(d,(xx,40-amplitude,xx,40+amplitude),accent if i%4 else mid,2)
 line(d,(70,74,1850,74),'#304C60' if night else EDGE)
 # Moving registration marks skim the architectural rails.
 for j in range(3):
  yy=99+j*int((h-160)/3);xx=78+((t*(66+18*j)+j*573)%1700)
  line(d,(xx,yy,xx+64,yy),'#24617C' if night else '#A7D4E3',2)
 line(d,(70,h-69,1850,h-69),'#314C62' if night else EDGE)
 for i in range(81):
  x=70+i*22.25;line(d,(x,h-19,x,h-23-(i%5==0)*5),'#496070' if night else '#AAC0CD')
 x=70+1780*t/dur;line(d,(x,h-29,x,h-14),accent,3)
 return d
def panel(im,box,title,label,t,night=False):
 x,y,w,h=map(int,box);d=ImageDraw.Draw(im);fg=ICE if night else BLUE
 d.rounded_rectangle((x-11,y-48,x+w+11,y+h+12),14,fill='#112431' if night else '#CFDBE4')
 d.rounded_rectangle((x-11,y-51,x+w+11,y+h+8),14,fill='#0A1620' if night else '#FCFEFF',outline='#477F94' if night else '#B3C7D5',width=1)
 txt(d,x+11,y-25,title,16,MONO,'#CFEFFD' if night else INK,'lm')
 txt(d,x+w-13,y-25,label,14,MONO,fg,'rm')
 line(d,(x+1,y-3,x+w-1,y-3),'#386578' if night else '#CADAE2')
 brackets(d,x-2,y-2,w+4,h+4,fg,12)
def headline(d,x,y,words,maxw,size,t,c=INK):txt(d,x+round(28*(1-smooth(t/.8))),y,words,size,HEAD,c,maxw=maxw)
