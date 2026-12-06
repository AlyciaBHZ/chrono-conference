"""Compare the visible caption well with the chapter's bilingual cue templates."""
import subprocess as sp
import cv2
import numpy as np
import sys

from common import WORK
from edit import caption
from master import chapters, writejson


def check(path):
    width,height = 960,61
    cmd = ['ffmpeg','-v','error','-threads','3','-i',path,'-map','0:v',
           '-filter_threads','1','-vf','scale=960:409:flags=area,format=gray,crop=960:61:0:348',
           '-threads','1','-f','rawvideo','-']
    verified = []
    blank = faults = 0
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for chapter in chapters():
            span = np.full(chapter['frame_count'],-1,'i4')
            templates = []
            for ix,cue in enumerate(chapter['cues']):
                span[cue['start_frame']:cue['end_frame_exclusive']] = ix
                box,pixels,_ = caption(cue['zh'],cue['en'])[0]
                x,y,right,bottom = box
                rgb = np.zeros((818,1920,3),'u1')
                rgb[y:bottom,x:right] = pixels
                gray = cv2.cvtColor(rgb[696:],cv2.COLOR_BGR2GRAY)
                sample = cv2.resize(gray,(width,height),interpolation=cv2.INTER_AREA)
                mask = sample>165
                if not mask.any():
                    raise ValueError('Caption core is empty: '+cue['id'])
                templates.append(mask)
            recall = [1.]*len(templates)
            for index in span:
                raw = proc.stdout.read(width*height)
                if len(raw)!=width*height:
                    raise ValueError('Short caption scan: '+str(path))
                current = np.frombuffer(raw,'u1').reshape(height,width)>130
                if index<0:
                    blank += 1
                    faults += bool(current.any())
                else:
                    mask = templates[index]
                    recall[index] = min(recall[index],float(current[mask].mean()))
            verified.extend(dict(id=cue['id'],minimum_recall=round(value,5))
                            for cue,value in zip(chapter['cues'],recall))
        if proc.stdout.read(1) or proc.wait():
            raise ValueError('Caption scan did not end at chapter boundary: '+str(path))
    report = dict(file=path.name,blank_frames=blank,blank_frames_with_glyphs=faults,cues=verified)
    writejson(WORK/'edit'/(path.stem+'.captions.json'),report)
    if min(r['minimum_recall'] for r in verified)<.65:
        raise ValueError('Visible caption recall below threshold in '+str(path))
    return report


if __name__=='__main__':
    from pathlib import Path
    for name in sys.argv[1:]:
        check(Path(name))
