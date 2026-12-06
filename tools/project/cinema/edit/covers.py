"""Render both posters on the native 1920 × 818 screening raster."""
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps

from art import HEAD, INK, MONO, ZH, taiji, txt
from assemble import source
from common import WORK
from visuals import still

W, H = 1920, 818


def grade(image, dark, light, mid):
    return ImageOps.colorize(ImageOps.grayscale(image),dark,light,mid=mid)


def cover(bay, station, starfield, teaser):
    image = Image.new('RGB',(W,H),'#EFF3F6')
    image.paste('#06101A',(960,0,W,H))
    day = Image.blend(bay,grade(bay,'#132B48','#FFFFFF','#AFCDD8'),.38)
    night = grade(station,'#06111E','#EDFAFF','#4D93AF')
    sky = grade(starfield,'#000000','#6CA5CF','#142841')
    left = ImageOps.fit(day,(960,440),centering=(.55,.54))
    right = ImageOps.fit(night,(960,440),centering=(.51,.53))
    sky = ImageOps.fit(sky,right.size)
    right = ImageChops.screen(right,ImageEnhance.Brightness(sky).enhance(.27))
    image.paste(left,(0,78))
    image.paste(right,(960,78))
    draw = ImageDraw.Draw(image)
    draw.line((960,78,960,518),fill='#8DDCEC',width=2)
    txt(draw,68,29,'CHRONOAI  /  MARINA BAY',23,MONO,INK)
    txt(draw,1850,53,'THE OMEGA INSTITUTE  /  ORBITAL STATION',22,MONO,'#C6EDF8','rm')
    taiji(draw,960,518,26,INK,'#F5FAFF')
    mask = Image.new('L',(W,H))
    txt(ImageDraw.Draw(mask),68,553,'THE AGE OF SHARED GLORY',113,HEAD,255,maxw=1784)
    ink = Image.new('RGB',(W,H),INK)
    ink.paste('#F5FAFF',(960,0,W,H))
    image.paste(ink,(0,0),mask)
    txt(draw,69,685,'与智能体共创荣耀',40,ZH,INK)
    txt(draw,1850,713,'VIRAL TEASER  /  01:14.500' if teaser else 'VIRTUAL LAUNCH  /  16:18',26,MONO,'#A9E2F5','rm')
    draw.line((68,752,907,752),fill='#9BB6C2')
    draw.line((1013,752,1850,752),fill='#335565')
    txt(draw,68,783,'DEC 17  ·  10:00 A.M. SGT',22,MONO,INK,'lm')
    txt(draw,1850,783,'LIVE.TRURETURING.ORG',22,MONO,'#A9E2F5','rm')
    return image


def render():
    output = WORK/'edit/cover'
    output.mkdir(parents=True,exist_ok=True)
    for teaser, filename, bay, station, sky in (
        (False,'v11_cover_master.jpg',292,266,143),
        (True,'trailer-cover.jpg',161,321,327),
    ):
        image = cover(still(source('bay'),bay),still(source('o1'),station),still(source('o4'),sky),teaser)
        image.save(output/filename,quality=96,subsampling=0,optimize=True)


if __name__=='__main__':
    render()
