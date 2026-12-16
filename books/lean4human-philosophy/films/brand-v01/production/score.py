"""Score, sound design and mix for the Lean4Human brand film (75 s, 48 kHz stereo).

  python score.py            -> out/music.wav (bed), out/sfx.wav, out/mix.wav (mastered, -14 LUFS)

Everything is synthesised here, on the shared clock in timeline.py. Narration comes from tts.py
(out/vo.json + out/tts/*.wav). The ducking and two-pass loudness master follow
ChronoAIProject/chrono-conference theme/film/mix.py (Apache-2.0, adapted from trureturing-film).
"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL
from timeline import ss, clamp

SR = 48000
TAU = math.tau
N = int((TL.T + 0.5) * SR)
rng = np.random.default_rng(75)


def clock(sec): return np.arange(int(round(sec * SR))) / SR
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def bus(): return np.zeros((N, 2), np.float64)


def env(t, a, r):
    d = len(t) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.clip((d - t) / max(r, 1e-4), 0, 1)


def place(b, at, snd, gain=1.0, pan=0.0):
    s0 = int(round(at * SR)); snd = np.asarray(snd)
    lo, hi = max(0, s0), min(len(b), s0 + len(snd))
    if lo >= hi: return
    part = snd[lo - s0:hi - s0] * gain
    if part.ndim == 2:
        b[lo:hi] += part
    else:
        b[lo:hi, 0] += part * math.sqrt((1 - pan) / 2) * math.sqrt(2)
        b[lo:hi, 1] += part * math.sqrt((1 + pan) / 2) * math.sqrt(2)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, fs=SR, btype=kind, output="sos"), x, axis=0)


# ---------------------------------------------------------------- instruments
def pad_note(m, dur, a=0.8, r=1.4, cut=1800.0, det=0.0025, wide=0.5):
    """two detuned, softly filtered saws, panned apart"""
    t = clock(dur); f = hz(m); e = env(t, a, r); out = np.zeros((len(t), 2))
    for side in (-1, 1):
        ph = TAU * f * (1 + side * det) * t + rng.uniform(0, TAU)
        w = sum(np.sin(h * ph) / (h * math.sqrt(1 + (h * f / cut) ** 4)) for h in range(1, 9))
        out[:, 0 if side < 0 else 1] += w * e * (1 + side * wide) / 2
        out[:, 1 if side < 0 else 0] += w * e * (1 - side * wide) / 2
    return out


def chord(b, at, dur, notes, gain, **kw):
    for m in notes: place(b, at, pad_note(m, dur, **kw), gain)


def pluck(m, dur=0.9, bright=1.0):
    t = clock(dur); f = hz(m)
    w = sum(np.sin(TAU * h * f * t) * np.exp(-t * (2.2 + h * 1.6 / bright)) / h for h in range(1, 7))
    return w * env(t, 0.003, 0.08)


def bell(f, dur=2.4):
    t = clock(dur); p = TAU * f * t
    return env(t, 0.004, 0.2) * (np.sin(p) * np.exp(-2.2 * t) + 0.38 * np.sin(2.01 * p) * np.exp(-4.5 * t)
                                 + 0.18 * np.sin(3.94 * p) * np.exp(-7 * t) + 0.08 * np.sin(5.4 * p) * np.exp(-10 * t))


def boom(dur=2.4, f0=62, f1=34):
    t = clock(dur)
    ph = TAU * (f1 * t + (f0 - f1) / 6.0 * (1 - np.exp(-6 * t)))
    body = np.sin(ph) * np.exp(-1.8 * t)
    nz = filt(rng.normal(0, 1, len(t)), "lowpass", 900) * np.exp(-28 * t) * 0.5
    return (body + nz) * env(t, 0.004, 0.3)


def riser(dur, f0=180, f1=1400):
    t = clock(dur); x = t / dur
    nz = filt(rng.normal(0, 1, len(t)), "highpass", 2500) * x ** 3 * 0.35
    ph = TAU * np.cumsum(f0 * (f1 / f0) ** (x ** 2)) / SR
    tone = np.sin(ph) * x ** 2 * 0.25
    return (nz + tone) * env(t, 0.05, 0.02)


def swell(dur):
    t = clock(dur); x = t / dur
    return filt(rng.normal(0, 1, len(t)), "bandpass", (300, 3000)) * x ** 2.4 * env(t, 0.1, 0.03)


def shimmer(dur, n=36, lo=1200, hi=4200, seed=0):
    r = np.random.default_rng(seed); t = clock(dur); out = np.zeros((len(t), 2))
    scale = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88]       # D major pentatonic-ish, high
    for k in range(n):
        m = r.choice(scale) + 12 * r.integers(0, 2); f = hz(m)
        if not (lo <= f <= hi * 2): f = f / 2
        am = 0.5 + 0.5 * np.sin(TAU * r.uniform(0.3, 1.6) * t + r.uniform(0, TAU))
        s = np.sin(TAU * f * t + r.uniform(0, TAU)) * am ** 3
        p = r.uniform(-0.8, 0.8)
        out[:, 0] += s * math.sqrt((1 - p) / 2); out[:, 1] += s * math.sqrt((1 + p) / 2)
    return out * env(t, dur * 0.35, dur * 0.3)[:, None] / n


def key_click(kind="key"):
    d = 0.045; t = clock(d)
    nz = rng.normal(0, 1, len(t))
    if kind == "space":
        c = filt(nz, "bandpass", (500, 1800)) * np.exp(-t * 120) + 0.4 * np.sin(TAU * 95 * t) * np.exp(-t * 70)
    elif kind == "back":
        c = filt(nz, "bandpass", (900, 2600)) * np.exp(-t * 170) + 0.3 * np.sin(TAU * 120 * t) * np.exp(-t * 80)
    else:
        f = rng.uniform(1500, 3200)
        c = filt(nz, "bandpass", (f * 0.6, f * 1.4)) * np.exp(-t * rng.uniform(150, 220)) + 0.25 * np.sin(TAU * 140 * t) * np.exp(-t * 90)
    return c * env(t, 0.0008, 0.01)


def mouse_click():
    t = clock(0.03); return filt(rng.normal(0, 1, len(t)), "bandpass", (2500, 6000)) * np.exp(-t * 300)


def carriage():
    """the typewriter's send: a short ratchet and a small bell"""
    t = clock(0.22); n = filt(rng.normal(0, 1, len(t)), "bandpass", (1200, 4000))
    rat = n * (0.5 + 0.5 * np.sign(np.sin(TAU * 38 * t))) * np.exp(-t * 9) * 0.35
    out = np.zeros(int(1.6 * SR)); out[:len(rat)] += rat
    out[int(0.05 * SR):] += 0.55 * bell(2093, 1.6 - 0.05)[:len(out) - int(0.05 * SR)]
    return out


