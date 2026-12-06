from art import *
from common import WORK, metric
from assemble import source
from visuals import still
from globe import globe as hologram
from PIL import ImageEnhance,ImageChops
from pathlib import Path
import shutil
W,H=1920,1080
P=WORK/'edit/cover'
P.mkdir(parents=True,exist_ok=True)
def fit(im,w,h,pos=(.5,.5)):return ImageOps.fit(im,(w,h),Image.Resampling.LANCZOS,centering=pos)
def frost(im):
 a=ImageEnhance.Color(im).enhance(.34)
 tone=ImageOps.colorize(ImageOps.grayscale(a),'#10233D','#FFFFFF',mid='#ABC5D2')
 return ImageEnhance.Contrast(Image.blend(a,tone,.59)).enhance(.93)
def obs(im,power=1.0):
 a=ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(1.08)
 tone=ImageOps.colorize(a,'#040811','#F1FFFF',mid='#518FAE')
 return ImageEnhance.Brightness(tone).enhance(power)
def sky(im):
 a=np.asarray(ImageOps.grayscale(im),dtype=float)/255
 p=np.power(np.maximum(0,a-.018),.74)
 return Image.fromarray(np.uint8(np.clip(np.array([0,0,0])+p[...,None]*[128,202,255],0,255)))
def blend(base,im,alpha):return Image.composite(im,base,Image.fromarray(np.uint8(np.clip(alpha,0,1)*255)))
def emblem(im,x,y,w):
 d=ImageDraw.Draw(im)
 txt(d,x,y,'CHRONOAI',40,HEAD,INK,maxw=w)
def chinese(d,x,y,s,size,c):txt(d,x,y,s,size,ZH,c)
def ticks(d,x0,x1,y,c):
 for i in range(61):
  x=x0+(x1-x0)*i/60;line(d,(x,y,x,y-(4 if i%5 else 11)),c,1)
def cap(d,x,y,s,c=INK):txt(d,x,y,s,18,MONO,c)
bay=still(source('bay'),292)
office=still(source('entry'),125)
station=still(source('o1'),266)
stars=still(source('o4'),143)
def platebox(im,x,y,w,h,picture,caption):
 d=ImageDraw.Draw(im);d.rounded_rectangle((x-3,y-3,x+w+3,y+h+37),5,fill='#F4F9FC',outline='#B0C5D2',width=1)
 im.paste(fit(frost(picture),w,h,(.6,.65)),(x,y));txt(d,x+7,y+h+10,caption,15,MONO,INK)
def a():
 im=Image.new('RGB',(W,H),'#F5F7FA');im.paste(DARK,(960,0,W,H));d=ImageDraw.Draw(im)
 emblem(im,68,35,238);txt(d,925,58,'SINGAPORE',19,MONO,MUT,'rm')
 txt(d,1005,58,'THE OMEGA INSTITUTE',20,MONO,'#E0F2FD','lm');txt(d,1850,58,'LIVE.TRURETURING.ORG',18,MONO,ICE,'rm')
 # The image field is panoramic on either side of the mechanical centre seam.
 boxh=566;left=fit(frost(bay),960,boxh,(.55,.53));right=fit(obs(station,1.16),960,boxh,(.5,.48))
 gl=fit(sky(stars),960,boxh,(.83,.4));gl=ImageEnhance.Brightness(gl).enhance(.66);right=ImageChops.screen(right,gl)
 im.paste(left,(0,112));im.paste(right,(960,112));d=ImageDraw.Draw(im)
 platebox(im,56,409,320,165,office,'14F  /  SKY-OFFICE')
 # Native visual language for a fixed optical rail. Both daylight and glass meet on the same axis.
 line(d,(960,0,960,1080),'#64CDD9',2);line(d,(0,112,960,112),EDGE);line(d,(960,112,1920,112),'#204052')
 for x,y,w,h,c in [(25,137,909,517,'#F7FEFF'),(985,137,909,517,'#4DABB9')]:brackets(d,x,y,w,h,c,24)
 cap(d,70,704,'MARINA BAY  /  TIDE ARENA',MUT);txt(d,1850,704,f"ORBITAL STATION  /  {metric('observatory','galaxies')} TRUTH GALAXIES",18,MONO,ICE,'rt')
 d.ellipse((922,640,998,716),fill='#EAFBFF',outline=CYAN,width=2);taiji(d,960,678,26,INK,WHITE)
 # Single title in two inks preserves the exact 50/50 split.
 mask=Image.new('L',(W,H));md=ImageDraw.Draw(mask);title='THE AGE OF SHARED GLORY'
 size=170;size=int(size*1784/font(size,HEAD).getlength(title));txt(md,68,752,title,size,HEAD,255)
 inks=Image.new('RGB',(W,H),INK);inks.paste('#F5FAFF',(960,0,W,H));im.paste(inks,(0,0),mask)
 d=ImageDraw.Draw(im);chinese(d,72,916,'与智能体共创荣耀',48,INK);chinese(d,1007,920,'曜白',30,'#CBE8F4');line(d,(1091,934,1120,934),ICE,2);line(d,(1113,928,1120,934),ICE,2);line(d,(1091,944,1120,944),ICE,2);line(d,(1091,944,1098,950),ICE,2);chinese(d,1136,920,'星穹',30,'#CBE8F4')
 line(d,(70,992,916,992),EDGE);line(d,(1007,992,1850,992),'#254457')
 txt(d,70,1024,'VIRTUAL LAUNCH  ·  DEC 17  ·  10:00 A.M. SGT',24,MONO,INK,'lm');txt(d,1850,1024,'LIVE.TRURETURING.ORG',24,MONO,ICE,'rm')
 return im
