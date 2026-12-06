from pathlib import Path
import subprocess as sp
from PIL import Image
import io
from functools import lru_cache
from common import ASSETS, WORK, archive_media, media

def live(key):
 return media(WORK/'live-ui', key + '_')

def archive(key):
 return archive_media(key)

# A segment is output duration, source, source in/out, source crop (x,y,w,h), optional optical-blue grade.
def segment(n,p,a,b,c=None,grade=False):return n,p,a,b,c,grade

def archival_segment(n,key,a,b,c=None,grade=False):
 path=archive(key)
 if path.parent==ASSETS:
  if key=='p1':
   a,b,c=round(a-22,2),round(b-22,2),None
  elif key=='c04':
   a,b,c=0,16.4,None
  elif key=='c05':
   a,b,c=0,5.5,(0 if c[0]<960 else 414,0,414,170)
  elif key=='ui05':
   x,y,w,h=c
   c=tuple(round(value*scale) for value,scale in zip((x,y,w,h),(1238/1920,696/1080,1238/1920,696/1080)))
 return segment(n,path,a,b,c,grade)

def config(k,h):
 dy=h-818;H=lambda a,b:int(a+b*dy)//2*2
 if k==0:
  return [((1008,H(255,.61),816,H(410,.31)),[segment(18,live('ui01'),0,14)],'CHRONOAI.FUN','LIVE WEB') ]
 if k==1:
  return [((760,H(227,.37),1064,H(445,.65)),[segment(6,archive('c02'),.3,20.2,(25,125,1870,777)),segment(8,live('ui02'),0,15.98,(190,0,1540,1056))],'SPATIAL RECONSTRUCTION','SCAN   /   ARENA')]
 if k==2:
  ht=H(210,.32);y=H(238,.19);y2=y+ht+73;ht2=H(110,.37)
  return [((934,y,890,ht),[archival_segment(12,'p1',22.0,28.5,(90,230,1170,365)),archival_segment(1.2,'p1',28.5,33.17,(90,315,1170,385)),archival_segment(8.8,'p1',33.17,35.98,(90,350,1170,375))],'NYXID CLI','PROXY SESSION'),
          ((934,y2,890,ht2),[segment(12,live('v1'),.3,6.47,(376,423,1200,258),True),segment(1.2,live('v1'),9.33,12.17,(376,423,1200,258),True),segment(8.8,live('v1'),12.17,13.96,(376,423,1200,258),True)],'VAULT FLOW','SCOPED PROXY')]
 if k==3:
  y=H(359,.28);ht=H(282,.63)
  return [((84,y,847,ht),[archival_segment(12,'ui05',0,7.99,(230,50,1460,857)),archival_segment(12,'ui05',8,15.98,(305,35,1430,735))],'ORNN   /   HECA','LIVE UI'),
          ((978,y,847,ht),[segment(6,live('v2'),.05,4.25,(399,120,1184,549),True),archival_segment(18,'c04',2,18.4,(112,245,1696,517),True)],'ENGINE   /   ENCRYPTED RELAY','LIVE SYSTEMS')]
 if k==4:
  # Only the display surfaces from the hardware capture go inside these optics.
  return [((93,H(367,.45),414,H(169,.23)),[archival_segment(20,'c05',18.1,23.6,(219,328,613,258),True)],'ESP32-P4','VOICE INPUT'),
          ((1410,H(367,.45),414,H(169,.23)),[archival_segment(20,'c05',18.1,23.6,(1070,314,710,275),True)],'CAMPUS PATROL','LINKED')]
 if k==5:
  return [((801,H(270,.27),1024,H(397,.68)),[segment(13,live('ui04'),0,15.99,(269,48,1375,895)),segment(9,live('v3'),3.0,13.97,(388,115,1200,728),True)],'OPS LEDGER   /   HARNESS','LIVE WORKFLOWS')]
 if k==6:
  return [((750,H(264,.26),1074,H(396,.67)),[segment(18,live('ui06'),0,23.98)],'LIVE.TRURETURING.ORG','MATRIX  //  LIVE DISPATCH')]
def filters(seg,w,h):
 n,p,a,b,c,grade=seg;v=[]
 if c:v+=['crop=%d:%d:%d:%d'%(c[2],c[3],c[0],c[1])]
 if grade:v+=['hue=s=0','format=rgb24','colorchannelmixer=rr=.72:gg=1.0:bb=1.09']
 # Fit critical interfaces in the active lens. Wide lenses crop only the focus area, never stretch text.
 v+=[f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=bicubic',f'crop={w}:{h}', 'setsar=1']
 return v
class Lens:
 def __init__(self,entry):self.box,self.segs,self.title,self.label=entry;self.idx=0;self.proc=None;self.left=0
 def read(self):
  x,y,w,h=self.box
  if self.left==0:
   self.close();s=self.segs[self.idx];self.idx+=1;n,p,a,b,c,grade=s
   v=filters(s,w,h);v+=['setpts=%.12f*(PTS-STARTPTS)'%(n/(b-a)),'fps=30','tpad=stop_mode=clone:stop_duration=1']
   self.left=round(n*30)
   self.proc=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(a),'-t',str(b-a),'-i',str(p),'-an','-filter_threads','2','-vf',','.join(v),'-frames:v',str(self.left),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1'],stdout=sp.PIPE)
  data=self.proc.stdout.read(w*h*3)
  if len(data)!=w*h*3:raise RuntimeError('Missing source frames '+str(self.segs[self.idx-1]))
  self.left-=1;return Image.frombytes('RGB',(w,h),data)
 def close(self):
  if self.proc:
   self.proc.stdout.close();code=self.proc.wait();self.proc=None
   if code:raise RuntimeError('Lens decoder failed '+str(code))
 def preview(self,t):
  x,y,w,h=self.box
  for s in self.segs:
   n,p,a,b,c,grade=s
   if t<n:break
   t-=n
  tm=a+(b-a)*t/n
  data=sp.check_output(['ffmpeg','-v','error','-ss',str(tm),'-i',p,'-vf',','.join(filters(s,w,h)),'-vframes','1','-f','mjpeg','pipe:1'])
  return Image.open(io.BytesIO(data)).convert('RGB')
