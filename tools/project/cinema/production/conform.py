import colorsys,subprocess as sp,concurrent.futures,sys
from pathlib import Path
from common import WORK, media

folder=WORK/'live-ui'
folder.mkdir(parents=True,exist_ok=True)
lut=folder/'ceramic.cube'
if not lut.exists():
 with lut.open('w') as f:
  f.write('TITLE "Ceramic and optical glass"\nLUT_3D_SIZE 33\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
  for bi in range(33):
   for gi in range(33):
    for ri in range(33):
     rgb=ri/32,gi/32,bi/32;h,s,v=colorsys.rgb_to_hsv(*rgb);deg=h*360
     if (deg<80 or deg>345) and s>.018:
      # Transfer amber/burnished interface accents to cobalt through luminance-matched RGB.
      weight=min(1,(s-.018)/.095)*min(1,(80-deg)/18 if deg<80 else (deg-345)/15)
      cool=colorsys.hsv_to_rgb(.547,min(.93,s*1.3),v)
      y0=sum(a*k for a,k in zip(rgb,(.2126,.7152,.0722)));y1=sum(a*k for a,k in zip(cool,(.2126,.7152,.0722)));cool=[min(1,x*y0/max(.001,y1)) for x in cool]
      rgb=[a+(b-a)*weight for a,b in zip(rgb,cool)]
     f.write('%.6f %.6f %.6f\n'%tuple(rgb))
def conform(i):
 src=media(folder/'raw',f'ui{i:02d}_')
 p=folder/src.name
 temporary=p.with_suffix('.partial.mp4')
 grade='scale=in_color_matrix=bt709:in_range=pc:out_range=pc,format=gbrp,lut3d=file='+lut.name+',' if i!=1 else ''
 vf=grade+'scale='+('in_range=pc:' if i==1 else '')+'out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-i',src,'-filter_threads','3','-vf',vf,'-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',temporary],cwd=folder,check=True)
 temporary.replace(p)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(conform,[int(i) for i in sys.argv[1:]] or (1,2,3,4,6)))