def b():
 y,x=np.ogrid[:H,:W];base=field(1080,False).copy()
 bg=fit(frost(bay),W,790,(.6,.5));day=base.copy();day.paste(bg,(0,0))
 # Daylight lifts into the lower typesetting area along the same diagonal as the orbital sweep.
 strength=np.clip((y-285+x*.17)/426,0,1);day=blend(day,base,strength)
 dayd=ImageDraw.Draw(day);line(dayd,(68,114,878,114),'#849EA8')
 dayd.rounded_rectangle((48,21,330,98),7,fill='#F3F8FA');emblem(day,68,34,238)
 chamber=Image.new('RGB',(W,H),DARK)
 st=fit(sky(stars),W,H);chamber=ImageChops.screen(chamber,ImageEnhance.Brightness(st).enhance(.68))
 sphere=hologram().resize((620,620),Image.Resampling.LANCZOS);surf=Image.new('RGB',(W,H),'black');surf.paste(sphere,(1062,3));chamber=ImageChops.screen(chamber,surf)
 orb=fit(obs(station,1.33),886,510)
 # Feather the photographic plate into the same optical space.
 sy,sx=np.ogrid[:510,:886];feather=np.clip(np.minimum(np.minimum(sx/100,(885-sx)/100),np.minimum(sy/96,(509-sy)/85)),0,1)
 orb=blend(Image.new('RGB',orb.size,'black'),orb,feather);surf=Image.new('RGB',(W,H),'black');surf.paste(orb,(1064,473));chamber=ImageChops.screen(chamber,surf)
 # Smooth centreline changes direction once across the height of the poster.
 boundary=778+.68*y+88*np.sin((y/1080)*math.pi*1.8-.85)
 mask=np.broadcast_to(np.clip((x-boundary)*.63+.5,0,1),(H,W));im=blend(day,chamber,mask);d=ImageDraw.Draw(im)
 pts=[(float(boundary[yy,0]),yy) for yy in range(H)];d.line(pts,fill='#72D5EB',width=3)
 txt(d,1850,54,'THE OMEGA INSTITUTE',19,MONO,'#E1F5FF','rm')
 # Title has an intentional stepped rag, with enough solid daylight to stay readable at release-card size.
 for yy,s,sz in [(318,'THE AGE',164),(457,'OF SHARED',164),(601,'GLORY',197)]:
  txt(d,65,yy,s,sz,HEAD,INK if s!='GLORY' else BLUE)
 chinese(d,76,810,'与智能体共创荣耀',52,INK)
 platebox(im,748,723,332,148,office,'SINGAPORE  /  14F SKY-OFFICE')
 d=ImageDraw.Draw(im);taiji(d,int(boundary[455,0]),455,21,INK,WHITE)
 txt(d,70,953,'VIRTUAL LAUNCH  ·  DEC 17  ·  10:00 A.M. SGT',24,MONO,INK)
 ticks(d,72,1075,1030,'#97ADBD');txt(d,1850,1015,'LIVE.TRURETURING.ORG',24,MONO,ICE,'rm')
 return im
aa=a();bb=b()
aa.save(P/'cover_optA_taiji_split.jpg',quality=96,subsampling=0,optimize=True)
bb.save(P/'cover_optB_taiji_diagonal.jpg',quality=96,subsampling=0,optimize=True)
shutil.copyfile(P/'cover_optA_taiji_split.jpg',P/'v11_cover_master.jpg')
bb.save(P/'trailer-cover.jpg',quality=96,subsampling=0,optimize=True)
poster=aa.resize((1600,900),Image.Resampling.LANCZOS)
for q in range(92,55,-2):
 dest=P/'v11_poster_web.jpg';poster.save(dest,quality=q,optimize=True,subsampling=1,progressive=True)
 if dest.stat().st_size<350000:break
compare=Image.new('RGB',(3920,1240),'#EDF2F7');d=ImageDraw.Draw(compare)
for i,(im,s) in enumerate([(aa,'A  /  TAIJI SPLIT'),(bb,'B  /  DIAGONAL SWEEP')]):
 xx=26+i*1946;txt(d,xx,38,s,33,MONO,INK);compare.paste(im,(xx,102))
compare.save(P/'v11-cover-compare.jpg',quality=93,subsampling=0,optimize=True)
compare.thumbnail((1280,420));compare.save(P/'cover-review.jpg',quality=88)
