"""Daylight product graphics. All coordinates are in a 1920 by 1080 design space."""
from pathlib import Path
from functools import lru_cache
from contextlib import contextmanager
from math import sin, cos, pi, tau, hypot, floor
import skia as sk
import numpy as np

from common import WORK, font_path

ROOT = WORK / 'deep-assets'
TYPE = {name: sk.Typeface.MakeFromFile(str(font_path(role))) for name,role in {
    'display':'head','body':'sans','mono':'mono','thin':'thin'}.items()}
assert all(TYPE.values())
INK='#101C2B'; NAVY='#0B1C32'; GLASS='#102840'; DARK='#061628'; RULE='#BFCBD3'
WHITE='#FFFFFF'; PAPER='#F7F9FC'; CERAMIC='#F4F1EE'; SLATE='#4B6174'
ICE='#A8DDED'; CYAN='#40D6ED'; BLUE='#164ED4'; SKY='#BCD7FF'
GREEN='#00785B'; MINT='#59EDBC'; RED='#B51B46'; ROSE='#FFD7E1'
TAU=tau

def rgb(s):
    return [int(s[j:j+2],16) for j in (1,3,5)]

def mix(a,b,u):
    u=max(0,min(1,u))
    return '#'+''.join(f'{round(x+(y-x)*u):02x}' for x,y in zip(rgb(a),rgb(b)))

def ease(t):
    u=max(0,min(1,t))
    return u*u*(3-2*u)

def wave(t): return .5+.5*sin(t)

