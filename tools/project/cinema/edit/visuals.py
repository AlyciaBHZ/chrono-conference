"""Select signature stills from the ten delivered chapters."""
from PIL import Image
import cv2

from common import WORK
from master import chapters

SIGNATURE_SECONDS = [45.6,50.5,73.3,91.7,38,76,30,24.4,87,50.2]


def still(path, frame):
    decoder = cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    try:
        decoder.set(cv2.CAP_PROP_POS_FRAMES,frame)
        ok, image = decoder.read()
        if not ok:
            raise ValueError(f'Cannot decode frame {frame} of {path}')
        return Image.fromarray(cv2.cvtColor(image,cv2.COLOR_BGR2RGB))
    finally:
        decoder.release()


def thumbs():
    folder = WORK/'edit/modules'
    for row,seconds in zip(chapters(),SIGNATURE_SECONDS):
        file = folder/(row['id']+'.mp4')
        image = still(file,min(round(seconds*30),row['frame_count']-1))
        image.resize((1280,546),Image.Resampling.LANCZOS).save(file.with_suffix('.jpg'),quality=95,subsampling=0)


if __name__=='__main__':
    thumbs()
