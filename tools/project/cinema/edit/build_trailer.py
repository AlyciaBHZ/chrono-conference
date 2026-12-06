"""Prepare the original v12 trailer premix and render the frame-locked insertion."""
import os
import subprocess
import sys
from pathlib import Path

from common import SEED, WORK
from qa import ff, measure


def build():
    output = WORK/'edit/trailer'
    output.mkdir(parents=True,exist_ok=True)
    premix = Path(os.environ.get('CINEMA_TRAILER_MIX', SEED/'trailer/teaser-premix.wav'))
    levels = measure(premix)
    ff('-i',premix,'-af',f"volume={-14-float(levels['input_i'])}dB,"
       'alimiter=limit=0.815:level=0:attack=5:release=60:latency=1',
       '-c:a','aac','-ar','48000','-ac','2','-b:a','256k','-movie_timescale','48000',
       output/'new.m4a')
    for stage in ('books_shot.py','trailer_final.py'):
        subprocess.run([sys.executable,Path(__file__).with_name(stage)],check=True)


if __name__=='__main__':
    build()