def reverb(x, seconds=2.6, damp=3800, seed=3):
    r = np.random.default_rng(seed); t = clock(seconds)
    ir = np.stack([filt(r.normal(0, 1, len(t)), "lowpass", damp) * np.exp(-t * 6.9 / seconds) for _ in range(2)], 1)
    ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
    ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([fftconvolve(x[:, i], ir[:, i])[: len(x)] for i in range(2)], 1)
    return y


# ---------------------------------------------------------------- the cue sheet
def year_time(y):
    ts = np.linspace(9.0, 15.0, 3000)
    ys = np.array([TL.front_year(t) for t in ts])
    return float(ts[np.searchsorted(ys, y)])


def keys(sfx, s, a, b, gain=1.0, kind="key"):
    n = len(s)
    for i in range(1, n + 1):
        c = s[i - 1]
        k = kind if kind == "back" else ("space" if c == " " else "key")
        jit = rng.uniform(-0.012, 0.012)
        place(sfx, a + (b - a) * i / n + jit, key_click(k), gain * rng.uniform(0.75, 1.0), rng.uniform(-0.15, 0.15))


def build():
    mus, sfx = bus(), bus()
    D2, F2, A2, Bb1, C2, G1 = 38, 41, 45, 34, 36, 31
    # ---- act 1: a quiet room, a typewriter
    room = filt(rng.normal(0, 1, N), "lowpass", 380) * 0.012
    rm = np.array([ss(t, 0, 0.6) * (1 - ss(t, 8.8, 9.1)) + ss(t, 53.0, 53.4) * (1 - ss(t, 63.5, 65.5))
                   for t in np.arange(0, N, 480) / SR])
    room *= np.repeat(rm, 480)[:N]
    sfx[:, 0] += room; sfx[:, 1] += room
    for p in TL.P1:
        keys(sfx, p[0], p[1], p[2], 0.5)
        place(sfx, p[3], carriage(), 0.3, 0.1)
    keys(sfx, TL.D1[0], TL.D1[1], TL.D1[2], 0.5)
    chord(mus, 5.6, 3.5, [D2, A2 + 12], 0.5, a=2.4, r=0.4, cut=600)
    place(mus, 9.0, boom(2.0, 55, 36), 0.55)
    # ---- act 2: the technology tree
    beat = 60 / 112
    prog = [(9.2, [D2, A2, D2 + 12 + 3, D2 + 12 + 7]),            # Dm
            (11.8, [Bb1 + 12, F2 + 12, Bb1 + 24, Bb1 + 24 + 4]),  # Bb
            (13.6, [F2, C2 + 12, F2 + 12, F2 + 12 + 4]),          # F
            (15.0, [C2, G1 + 12 + 7, C2 + 12 + 4, C2 + 24 + 2]),  # Cadd9 (the AI burst)
            (17.0, [Bb1, F2, Bb1 + 24 + 4, Bb1 + 24 + 9]),        # Bbmaj7
            (19.4, [F2, C2 + 12, A2 + 12, F2 + 24 + 7]),          # F (the frontier is open)
            (22.3, [G1 + 12, D2 + 12, G1 + 24 + 3, D2 + 24 + 5])]  # Gm7-ish into the dive
    for i, (at, notes) in enumerate(prog):
        end = prog[i + 1][0] if i + 1 < len(prog) else 24.45
        lvl = 0.10 + 0.07 * ss(at, 9, 15) + (0.04 if 15 <= at < 19 else 0)
        chord(mus, at, end - at + 1.2, notes, lvl, a=0.9 if i else 2.0, r=1.2, cut=700 + 2200 * ss(at, 9, 17))
        place(mus, at, pad_note(notes[0] - 12, end - at + 0.8, a=0.6, r=0.8, cut=260), 0.22)
    # arpeggio: quiet at first, opening with the tree; double time after the AI burst
    arp_notes = {9.2: [62, 65, 69, 72], 11.8: [58, 62, 65, 70], 13.6: [60, 65, 69, 72],
                 15.0: [64, 67, 72, 74, 76, 79], 17.0: [62, 65, 69, 74, 77], 19.4: [65, 69, 72, 77], 22.3: [62, 67, 70, 74]}
    t = 9.4; k = 0; keys_t = sorted(arp_notes)
    while t < 24.3:
        cur = [arp_notes[x] for x in keys_t if x <= t][-1]
        step = beat / (4 if 15.0 <= t < 19.2 else 2)
        lvl = (0.05 + 0.09 * ss(t, 9.4, 14.9)) * (1 - 0.6 * ss(t, 19.2, 20.0)) * (1 + 0.5 * ss(t, 22.3, 24.2))
        place(mus, t, pluck(cur[k % len(cur)] + (12 if (k // len(cur)) % 2 and t > 15 else 0), 0.7, 1 + ss(t, 9, 16)), lvl, 0.35 * math.sin(k * 1.7))
        t += step; k += 1
    for y, name, _ in TL.MILESTONES:
        at = year_time(y) if y < 2017 else 14.9
        place(sfx, at, bell(hz(86 if y < 2017 else 93), 2.2), 0.10 if y < 2017 else 0.16, rng.uniform(-0.5, 0.5))
    place(mus, 13.4, swell(1.6), 0.10)
    place(mus, 15.0, boom(3.0, 70, 33), 0.75)
    place(mus, 15.0, shimmer(4.5, 30, seed=2), 0.9)
    place(mus, 19.4, shimmer(4.2, 24, seed=5), 0.6)
    place(mus, 22.3, riser(2.1, 160, 1600), 0.55)
    place(mus, 24.4, boom(2.6, 80, 30), 0.85)
    place(sfx, 24.4, bell(hz(81), 3.0), 0.14)
    # ---- act 3: the paper, the line, the proof
    chord(mus, 24.4, 9.0, [D2, A2], 0.20, a=1.0, r=1.5, cut=380)               # held low drone
    for i in range(18):                                                           # the paper's slow clock
        place(sfx, 24.9 + i * 0.5, pluck(93, 0.12, 2.0), 0.035, 0.3 if i % 2 else -0.3)
    chord(mus, 27.6, 2.4, [D2 + 24 + 3, D2 + 24 + 8], 0.06, a=1.6, r=0.6, cut=1200)  # "Is 2 really the limit?"
    sc = [74, 77, 79, 81, 84, 86]
    for i in range(46):                                                           # numbers arriving
        at = 29.75 + 2.95 * (i / 46) ** 0.8 + rng.uniform(-0.03, 0.03)
        place(sfx, at, pluck(sc[rng.integers(0, len(sc))], 0.35, 2.2), 0.035 * rng.uniform(0.6, 1), rng.uniform(-0.7, 0.7))
    place(mus, 31.6, swell(1.5), 0.05)
    place(sfx, 33.1, bell(hz(86), 3.0), 0.12, -0.2); place(sfx, 33.1, bell(hz(81), 3.0), 0.09, 0.2)
    place(mus, 32.9, riser(0.95, 300, 1200), 0.3)
    place(mus, 33.86, boom(3.0, 74, 32), 0.9)
    place(sfx, 33.86, bell(hz(90), 3.4), 0.22)
    chord(mus, 34.3, 5.0, [D2, A2, D2 + 24 + 4, A2 + 12, D2 + 24 + 9], 0.12, a=0.7, r=1.6, cut=2400)  # D major: the picardy turn
    place(mus, 34.3, shimmer(3.5, 20, seed=8), 0.5)
    place(sfx, 36.25, bell(hz(88), 2.6), 0.13, 0.25)                                # the kernel's check
    place(mus, 39.0, boom(1.6, 50, 34), 0.45)
    # ---- act 4: a million minds, one gate
    place(mus, 39.2, shimmer(10.0, 60, seed=11), 1.3)
    chord(mus, 39.3, 4.0, [D2, A2, D2 + 12 + 4], 0.12, a=1.6, r=0.8, cut=900)
    chord(mus, 43.0, 3.8, [Bb1, F2, Bb1 + 12 + 4, D2 + 24], 0.13, a=0.6, r=0.8, cut=1100)
    chord(mus, 46.6, 2.8, [G1 + 12, D2 + 12, G1 + 24 + 3], 0.11, a=0.4, r=1.2, cut=800)
    t = 40.0
    while t < 49.0:                                                              # a heartbeat that quickens with the wires
        place(mus, t, boom(0.5, 70, 44), 0.28 + 0.12 * ss(t, 43, 46))
        t += 0.75 - 0.2 * ss(t, 43.0, 45.5)
    place(mus, 43.0, riser(2.3, 220, 900), 0.18)
    for i in range(14):                                                          # the missed discoveries
        at = rng.uniform(46.9, 49.0)
        place(sfx, at, bell(hz(rng.choice([86, 88, 91, 93])) * rng.uniform(0.985, 1.015), 1.2), 0.06, rng.uniform(-0.8, 0.8))
    place(mus, 49.3, pad_note(D2 - 12 + 12, 2.2, a=0.4, r=0.6, cut=200), 0.4)
    place(mus, 49.4, swell(1.75), 0.32)
    place(mus, 49.5, riser(1.6, 120, 2400), 0.35)
    place(mus, 51.15, boom(3.4, 82, 30), 1.0)
    chord(mus, 51.15, 4.4, [D2, A2, D2 + 12, F2 + 12 + 1, A2 + 12, D2 + 24 + 4, D2 + 24 + 9], 0.13, a=0.25, r=2.6, cut=3200, wide=0.8)
    place(mus, 51.15, shimmer(3.8, 40, seed=13), 1.0)
    t = 51.25; k = 0
    while t < 53.0:
        cur = [74, 78, 81, 86, 81, 78]
        place(mus, t, pluck(cur[k % 6], 0.6, 2.0), 0.09, 0.4 * math.sin(k))
        t += beat / 4; k += 1
    # ---- act 5: the same desk, a different question
    place(mus, 53.1, pluck(62, 2.4, 0.8), 0.16)
    keys(sfx, "Summarize this paper.", TL.A5_DEL[0], TL.A5_DEL[1], 0.7, "back")
    keys(sfx, TL.A5_TYPE[0], TL.A5_TYPE[1], TL.A5_TYPE[2], 0.95)
    for i, m in enumerate([74, 78, 81]):
        place(sfx, TL.A5_SEND + i * 0.07, bell(hz(m + 12), 2.4), 0.10)
    chord(mus, 56.5, 6.6, [D2, A2, D2 + 12 + 4, A2 + 12], 0.08, a=1.2, r=1.0, cut=1300)
    place(sfx, TL.A5_CLICK, mouse_click(), 0.5); place(sfx, 61.25, mouse_click(), 0.4)
    for i in range(6): place(sfx, 59.0 + i * 0.38, pluck(86 + (i % 3) * 2, 0.2, 2.5), 0.04)
    place(sfx, TL.A5_PLAQUE, bell(hz(86), 3.0), 0.16); place(sfx, TL.A5_PLAQUE + 0.12, bell(hz(93), 2.6), 0.10)
    t = 57.0; k = 0
    while t < 68.0:
        prog5 = [62, 66, 69, 74] if t < 63 else ([58, 62, 65, 70] if t < 64.9 else ([65, 69, 72, 77] if t < 66.6 else [60, 64, 67, 72, 76]))
        lvl = 0.035 + 0.075 * ss(t, 62.5, 67.5)
        place(mus, t, pluck(prog5[k % len(prog5)] + (12 if k % 8 >= 4 else 0), 0.7, 1.6), lvl, 0.35 * math.sin(k * 1.3))
        t += beat / 2; k += 1
    chord(mus, 63.0, 2.0, [Bb1, F2, Bb1 + 12 + 4, D2 + 24, F2 + 24], 0.12, a=0.8, r=0.8, cut=1800)
    chord(mus, 64.9, 1.8, [F2, C2 + 12, F2 + 12 + 4, A2 + 12], 0.13, a=0.4, r=0.8, cut=2200)
    chord(mus, 66.6, 1.9, [C2, G1 + 12 + 7, C2 + 12 + 4, 64, G1 + 24 + 7], 0.15, a=0.3, r=0.6, cut=2600)
    place(mus, 66.4, riser(1.6, 200, 1800), 0.25)
    place(mus, 68.0, boom(2.0, 60, 32), 0.5)
    # ---- act 6: the seal, the question, the name
    place(mus, 68.0, shimmer(1.9, 48, lo=1600, hi=5000, seed=21), 1.1)
    chord(mus, 68.0, 2.2, [D2, A2, D2 + 12 + 4], 0.10, a=0.8, r=0.8, cut=1500)
    place(mus, 69.35, boom(2.6, 66, 33), 0.55)
    place(sfx, 69.4, bell(hz(74) * 0.5, 4.0), 0.24); place(sfx, 69.4, bell(hz(81), 3.0), 0.10)
    keys(sfx, "What is your AI doing tonight?", 70.1, 72.0, 0.95)
    place(sfx, 72.2, bell(2093, 2.2), 0.20)
    place(mus, 72.2, boom(3.0, 70, 30), 0.95)
    chord(mus, 72.2, 3.3, [D2, A2, D2 + 12, F2 + 12 + 1, A2 + 12, D2 + 24 + 4, D2 + 24 + 9], 0.15, a=0.08, r=2.4, cut=2800, wide=0.8)
    place(mus, 72.2, shimmer(3.3, 40, seed=31), 0.9)
    # reverb on everything musical, a little on the sfx
    mus = mus + 0.55 * reverb(mus, 3.0)
    sfx = sfx + 0.22 * reverb(sfx, 1.6, damp=6000, seed=4)
    return mus, sfx


def voice_track():
    cues = json.loads((HERE / "out" / "vo.json").read_text())["cues"]
    v = np.zeros(N)
    shift = {9: 0.25}
    for c in cues:
        sr, x = wavfile.read(HERE / c["wav"])
        x = x.astype(np.float64) / (32768.0 if x.dtype == np.int16 else 1.0)
        if x.ndim == 2: x = x.mean(1)
        if sr != SR: x = resample_poly(x, SR // math.gcd(SR, sr), sr // math.gcd(SR, sr))
        s0 = int(round((c["t0"] + shift.get(c["i"], 0)) * SR)); v[s0:s0 + len(x)] += x[: N - s0]
    return v


def duck(voice, bed):
    """chrono-conference theme/film/mix.py keynote_duck: bed ~12 dB under speech, pre-duck and release"""
    hop = SR // 100
    edges = np.arange(0, len(voice), hop); sizes = np.diff(np.append(edges, len(voice)))
    power = np.add.reduceat(voice ** 2, edges) / sizes
    active = power > power.max() * 0.001
    idx = np.arange(len(edges))
    prev = np.maximum.accumulate(np.where(active, idx, -100))
    foll = np.minimum.accumulate(np.where(active, idx, len(edges) + 100)[::-1])[::-1]
    depth = np.maximum(1 - (idx - prev - 1) / 40, 1 - (foll - idx) / 25).clip(0, 1)
    bed_power = np.add.reduceat(np.mean(bed ** 2, axis=1), edges) / sizes
    ratio = math.sqrt(power[active].mean() / max(1e-12, bed_power[active].mean()))
    gain = ratio * 10 ** ((-12 + 7) / 20)
    ramp = np.interp(np.arange(len(bed)), edges, depth)
    return bed * (gain * 10 ** (-7 * ramp / 20))[:, None], gain, math.sqrt(power[active].mean())


def master(x, out):
    """measure integrated loudness (EBU R128), apply one linear gain to -14 LUFS, limit peaks at -1.5 dBFS.
    (loudnorm's own linear mode falls back to dynamic compression when the film's loudness range is wide,
    which lifts the quiet opening; a single gain keeps the dynamics as mixed.)"""
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "pre.wav"; wavfile.write(src, SR, x.astype(np.float32))
        ff = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(src)]
        scan = subprocess.run([*ff, "-af", "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                              capture_output=True, text=True, check=True)
        st = json.loads(scan.stderr[scan.stderr.rindex("{"):scan.stderr.rindex("}") + 1])
        g = -14.0 - float(st["input_i"])
        f = f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample={SR}"
        subprocess.run([*ff, "-loglevel", "error", "-y", "-af", f, "-c:a", "pcm_s24le", str(out)], check=True)
        print(f"master: input {st['input_i']} LUFS, LRA {st['input_lra']}, gain {g:+.2f} dB")


def main():
    mus, sfx = build()
    v = voice_track()
    mus_d, gain, v_rms = duck(v, mus)
    sfx_gain = 0.22   # fixed effects-bus level (set when act 1 typing measured ~10 dB under the narration peak)
    out = mus_d + sfx * sfx_gain
    out[:, 0] += v; out[:, 1] += v
    # end: let the final chord ring, then a clean fade over the last 0.5 s of picture
    tt = np.arange(N) / SR
    out *= np.clip((TL.T - tt) / 0.5, 0, 1)[:, None]
    out = out[: int(TL.T * SR)]
    o = HERE / "out"
    wavfile.write(o / "music.wav", SR, (mus_d / max(1e-9, np.abs(mus_d).max()) * 0.9).astype(np.float32))
    wavfile.write(o / "sfx.wav", SR, (sfx / max(1e-9, np.abs(sfx).max()) * 0.9).astype(np.float32))
    print(f"bed gain {gain:.3f}  sfx gain {sfx_gain:.3f}  speech rms {v_rms:.4f}  peak {np.abs(out).max():.3f}")
    master(out, o / "mix.wav")


if __name__ == "__main__":
    main()
