from art import *
from screens import Lens,config
from pathlib import Path
import subprocess as sp,sys
from common import WORK, metric
names=['manifesto_daylight','spatial_daylight','nyxid_daylight','ornn_heca_daylight','nyxbot_daylight','ops_daylight','omega_cosmos']
sections=['MANIFESTO','SPATIAL WORLD CREATION','SCOPED DELEGATION','PORTABLE WORKSPACES','ALWAYS-ON HARDWARE','OPERATIONS','ORBITAL COMMAND']
dur=[18,14,22,24,20,22,18]
def footer(d,h,s,night=False):txt(d,70,h-46,s,18,MONO,ICE if night else MUT,'lm')
def strap(d,h,s,night=False):txt(d,70,h-90,s,40,HEAD,WHITE if night else INK,'lb',maxw=1780)
def scanner(d,cx,cy,r,t):
 # Independent rotor, radial sweep, acoustic trace, optical crosshairs.
 for k,fc in [(1,'#E1F2F8'),(.93,'#F6FCFF'),(.79,'#E7F5FB'),(.71,'#F4FCFF')]:
  rr=r*k;d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=fc,outline='#8FC3D6',width=1)
 for j in range(100):
  a=math.tau*j/100;rr=r*(.91 if j%5==0 else .96);line(d,(cx+rr*math.cos(a),cy+rr*math.sin(a),cx+r*math.cos(a),cy+r*math.sin(a)),BLUE if j%5==0 else '#93BECE',2)
 for k,shift in [(1,0),(.78,130),(.69,240)]:
  rr=r*k;d.arc((cx-rr,cy-rr,cx+rr,cy+rr),int(t*38+shift),int(t*38+shift+67),fill=CYAN,width=5)
 a=t*.68;d.pieslice((cx-r*.72,cy-r*.72,cx+r*.72,cy+r*.72),math.degrees(a)-19,math.degrees(a),fill='#CCF2FB')
 line(d,(cx,cy,cx+math.cos(a)*r*.77,cy+math.sin(a)*r*.77),CYAN,3)
 for i in range(3):
  a=i*2.12+.42;rr=r*(.49+.07*i);px=cx+math.cos(a)*rr;py=cy+math.sin(a)*rr
  d.ellipse((px-4,py-4,px+4,py+4),fill=GREEN)
 wave(d,cx-r*.7,cy-r*.21,r*1.4,r*.43,t*2.3,BLUE,7)
 txt(d,cx,cy-r*.38,'OPTICAL SCAN',14,MONO,BLUE,'mm');txt(d,cx,cy+r*.38,'“HEY NYX”',max(30,int(r*.24)),HEAD,INK,'mm')
def keycard(d,x,y,w,h,t):
 f=0 if t<12 else smooth((t-12)/1.2)
 muted=GREEN if t<12 else BLUE if t<13.2 else RED
 tint='#E1F9EF' if t<12 else '#E3F6FF' if t<13.2 else '#FFE5EB'
 d.rounded_rectangle((x+8,y+11,x+w+8,y+h+11),23,fill='#CCDCE5')
 d.rounded_rectangle((x,y,x+w,y+h),23,fill='#FBFEFF',outline='#AABECF',width=2)
 d.rounded_rectangle((x+9,y+9,x+w-9,y+h-9),18,outline='#DAE6EE')
 d.rounded_rectangle((x+25,y+24,x+100,y+83),12,fill='#E4F2F8',outline='#73ADBF',width=2)
 for j in (20,40,54):line(d,(x+28,y+25+j,x+98,y+25+j),'#91BDCA')
 for j in (21,49):line(d,(x+25+j,y+25,x+25+j,y+82),'#91BDCA')
 for j in range(3):d.arc((x+w-122-j*7,y+30-j*6,x+w-80+j*7,y+66+j*6),-48,48,BLUE,3)
 # Interlocking rails carry the access signal across the card surface.
 for j in range(4):
  yy=y+30+10*j;line(d,(x+128,yy,x+w-137,yy),'#D2E4EA')
  pos=(t*(123+9*j)+j*113)%(w-304)
  line(d,(x+128+pos,yy,x+170+pos,yy),muted,3)
 # A moving optical seal keeps the state change legible through the terminal hold.
 cx=x+w-121;cy=y+h*.34+19;rr=37
 for j in range(4):
  spin=t*77+j*90;d.arc((cx-rr,cy-rr,cx+rr,cy+rr),spin,spin+54,fill=muted,width=5)
 lockh=17;d.arc((cx-10,cy-16,cx+10,cy+8),180,360,fill=muted,width=3)
 d.rounded_rectangle((cx-15,cy-2,cx+15,cy+lockh),3,fill=muted)
 txt(d,x+30,y+h*.34,'NYXID SCOPED KEYCARD',43,HEAD,INK)
 label='HTTP 200 · LIVE EXECUTION' if t<12 else ('REVOKE · 1 COMMAND' if t<13.2 else 'HTTP 401 · INSTANTLY REVOKED')
 d.rounded_rectangle((x+23,y+h*.52,x+w-23,y+h*.76),8,fill=tint)
 color=muted;rad=5+2*math.sin(t*6);xx=x+50;yy=y+h*.64
 d.ellipse((xx-rad,yy-rad,xx+rad,yy+rad),fill=color);txt(d,x+72,yy,label,37,HEAD,color,'lm',w-114)
 txt(d,x+30,y+h*.86,'7-DAY KEYCARD  ·  MASTER VAULT SEALED' if t<13.2 else 'ZERO RESIDUAL RISK',17,MONO,MUT,'lm',w-66)
 if 12<=t<13.2:
  xx=x+18+(w-36)*f;line(d,(xx,y+13,xx,y+h-13),RED if f>.55 else CYAN,5)
