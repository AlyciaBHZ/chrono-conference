from pathlib import Path
from io import BytesIO
import subprocess as sp
import json
from PIL import Image, ImageDraw, ImageFont
from verify import names,work,out

tiles=[
    (0,30,'Doorway · Daylight manifesto and ChronoAI wall'),
    (0,240,'Reception · Observatory above the reception desk'),
    (0,680,'Flower mats · Timber gallery'),
    (0,895,'Lounge · Companions and Marina Bay'),
    (1,211,'NyxID · HTTP 200'),
    (1,449,'NyxID · HTTP 401'),
    (2,135,'Ornn + heca · Skills and devices'),
    (2,409,'Ornn + heca · Reception pull-back'),
    (3,37,'Spatial reconstruction · Tide Arena'),
    (3,402,'Spatial reconstruction · 1,108 seats'),
    (4,93,'Operations · Nine AI teammates'),
    (4,404,'Operations · Harness and stadium wide'),
    (5,292,'NyxBot · Marina Bay waterfront'),
    (6,327,'Earth ascent · From atmosphere to hologram'),
    (6,469,'Earth ascent · Sapphire starfield and orbital grid'),
    (7,321,'Orbit · Earth, rocket, station and Omega screen')
]
w,h,cap=1920,818,87
sheet=Image.new('RGB',(4*w,4*(h+cap)),'#0b151e')
dr=ImageDraw.Draw(sheet)
from common import font as load_font
font=load_font(33,'head')
mono=load_font(29,'mono')
for tile,(idx,frame,title) in enumerate(tiles):
    x=tile%4*w;y=tile//4*(h+cap)
    # Integer frame selection from the delivered stream retains the entire scope image.
    png=sp.check_output(['ffmpeg','-v','error','-i',out/(names[idx]+'.mp4'),'-vf',f'select=eq(n\\,{frame})','-fps_mode','vfr','-frames:v','1','-c:v','png','-f','image2pipe','pipe:1'])
    im=Image.open(BytesIO(png));assert im.size==(w,h)
    sheet.paste(im,(x,y))
    dr.text((x+34,y+h+cap//2),title,font=font,fill='#e4edf1',anchor='lm')
    s,f=divmod(frame,30)
    tc=f'{s//60:02d}:{s%60:02d}:{f:02d}'
    dr.text((x+w-34,y+h+cap//2),tc,font=mono,fill='#a3c6cf',anchor='rm')
    if tile%4:dr.line((x,y+h+15,x,y+h+cap-15),fill='#425661',width=2)
sheet.save(out/'v11-four-screens-contact.jpg',quality=96,subsampling=0,optimize=True)
(work/'tiles.json').write_text(json.dumps([{'file':names[j]+'.mp4','frame':f,'caption':t} for j,f,t in tiles],indent=2))
sheet.thumbnail((2000,1000))
sheet.save(work/'sheet-review.jpg',quality=94)
