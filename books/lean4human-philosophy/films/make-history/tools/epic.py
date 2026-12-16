# Add cinematic low-end hits (sub booms and brass-like swells) to the house score bed.
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
path = sys.argv[1]
bed, sr = sf.read(path, dtype='float32')
def clock(s): return np.arange(int(s * sr)) / sr
def place(sig, at, g):
    a = int(at * sr); b = min(len(bed), a + len(sig))
    if b > a: bed[a:b] += (sig[:b - a, None] if sig.ndim == 1 else sig[:b - a]) * g
def boom(dur=2.2):
    t = clock(dur); f = 34 + 40 * np.exp(-t * 7)
    s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 1.6) * np.minimum(1, t / .004)
    n = np.random.default_rng(1).normal(0, 1, len(t)) * np.exp(-t * 30)
    n = sosfilt(butter(2, 900, fs=sr, output='sos'), n)
    return s + .35 * n
def braam(dur=3.2, root=38):
    t = clock(dur); out = np.zeros(len(t))
    rng = np.random.default_rng(root)
    for semi, g in ((0, 1), (12, .8), (19, .55), (24, .4), (-12, .7)):
        f = 440 * 2 ** ((root + semi - 69) / 12)
        for d in (-.12, 0, .13):
            ph = rng.random()
            out += g * (2 * ((f * (1 + d / 100) * t + ph) % 1) - 1)
    env = np.minimum(1, t / .09) * np.exp(-t * .9)
    # filter swell: open fast, close slowly, applied in blocks
    y = np.zeros(len(t)); blk = 1024
    for i in range(0, len(t), blk):
        tt = t[i]; fc = 180 + 2600 * np.exp(-tt * 1.4) * min(1, tt / .12 + .2)
        sos = butter(2, fc, fs=sr, output='sos'); y[i:i + blk] = sosfilt(sos, out[i:i + blk])
    return y * env / 8
st = lambda m: np.stack([m, m], 1)
hits = [(27.95, 'boom', .55), (33.45, 'boom', .3), (39.5, 'braam', .5), (39.5, 'boom', .6), (62.38, 'boom', .6), (62.38, 'braam', .4), (67.3, 'braam', .5), (67.3, 'boom', .45), (68.72, 'boom', .5)]
for at, kind, g in hits:
    place(st(boom() if kind == 'boom' else braam()), at, g)
# opening drone swell
t = clock(8.0); dr = sum(np.sin(2 * np.pi * f * t) for f in (36.7, 73.4, 110.0)) / 3
place(st(dr * np.sin(np.pi * t / 8.0) ** 2 * .35), 0, 1)
peak = np.abs(bed).max(); print('peak', round(float(peak), 3))
if peak > .98: bed *= .98 / peak
sf.write(path, bed, sr)