def render(k,h,t,lenses,preview=False):
 im=field(h,k==6).copy();d=furniture(im,h,t,dur[k],sections[k],k==6);v=h-818
 if k==0:
  y=124+.19*v;wave(d,73,y,250,74+.07*v,t*1.3,BLUE,14)
  for j,s in enumerate(['TEAMMATES','OF FLESH','& BLOOD.']):
   txt(d,67+int((49-j*7)*(1-smooth((t-j*.11+.11)/.92))),y+100+j*(108+.14*v),s,int(146+.06*v),HEAD,BLUE if j==2 else INK,maxw=895)
  pY=int(h-174);d.rounded_rectangle((71,pY-10,759,pY+57),9,fill=WHITE,outline=EDGE);line(d,(91,pY+4,91,pY+42),CYAN,4);txt(d,113,pY+23,'GREAT AGENTS HAVE TASTE.',39,HEAD,INK,'lm')
  pill(d,70,h-66,'DEC 17 · 10:00 A.M. SGT · LIVE FROM SINGAPORE',BLUE,'#E5F5FC',15)
 elif k==1:
  headline(d,70,117+.18*v,'ANY SPACE ON EARTH,',640,70,t);headline(d,70,191+.19*v,'ALIVE IN DAYS.',625,77,t,BLUE)
  top=310+.28*v;step=112+.14*v
  for j,(val,tag,aside) in enumerate([(1,'SCAN','5.9 MB'),(metric('decks','rebuilds',87),'REBUILDS',''),(metric('decks','arena_seats',1108),'SEATS','')]):
   yy=top+j*step;line(d,(72,yy-14,674,yy-14),EDGE)
   txt(d,70,yy,count(val,t,.26*j),85,HEAD,INK);txt(d,342,yy+12,tag,38,HEAD,INK);txt(d,342,yy+62,aside,16,MONO,BLUE)
   if j<2:line(d,(636,yy+28,636,yy+57),CYAN,2);d.polygon([(631,yy+51),(641,yy+51),(636,yy+58)],fill=CYAN)
  pill(d,73,h-132,'0 FILM CREW',GREEN,'#DFF8ED');footer(d,h,'UNLOCKS · SPATIAL WORLD CREATION')
 elif k==2:
  headline(d,70,102+.08*v,'0 PASSWORDS EXPOSED. 55 LIVE SERVICES.',1770,80,t)
  keycard(d,85,231+.35*v,766,322+.30*v,t)
  strap(d,h,'NEVER PASTE A COMPANY PASSWORD INTO A CHAT BOX AGAIN.');footer(d,h,'UNLOCKS · SAFE AUTONOMOUS DELEGATION')
 elif k==3:
  for j,(x,n,tag,sub) in enumerate([(73,metric('decks','audited_skills',163),'AUDITED SKILLS','ORNN · SWAP ENGINES · 0 RESET'),(970,metric('decks','encrypted_devices',32),'ENCRYPTED DEVICES','HECA · PHONE · LAPTOP · REMOTE · 0 PLAINTEXT')]):
   yy=111+.12*v;num=count(n,t,.2*j);txt(d,x,yy,num,114,HEAD,BLUE);tw=font(114,HEAD).getlength(str(n));txt(d,x+tw+21,yy+40,tag,57,HEAD,INK,maxw=815-tw);txt(d,x,yy+132,sub,20,MONO,MUT)
  strap(d,h,'KEEP YOUR TEAM FOREVER. UPGRADE THE ENGINE ANYTIME.');footer(d,h,'ORNN  /  HECA')
 elif k==4:
  headline(d,70,104+.08*v,'24/7 EYES & VOICE. ALWAYS ON YOUR HARDWARE.',1780,82,t)
  cy=426+.48*v;r=168+.22*v;scanner(d,960,cy,r,t)
  for x,a,b in [(87,'100% ON-DEVICE PRIVATE','3 LANGUAGES (CN · EN · MY)'),(1403,'PHYSICAL COMPANIONS LINKED','24/7 CONTINUOUS VIGIL')]:
   pill(d,x,int(225+.32*v),a,BLUE,'#EAF7FC',15);pill(d,x,int(558+.69*v),b,GREEN,'#EEFBF6',16)
  txt(d,960,cy+r+22,'LIVE VOICE WAVEFORM',14,MONO,BLUE,'mt')
  strap(d,h,'HAND THE 24-HOUR SUPERVISION YOU HATE TO AN AI PARTNER THAT NEVER BLINKS.');footer(d,h,'UNLOCKS · 24/7 AUTONOMOUS VIGILANCE — STORES · LABS · CLINICS · FACTORIES')
 elif k==5:
  headline(d,70,104+.13*v,'9 AI TEAMMATES. ZERO 2 A.M. BURNOUT.',1775,82,t)
  y=242+.29*v;rw=303;rh=130+.34*v
  vals=[(count(metric('decks','workflows',102),t)+'/'+str(metric('decks','workflow_total',120)),'WORKFLOWS'),(count(metric('decks','tests',931),t,.2),'TESTS'),('3m 23s','SOCIAL'),('29 s','CONCIERGE')]
  for j,(a,b) in enumerate(vals):
   x=72+(j%2)*337;yy=y+(j//2)*(rh+18);d.rounded_rectangle((x,yy,x+rw,yy+rh),10,fill=WHITE,outline=EDGE)
   txt(d,x+18,yy+18,a,72,HEAD,BLUE if j==0 else INK,maxw=rw-37);txt(d,x+20,yy+rh-24,b,17,MONO,MUT,'lm')
   line(d,(x+1,yy+rh-2,x+rw*(.34+.59*smooth(t/2.3)),yy+rh-2),CYAN,3)
  strap(d,h,'ONE SOLO FOUNDER. A WORLD-CLASS COMPANY FROM DAY ONE.');footer(d,h,'OPERATIONS  /  REHEARSAL TELEMETRY')
 elif k==6:
  headline(d,70,105+.12*v,f"ORBITAL COMMAND STATION & {metric('observatory','galaxies')} TRUTH GALAXIES.",1780,80,t,WHITE)
  x=72;y=223+.22*v;row=75+.15*v;d.rounded_rectangle((x,y,x+606,y+row*5+56),10,fill='#091824',outline='#2F6076')
  for j,(a,b) in enumerate([(str(metric('observatory','departments')),'OPTICAL-GLASS DEPARTMENTS'),('500','HANDOFFS / NIGHT'),('120','LEAN 4 FREEZES / 9H'),(str(metric('observatory','truth_nodes')), 'CLICKABLE STARFIELD NODES'),(str(metric('decks','frozen_theorems',223231)),'FROZEN THEOREMS')]):
   yy=y+j*row;line(d,(x+18,yy+row-1,x+587,yy+row-1),'#264355')
   txt(d,x+19,yy+row*.5,count(int(a.replace(',','')),t,j*.10),int(48+.025*v),HEAD,ICE,'lm',161)
   txt(d,x+185,yy+row*.5,b,19,MONO,'#E1EFF6','lm',400)
  txt(d,x+20,y+row*5+27,'ORBITAL VOICE GUIDE',18,MONO,'#62DFC1','lm')
  strap(d,h,'EVERY GLOWING STAR IS A CLICKABLE THEOREM VERIFIED BY LEAN 4.',True);footer(d,h,'LAUNCH SNAPSHOT  /  ORBITAL OBSERVATORY',True)
 for l in lenses:
  x,y,w,hh=l.box;panel(im,l.box,l.title,l.label,t,k==6);frame=l.preview(t) if preview else l.read();im.paste(frame,(x,y))
 return im
def movie(k,h):
 lenses=[Lens(q) for q in config(k,h)];slug=f'v11_deck{k:02}_{names[k]}_'+('cinema' if h==818 else 'screen16x9')
 p=WORK/'decks'/(slug+'.mp4')
 p.parent.mkdir(parents=True, exist_ok=True)
 tmp=p.with_suffix('.partial.mp4')
 enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'1920x{h}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-filter_threads','2','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',tmp],stdin=sp.PIPE)
 try:
  for f in range(dur[k]*30):enc.stdin.write(render(k,h,f/30,lenses).tobytes())
 finally:
  enc.stdin.close();rc=enc.wait()
  for l in lenses:l.close()
 if rc:raise RuntimeError(slug)
 tmp.replace(p)
 print('FINISHED',p,flush=True)
if __name__=='__main__':
 if len(sys.argv)==1:
  for deck in range(7):
   for height in (818,1080):
    movie(deck,height)
 else:
  movie(int(sys.argv[1]),int(sys.argv[2]))
