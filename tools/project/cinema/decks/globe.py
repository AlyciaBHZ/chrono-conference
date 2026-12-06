from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np,json
from common import WORK
from urllib.request import Request, urlopen

LAND = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_110m_land.geojson'


def globe(land_file=WORK / "decks/land.geojson"):
 if not land_file.exists():
  land_file.parent.mkdir(parents=True,exist_ok=True)
  with urlopen(Request(LAND,headers={'User-Agent':'cinema-pipeline/1'}),timeout=50) as response:
   payload=response.read()
  json.loads(payload)
  partial=land_file.with_suffix('.partial')
  partial.write_bytes(payload)
  partial.replace(land_file)
 # Orthographic Earth centred on maritime Asia, from the public-domain Natural Earth land outlines.
 atlas=Image.new('L',(2160,1080));d=ImageDraw.Draw(atlas)
 for feature in json.loads(land_file.read_text())['features']:
  geo=feature['geometry'];polys=[geo['coordinates']] if geo['type']=='Polygon' else geo['coordinates']
  for rings in polys:
   for j,ring in enumerate(rings):d.polygon([((lon+180)*6,(90-lat)*6) for lon,lat in ring],fill=255 if not j else 0)
 y,x=np.mgrid[:640,:640];u=(x-320)/287;v=(320-y)/287;r=u*u+v*v;z=np.sqrt(np.maximum(0,1-r));lat0=np.radians(11);lon0=np.radians(111)
 lat=np.arcsin(np.clip(v*np.cos(lat0)+z*np.sin(lat0),-1,1));lon=lon0+np.arctan2(u,z*np.cos(lat0)-v*np.sin(lat0))
 lon=np.degrees(lon);lat=np.degrees(lat);land=np.array(atlas)[np.int32((90-lat)*6).clip(0,1079),np.int32((lon+180)*6)%2160]/255
 shore=(abs(land-np.roll(land,1,0))+abs(land-np.roll(land,1,1))).clip(0,1)
 grid=(np.maximum(0,1-abs((lon+7.5)%15-7.5)*2)+np.maximum(0,1-abs((lat+7.5)%15-7.5)*2)).clip(0,1)
 stipple=((x%4==0)&(y%4==0)).astype(float)
 light=.55+.35*z-.17*v+.16*u
 lum=(.057+.27*land+.55*shore+.16*grid+.13*land*stipple+.19*(1-z)**3)*light
 glow=np.exp(-abs(np.sqrt(r)-1)*98)*.8
 a=np.uint8(np.clip((lum*(r<=1)+glow)[...,None]*[98,205,255],0,255))
 return Image.fromarray(a)
