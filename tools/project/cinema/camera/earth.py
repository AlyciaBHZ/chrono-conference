"""Prepare the four Earth textures sampled by the v11 surface shader."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

TEXTURES = 'https://www.solarsystemscope.com/textures/download/'
WORLD = TEXTURES+'2k_earth_daymap.jpg'
CLOUDS = TEXTURES+'2k_earth_clouds.jpg'
IMAGERY = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile'
NAMES = ('earth.jpg','cloud-mask.jpg','regionwide.jpg','straits.jpg')


def photo(url):
    with urlopen(Request(url,headers={'User-Agent':'cinema-pipeline/1'}),timeout=90) as response:
        return Image.open(BytesIO(response.read())).convert('RGB')


def mosaic(zoom, x, y, count):
    target = Image.new('RGB',(count*256,count*256))
    coords = [(col,row) for row in range(count) for col in range(count)]

    def tile(position):
        col,row = position
        return photo(f'{IMAGERY}/{zoom}/{y+row}/{x+col}')

    with ThreadPoolExecutor(max_workers=6) as pool:
        for (col,row),image in zip(coords,pool.map(tile,coords)):
            target.paste(image,(col*256,row*256))
    return target


def prepare(folder):
    folder.mkdir(parents=True,exist_ok=True)
    sources = (
        lambda: photo(WORLD),
        lambda: photo(CLOUDS).convert('L'),
        lambda: mosaic(7,94,56,14),
        lambda: mosaic(10,802,504,10),
    )
    for name,load in zip(NAMES,sources):
        target = folder/name
        if not target.is_file():
            temporary = target.with_suffix('.partial.jpg')
            load().save(temporary,quality=95)
            temporary.replace(target)