@lru_cache(4096)
def paint(color,width=0):
    p=sk.Paint(Color=int('FF'+color[1:],16),AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

@lru_cache(2048)
def font(name,size):
    f=sk.Font(TYPE[name],size)
    f.setSubpixel(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f

class Art:
    def __init__(self):
        self.pix=np.empty((1080,1920,4),np.uint8)
        self.surface=sk.Surface(self.pix,colorType=sk.ColorType.kRGBA_8888_ColorType)
        self.c=self.surface.getCanvas()
    def rect(self,x,y,w,h,color,r=0,edge=None):
        box=sk.Rect.MakeXYWH(x,y,w,h)
        if color:self.c.drawRoundRect(box,r,r,paint(color))
        if edge:self.c.drawRoundRect(box,r,r,paint(edge,1.3))
    def grad(self,x,y,w,h,a,b,r=0):
        p=sk.Paint(AntiAlias=True)
        p.setShader(sk.GradientShader.MakeLinear([(x,y),(x+w,y+h)],[paint(a).getColor(),paint(b).getColor()]))
        self.c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,p)
    def txt(self,x,y,s,size=24,color=INK,face='body',align='left',limit=None):
        # y is the baseline. Fit only if the local text box needs it.
        s=str(s); f=font(face,size); width=f.measureText(s)
        if limit and width>limit:
            f=font(face,round(size*limit/width,1)); width=f.measureText(s)
        if align=='right':x-=width
        if align=='center':x-=width/2
        self.c.drawString(s,x,y,f,paint(color))
    def mono(self,x,y,s,size=18,color=SLATE,**kw):self.txt(x,y,s,size,color,'mono',**kw)
    def title(self,x,y,s,size=62,color=INK,**kw):self.txt(x,y,s,size,color,'display',**kw)
    def line(self,x,y,X,Y,color=RULE,w=1.2):self.c.drawLine(x,y,X,Y,paint(color,w))
    def circ(self,x,y,r,color,w=0):self.c.drawCircle(x,y,r,paint(color,w))
    def arc(self,x,y,r,start,span,col,width):self.c.drawArc(sk.Rect.MakeXYWH(x-r,y-r,r*2,r*2),start,span,False,paint(col,width))
    def poly(self,pts,color,w=0,close=False):
        p=sk.Path();p.moveTo(*pts[0])
        for x,y in pts[1:]:p.lineTo(x,y)
        if close:p.close()
        self.c.drawPath(p,paint(color,w))
    def cable(self,x,y,X,Y,t,color=BLUE,base=RULE,phase=0):
        # Cubic with horizontal tangencies at both ports.
        h=(X-x)*.47
        p=sk.Path();p.moveTo(x,y);p.cubicTo(x+h,y,X-h,Y,X,Y)
        self.c.drawPath(p,paint(base,1.6))
        u=(t*.27+phase)%1
        for j in range(10):
            v=(u-j*.006)%1;q=1-v
            px=q**3*x+3*q*q*v*(x+h)+3*q*v*v*(X-h)+v**3*X
            py=(q**3+3*q*q*v)*y+(v**3+3*q*v*v)*Y
            self.c.drawCircle(px,py,3.3-j*.20,paint(mix(color,base,j/13)))
    def chip(self,x,y,s,fg=BLUE,bg='#E2ECFF',size=17):
        width=font('mono',size).measureText(s)+26
        self.rect(x,y,width,32,bg,7);self.mono(x+13,y+22,s,size,fg);return width
    def dot(self,x,y,t,color=GREEN):
        self.circ(x,y,5,color);self.circ(x,y,7+3*wave(t*3),color,1)
    def spark(self,x,y,w,h,t,col=BLUE,seed=0):
        pts=[]
        for i in range(70):
            u=i/69; phase=u*8+seed+t*.92
            val=.5+.26*sin(phase)+.14*sin(phase*2.4)+.09*cos(phase*5)
            pts.append((x+u*w,y+h*(1-val)))
        self.poly(pts,col,2);self.circ(*pts[-1],3,col)
    @contextmanager
    def clip(self,x,y,w,h):
        self.c.save();self.c.clipRect(sk.Rect.MakeXYWH(x,y,w,h))
        try:yield
        finally:self.c.restore()
    @contextmanager
    def transform(self,x=0,y=0,s=1):
        self.c.save();self.c.translate(x,y);self.c.scale(s,s)
        try:yield
        finally:self.c.restore()
    def grid(self,x,y,w,h,step=32,col='#C4D1DC'):
        pts=[sk.Point(i,j) for i in range(int(x),int(x+w),step) for j in range(int(y),int(y+h),step)]
        self.c.drawPoints(sk.Canvas.kPoints_PointMode,pts,paint(col,1.7))
    def mark(self,x,y,r,dark=False):
        fg=WHITE if dark else INK;bg=NAVY if dark else PAPER
        self.circ(x,y,r,fg)
        self.arc(x,y,r*.5,-90,180,bg,r*.95)
        self.circ(x,y-r*.44,r*.43,fg);self.circ(x,y+r*.44,r*.34,bg)
        self.circ(x,y-r*.44,r*.12,CYAN);self.circ(x,y+r*.44,r*.11,BLUE)
    def knot(self,x,y,r,t,kind=0):
        # A rotating family of closed, projected torus sections. Depth drives the ink.
        for j in range(39):
            u=j*tau/39; pts=[]; depth=0
            for i in range(76):
                v=i*tau/75; tor=.67+.25*cos(v)
                ax=tor*cos(u+.48*sin(v+u*2));ay=.32*sin(v);az=tor*sin(u+.48*sin(v+u*2))
                a=.22*t+kind*.65; X=ax*cos(a)+az*sin(a);Z=-ax*sin(a)+az*cos(a)
                Y=ay*.76-Z*.65; xx=X*.90-Y*.22; yy=X*.22+Y*.90
                pts.append((x+r*xx,y+r*yy));depth+=Z
            self.poly(pts,mix('#33608B',CYAN if kind==0 else MINT,.49+depth/145),1.55)
    def chrome(self,brand,section,title,summary,t,dur,phase):
        self.grad(0,0,1920,1080,CERAMIC,PAPER)
        self.mark(70,47,21);self.title(106,61,brand,46)
        bx=106+font('display',46).measureText(brand)+36
        self.line(bx,29,bx,66);self.mono(bx+27,55,section.upper(),19)
        self.dot(1620,47,t);self.mono(1640,54,'SINGAPORE  /  SGT',18)
        self.line(48,90,1872,90)
        self.title(49,195,title,96,INK,limit=1130)
        self.mono(1870,178,summary,20,BLUE,align='right',limit=675)
        self.line(48,1017,1872,1017)
        self.mono(50,1055,phase,18,SLATE)
        self.rect(1404,1041,350,3,'#CAD6DF');self.rect(1404,1041,350*min(1,t/dur),3,BLUE)
        self.mono(1870,1054,f'{int(t)//60:02}:{int(t)%60:02}.{int(t*30+.01)%30:02}',19,INK,align='right')
    def panel(self,x,y,w,h,heading,dark=False):
        self.rect(x+1,y+4,w,h,'#D6DEE4',13)
        if dark:self.grad(x,y,w,h,GLASS,DARK,13)
        else:self.rect(x,y,w,h,WHITE,13,RULE)
        self.mono(x+24,y+37,heading,18,ICE if dark else SLATE)
        self.line(x+24,y+55,x+w-24,y+55,'#365266' if dark else '#DCE4E9')
    def icon(self,x,y,k,col=BLUE,s=1):
        with self.transform(x,y,s):
            if k in (0,1,6):
                self.rect(-15,-11,30,21,None,3,col);self.line(-8,14,8,14,col,2)
                if k==0:self.poly([(-9,-5),(-4,0),(-9,5)],col,2);self.line(0,5,7,5,col,2)
                if k==1:self.line(-13,-5,13,-5,col,2)
                if k==6:
                    for i in (-5,2):self.line(-10,i,9,i,col,2)
            elif k in (2,3):
                if k==3:self.rect(-6,-18,12,36,None,3,col)
                self.rect(-10,-14 if k==2 else -10,20,28 if k==2 else 20,PAPER,4,col)
                if k==2:self.line(-3,9,3,9,col,2)
                else:self.poly([(0,-6),(0,0),(4,3)],col,2)
            elif k==4:self.poly([(-14,-10),(14,-10),(14,7),(-1,7),(-10,14),(-10,7),(-14,7),(-14,-10)],col,2)
            elif k==5:
                self.rect(-6,-15,12,22,None,6,col);self.arc(0,0,11,0,180,col,2);self.line(0,11,0,16,col,2)
            else:
                self.arc(-7,0,8,85,220,col,2);self.arc(2,-4,10,202,156,col,2);self.arc(10,2,7,-80,170,col,2);self.line(-8,9,10,9,col,2)
