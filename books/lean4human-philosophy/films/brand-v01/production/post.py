"""Post for the Lean4Human brand film.

Grades the Blender frames (bloom, vignette, grain), adds the letterbox, the act transitions and the
2D layer (supers, subtitles, tags, readouts, the typed question, end-card text), then writes stills
or pipes the frames to ffmpeg.

  python post.py [--vert] stills OUTDIR 6.5,20.0,...              graded PNG stills for checks
  python post.py [--vert] video OUT.mp4 [--audio MIX.wav] [--from T0] [--to T1]

--vert builds the 9:16 cut from out/frames-v (rendered with blender/render.py --vert): no letterbox,
lines wrap to the narrow frame and the words sit inside phone-app safe areas.
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL
from timeline import ss, sss, lerp, clamp, win

VERT = "--vert" in sys.argv
W, H, FPS = (1080, 1920, TL.FPS) if VERT else (1920, 1080, TL.FPS)
U = min(W, H) / 100
FRAMES = HERE / "out" / ("frames-v" if VERT else "frames")
MAXW = W * 0.86                       # widest line before it wraps
INK, MUTED, GOLD, GOLD2, BG = (245, 242, 235), (172, 168, 158), (212, 162, 76), (231, 194, 120), (11, 12, 15)
FONT_FILES = {
    "disp": "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf",
    "disp-sb": "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf",
    "disp-l": "/usr/share/fonts/opentype/inter/InterDisplay-Light.otf",
    "ui": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "ui-m": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "mono": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
    "mono-m": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf",
}
_fonts = {}


def font(k, size):
    key = (k, int(round(size)))
    if key not in _fonts: _fonts[key] = ImageFont.truetype(FONT_FILES[k], key[1])
    return _fonts[key]


# ---------------------------------------------------------------- the words on screen
VO = json.loads((HERE / "out" / "vo.json").read_text())["cues"]
VO_SHIFT = {9: 0.25}                 # "So we're opening it up." waits for the line before it
NO_SUB = {8, 9, 12}                  # these lines are on screen as supers or the end card
BAR_FULL = (H - W / 2.35) / 2        # 2.35:1 letterbox, retracts as the gate opens


def bar_h(t): return 0.0 if VERT else BAR_FULL * (1 - sss(t, 51.4, 52.6))


def typed(s, a, b, t): return s[:int(round(len(s) * clamp((t - a) / (b - a))))]


def bloom_amount(t):
    if t < 9: return 0.14
    if t < 24.4: return 0.5
    if t < 29.6: return 0.05
    if t < 36.2: return 0.4
    if t < 39: return 0.22
    if t < 53: return 0.55
    if t < 63: return 0.14
    if t < 68: return 0.3
    return 0.45


# ---------------------------------------------------------------- grade
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / math.sqrt(2)
VIGNETTE = (1 - 0.42 * np.clip(_r, 0, 1) ** 2.3).astype(np.float32)[..., None]
del xx, yy, _r


def load(frame):
    p = FRAMES / f"{frame:05d}.png"
    if not p.exists():
        print(f"post: missing frame {p.name}", file=sys.stderr)
        return np.zeros((H, W, 3), np.float32)
    im = Image.open(p).convert("RGB")
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def grade(a, t, frame):
    k = bloom_amount(t)
    if k > 0:
        small = np.asarray(Image.fromarray(a.astype(np.uint8)).resize((W // 4, H // 4), Image.BOX), np.float32) / 255
        lum = small.max(axis=2)
        bright = small * np.clip((lum - 0.55) / 0.45, 0, 1)[..., None]
        b = 0.55 * gaussian_filter(bright, (2.5, 2.5, 0)) + 0.45 * gaussian_filter(bright, (11, 11, 0))
        b8 = Image.fromarray(np.clip(b * 255 * 1.6, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        a = a + k * np.asarray(b8, np.float32)
    a = a * VIGNETTE
    return a


def grain(a, frame):
    rng = np.random.default_rng(1000 + frame)
    n = rng.normal(0, 3.2, (H // 2, W // 2)).astype(np.float32)
    n = np.repeat(np.repeat(n, 2, 0), 2, 1)
    return a + n[..., None]


# ---------------------------------------------------------------- 2D layer
class Layer:
    def __init__(self, arr):
        self.arr = arr                                    # float frame, for darkening bands
        self.bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # boxes
        self.fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # text
        self.dbg = ImageDraw.Draw(self.bg); self.dfg = ImageDraw.Draw(self.fg)

    def band(self, y, half, a, strength=0.58):
        """darken a soft horizontal band behind a super"""
        if a <= 0: return
        rows = np.arange(H, dtype=np.float32)
        d = np.abs(rows - y)
        prof = np.clip(1 - (d - half) / (half * 0.9), 0, 1) ** 1.6
        m = (strength * a * prof)[:, None, None]
        self.arr *= (1 - m); self.arr += m * np.array(BG, np.float32) * 0.6

    def text(self, s, x, y, size, fk, color, a=1.0, anchor="mm", spacing=0.0):
        if a <= 0.003 or not s: return 0
        f = font(fk, size)
        col = tuple(color) + (int(255 * clamp(a)),)
        if spacing:
            # letter-spaced caps: place glyph by glyph
            widths = [f.getlength(c) for c in s]
            total = sum(widths) + spacing * size * (len(s) - 1)
            x0 = x - total / 2 if anchor[0] == "m" else (x - total if anchor[0] == "r" else x)
            for c, w_ in zip(s, widths):
                self.dfg.text((x0, y), c, font=f, fill=col, anchor="l" + anchor[1]); x0 += w_ + spacing * size
            return total
        self.dfg.text((x, y), s, font=f, fill=col, anchor=anchor)
        return f.getlength(s)

    def box(self, x0, y0, x1, y1, a, r=10, color=(0, 0, 0)):
        if a <= 0: return
        self.dbg.rounded_rectangle((x0, y0, x1, y1), r, fill=tuple(color) + (int(255 * clamp(a)),))

    def caret(self, x, y, h, a):
        if a <= 0: return
        self.dfg.rectangle((x, y - h / 2, x + h * 0.42, y + h / 2), fill=GOLD2 + (int(255 * a),))

    def composite(self):
        out = Image.fromarray(np.clip(self.arr, 0, 255).astype(np.uint8)).convert("RGBA")
        out = Image.alpha_composite(out, self.bg); out = Image.alpha_composite(out, self.fg)
        return np.asarray(out.convert("RGB"), np.float32)


def wrap(s, fk, size, maxw=MAXW):
    """one line if it fits, else the two-line split with the narrowest longer line, else greedy"""
    f = font(fk, size)
    if f.getlength(s) <= maxw: return [s]
    w = s.split(" ")
    best = min(([" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))), key=lambda ab: max(map(f.getlength, ab)))
    if max(map(f.getlength, best)) <= maxw: return best
    out, cur = [], ""
    for x in w:
        if cur and f.getlength(cur + " " + x) > maxw: out.append(cur); cur = x
        else: cur = (cur + " " + x).strip()
    return out + [cur]


def sup(L, s, a, y=H / 2, size=6.2 * U, fk="disp", color=INK, band=True):
    if a <= 0: return
    ls = wrap(s, fk, size); lh = size * 1.16; n = len(ls)
    if band: L.band(y, size * 0.95 + (n - 1) * lh / 2, a)
    for i, x in enumerate(ls): L.text(x, W / 2, y + (i - (n - 1) / 2) * lh, size, fk, color, a)


def tag(L, s, a, y=None, x=None, color=MUTED, size=None, plate=False):
    """small mono source / honesty tag. Landscape: in the top letterbox bar while there is one, else where
    asked. Vertical: top left, wrapped, clear of the app chrome; plate=True puts it on a dark plate so
    on-screen text scrolling past underneath never runs through it."""
    if a <= 0: return
    if VERT:
        size = size or 2.7 * U; ls = wrap(s, "mono", size, W * 0.84); ls = [x.strip(" ·") for x in ls]
        x0, y0, lh = W * 0.08, H * 0.115, size * 1.45
        if plate:
            w_ = max(map(font("mono", size).getlength, ls))
            L.box(x0 - 1.4 * U, y0 - size * 0.95, x0 + w_ + 1.4 * U, y0 + (len(ls) - 1) * lh + size * 0.95, 0.86 * a,
                  r=0.8 * U, color=(8, 9, 12))
        for i, x_ in enumerate(ls): L.text(x_, x0, y0 + i * lh, size, "mono", color, a, anchor="lm")
        return
    size = size or 1.95 * U; x = W * 0.055 if x is None else x
    L.text(s, x, y if y is not None else bar_h(0) / 2, size, "mono", color, a, anchor="lm")


def subtitles(L, t):
    bar = bar_h(t)
    for c in VO:
        i = c["i"]
        if i in NO_SUB: continue
        t0 = c["t0"] + VO_SHIFT.get(i, 0); t1 = t0 + max(1.3, c["dur"] + 0.35)
        a = win(t, t0 - 0.05, t1, 0.16)
        if a <= 0: continue
        size = (4.1 if VERT else 3.15) * U
        ls = wrap(c["text"], "ui-m", size, W * 0.82) if VERT else [c["text"]]
        lh = size * 1.3; n = len(ls)
        y = H * 0.745 if VERT else (H - bar / 2 if bar > size * 2.2 else H - 6.2 * U)
        f = font("ui-m", size); w_ = max(map(f.getlength, ls))
        if VERT or bar <= size * 2.2:
            L.box(W / 2 - w_ / 2 - size * 0.5, y - (n - 1) * lh / 2 - size * 0.82, W / 2 + w_ / 2 + size * 0.5,
                  y + (n - 1) * lh / 2 + size * 0.82, 0.5 * a, r=8)
        for j, x_ in enumerate(ls): L.text(x_, W / 2, y + (j - (n - 1) / 2) * lh, size, "ui-m", INK, a * 0.94)


# where the words go: landscape value, vertical value (fractions of H unless noted)
def P(land, vert): return vert if VERT else land


def overlay(L, t):
    # ---- act 1: the typewriter
    sup(L, "Still using AI as a typewriter?", win(t, 6.3, 8.85, 0.35), y=H * P(0.5, 0.25), size=P(6.0, 7.6) * U)
    # ---- act 2: the year at the growth front, then the frontier
    ya = ss(t, 9.2, 9.9) * (1 - ss(t, 18.6, 19.4))
    if ya > 0:
        yr = TL.front_year(t)
        label = "now" if t >= 15.4 else str(int(round(yr)))
        L.text(label, W * P(0.055, 0.08), P(bar_h(t) + 7.2 * U, H * 0.16), P(5.6, 8.0) * U, "disp-l", GOLD2, ya, anchor="lm")
    sup(L, "The frontier is open.", win(t, 19.4, 22.55, 0.4), y=H * P(0.5, 0.25), size=P(6.4, 7.6) * U)
    qa = win(t, 22.7, 24.3, 0.3)
    if qa > 0:
        L.band(H / 2, P(6.5, 9.0) * U, qa, 0.5)
        L.text("QUANTUM PHYSICS", W / 2, H / 2 - P(2.4, 3.0) * U, P(4.4, 5.6) * U, "disp-sb", GOLD2, qa, spacing=0.16)
        sub = "Entangling power · four-qubit Fredkin gate"
        for j, x_ in enumerate(wrap(sub, "ui", P(2.5, 3.4) * U, W * 0.8) if VERT else [sub]):
            L.text(x_, W / 2, H / 2 + P(3.4, 4.6) * U + j * 4.6 * U, P(2.5, 3.4) * U, "ui", INK, win(t, 22.95, 24.3, 0.3))
    # ---- act 3: the paper, the line, the proof
    tag(L, "Source · arXiv:2410.15253 · Phys. Rev. A 111, 022407 (2025)", win(t, 24.9, 29.5, 0.3), color=INK)
    sup(L, "Is 2 really the limit?", win(t, 27.95, 29.55, 0.3), size=P(7.2, 8.6) * U)
    ra = win(t, 29.9, 36.15, 0.3)
    if ra > 0:
        # landscape: below the "proven ceiling" label, on a dark plate so gridlines never cross the digits
        x = P(W * 0.93, W / 2); anc = P("rm", "mm"); y0 = P(H * 0.285, H * 0.165)
        if t < 33.35:
            best = lerp(1.80, 1.97092, ss(t, 29.9, 32.7))
            rows = [("best so far · numerical", 0, P(1.95, 2.5), "mono", MUTED),
                    (f"{best:.4f}…", P(4.6, 6.4), P(4.2, 6.4), "disp", INK)]
        else:
            hv = TL.hero_value(t); lock = t >= 34.3
            rows = [("exact arithmetic", 0, P(1.95, 2.5), "mono", GOLD2 if lock else MUTED),
                    (f"{hv:.5f}…", P(5.4, 7.4), P(6.4, 8.8) if lock else P(5.0, 6.8), "disp-sb" if lock else "disp",
                     GOLD2 if lock else INK)]
        if not VERT:
            wmax = max(font(fk, sz * U).getlength(s_) for s_, _, sz, fk, _ in rows)
            _, dy, sz, _, _ = rows[-1]
            L.box(x - wmax - 1.6 * U, y0 - 1.9 * U, x + 1.6 * U, y0 + dy * U + sz * U * 0.55 + 1.0 * U, 0.82 * ra,
                  r=0.8 * U, color=(8, 9, 12))
        for s_, dy, sz, fk, col in rows:
            L.text(s_, x, y0 + dy * U, sz * U, fk, col, ra, anchor=anc)
    sup(L, "One counterexample was enough.", win(t, 34.6, 36.15, 0.3), y=H * P(0.5, 0.655), size=P(6.2, 6.6) * U)
    ea = win(t, 37.15, 38.9, 0.3)
    if ea > 0:
        s1, s2 = "Exact maximum: still unknown — ", "between 2.00034… and log₂5 ≈ 2.32"
        if VERT:
            y = H * 0.2; size = 3.5 * U
            L.band(y, 5.4 * U, ea, 0.62)
            L.text(s1.rstrip(" —"), W / 2, y - 2.3 * U, size, "ui", INK, ea); L.text(s2, W / 2, y + 2.6 * U, size, "ui", GOLD2, ea)
        else:
            # top right of the Lean card, clear of the code and the "LEAN kernel-checked" pill
            x, y, size = W * 0.93, H * 0.33, 2.8 * U
            L.text(s1.rstrip(" —"), x, y, size, "ui", INK, ea, anchor="rm")
            L.text(s2, x, y + 4.0 * U, size, "ui", GOLD2, ea, anchor="rm")
    # ---- act 4: the gate
    sup(L, "Science shouldn't have an entrance exam.", win(t, 49.3, 51.3, 0.3), y=H * P(0.76, 0.66), size=P(4.8, 6.6) * U)
    sup(L, "So we're opening it up.", win(t, 51.5, 53.0, 0.3), y=H * P(0.76, 0.66), size=P(5.6, 7.2) * U)
    # ---- act 5: same desk, a different question
    tag(L, "Re-enactment · terminal output and name are illustrative", win(t, 58.75, 63.05, 0.3), y=H - 4.2 * U,
        plate=True)
    # vertical: in the dark gap between the tag and the plaque card, not on the card's small print
    sup(L, "Anyone can try. Only proofs get in.", win(t, 61.8, 63.3, 0.3), y=H * P(0.8, 0.235), size=P(5.0, 6.6) * U)
    # ---- act 6: the question, the seal, the name
    q = "What is your AI doing tonight?"
    qa = 1 - ss(t, 72.12, 72.3)
    if 70.0 <= t < 72.3:
        n = len(typed(q, 70.1, 72.0, t)); size = P(6.0, 8.2) * U
        f = font("disp", size); ls = wrap(q, "disp", size) if VERT else [q]
        lh = size * 1.16; yc = H * P(0.5, 0.56); cx_, cy_ = None, None; used = 0
        for j, ln in enumerate(ls):
            y = yc + (j - (len(ls) - 1) / 2) * lh; x0 = W / 2 - f.getlength(ln) / 2
            k = max(0, min(len(ln), n - used)); used += len(ln) + 1
            if k > 0 or j == 0:
                L.text(ln[:k], x0, y, size, "disp", INK, qa, anchor="lm"); cx_, cy_ = x0 + f.getlength(ln[:k]), y
        blink = 1 if (t < 72.0 or int(t * 2.2) % 2 == 0) else 0
        L.caret(cx_ + 0.5 * U, cy_, size * 0.95, qa * blink)
    if t >= 72.2:
        L.text("Lean4Human", W / 2, H * P(0.497, 0.488), P(7.2, 10.4) * U, "disp-sb", INK, ss(t, 72.25, 72.85))
        L.text("Bring your AI. Bring your why.", W / 2, H * P(0.572, 0.551), P(3.5, 5.0) * U, "disp", GOLD2, ss(t, 72.6, 73.15))
        L.text("lean4human.org", W / 2, H * P(0.633, 0.597), P(2.5, 3.6) * U, "mono", INK, ss(t, 72.95, 73.45))
        L.text("THE OMEGA INSTITUTE", W / 2, H * P(0.885, 0.80), P(1.65, 2.3) * U, "ui-m", MUTED, ss(t, 73.15, 73.7), spacing=0.22)
    subtitles(L, t)


def transitions(a, t):
    for b in (9.0, 39.0, 53.0, 68.0):
        d = 1 - clamp(abs(t - b) / 0.2)
        if d > 0: a = a * (1 - 0.92 * d)
    fl = 1 - clamp(abs(t - 24.4) / 0.22)
    if fl > 0: a = a * (1 - 0.85 * fl) + 0.85 * fl * np.array((255, 243, 220), np.float32)
    a = a * ss(t, 0.0, 0.5) * (1 - ss(t, 74.45, 75.0))
    return a


def render(frame):
    t = frame / FPS
    a = grade(load(frame), t, frame)
    bar = int(round(bar_h(t)))
    if bar > 0: a[:bar] = 0; a[H - bar:] = 0
    L = Layer(a); overlay(L, t); a = L.composite()
    a = grain(a, frame)
    a = transitions(a, t)
    return np.clip(a, 0, 255).astype(np.uint8)


def main(argv):
    argv = [a for a in argv if a != "--vert"]
    if argv[0] == "stills":
        out = Path(argv[1]); out.mkdir(parents=True, exist_ok=True)
        for s in argv[2].split(","):
            fr = int(round(float(s) * FPS))
            Image.fromarray(render(fr)).save(out / f"{fr:05d}.png")
            print("still", fr, s)
        return 0
    if argv[0] == "video":
        outp = argv[1]; audio = None; t0, t1 = 0.0, TL.T
        i = 2
        while i < len(argv):
            if argv[i] == "--audio": audio = argv[i + 1]; i += 2
            elif argv[i] == "--from": t0 = float(argv[i + 1]); i += 2
            elif argv[i] == "--to": t1 = float(argv[i + 1]); i += 2
            else: raise SystemExit(f"unknown arg {argv[i]}")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if audio: cmd += ["-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", audio]
        cmd += ["-map", "0:v"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"] if audio else [])
        cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-tune", "film", "-pix_fmt", "yuv420p",
                "-profile:v", "high", "-movflags", "+faststart", "-shortest", outp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fr in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            p.stdin.write(render(fr).tobytes())
            if fr % 120 == 0: print("post frame", fr, flush=True)
        p.stdin.close(); rc = p.wait()
        print("ffmpeg exit", rc); return rc
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
