"""Post for the Lean4Human brand film.

Grades the Blender frames (bloom, vignette, grain), adds the letterbox, the act transitions and the
2D layer (supers, subtitles, tags, readouts, the typed question, end-card text), then writes stills
or pipes the frames to ffmpeg.

  python post.py [--vert] stills OUTDIR 6.5,20.0,...              graded PNG stills for checks
  python post.py [--vert] video OUT.mp4 [--audio MIX.wav] [--from T0] [--to T1]
  python post.py timing ../timing.tsv                                  the cue sheet of script.json

--vert builds the 9:16 cut from out/frames-v2 (rendered with blender/render.py --vert): no letterbox,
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
FRAMES = HERE / "out" / ("frames-v2" if VERT else "frames2")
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
A5, A6 = TL.A5, TL.A6
BAR_FULL = (H - W / 2.35) / 2        # 2.35:1 letterbox, retracts as the gate opens


def bar_h(t): return 0.0 if VERT else BAR_FULL * (1 - sss(t, 34.15, 35.35))


def typed(s, a, b, t): return s[:int(round(len(s) * clamp((t - a) / (b - a))))]


def bloom_amount(t):
    if t < 9: return 0.14
    if t < A5: return 0.5
    if t < A5 + 10: return 0.14
    if t < A6: return 0.3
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
    size = size or 1.95 * U; x = W * 0.055 if x is None else x; y = y if y is not None else bar_h(0) / 2
    if plate:
        L.box(x - 1.2 * U, y - size * 0.95, x + font("mono", size).getlength(s) + 1.2 * U, y + size * 0.95, 0.86 * a,
              r=0.8 * U, color=(8, 9, 12))
    L.text(s, x, y, size, "mono", color, a, anchor="lm")


def subtitles(L, t):
    bar = bar_h(t)
    for c in VO:
        i = c["i"]
        if not c["sub"]: continue
        t0 = c["t0"] + c["shift"]; t1 = t0 + max(1.3, c["dur"] + 0.35)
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


WD = TL.WORDS                          # the words of ../script.json, by id


def wa(t, k):
    """alpha of a super or tag: fades in at its "at", out by its "until" (script.json)"""
    w = WD[k]; return win(t, w["at"], w["until"], w["fade"])


def ca(t, k):
    """alpha of an end-card line: fades in over its "in" window and stays (script.json)"""
    return ss(t, *WD[k]["in"])


def overlay(L, t):
    # ---- act 1: the typewriter
    sup(L, WD["typewriter"]["en"], wa(t, "typewriter"), y=H * P(0.5, 0.25), size=P(6.0, 7.6) * U)
    # ---- act 2: the year at the growth front and the milestone it has passed, then the frontier
    ya = ss(t, 9.2, 9.9) * (1 - ss(t, 18.6, 19.4))
    if ya > 0:
        yr = TL.front_year(t)
        label = WD["now"]["en"] if t >= 15.4 else str(int(round(yr)))
        x0, y0 = W * P(0.055, 0.08), P(bar_h(t) + 7.2 * U, H * 0.16)
        L.text(label, x0, y0, P(5.6, 8.0) * U, "disp-l", GOLD2, ya, anchor="lm")
        past = [m for m in TL.MILESTONES if m[0] <= yr]
        if past:
            y_, name, lab = past[-1]
            # each name holds until the next milestone, fading in as the front passes it
            t_cross = next((tt / 100 for tt in range(900, 1600) if TL.front_year(tt / 100) >= y_), 9.0)
            na = ya * ss(t, t_cross, t_cross + 0.35)
            L.text(name, x0, y0 + P(5.4, 7.4) * U, P(2.5, 3.4) * U, "ui-m", INK, na, anchor="lm")
    sup(L, WD["frontier"]["en"], wa(t, "frontier"), y=H * P(0.5, 0.25), size=P(6.4, 7.6) * U)
    # ---- act 2, part two: the minds and the gate
    sup(L, WD["exam"]["en"], wa(t, "exam"), y=H * P(0.76, 0.66), size=P(4.8, 6.6) * U)
    sup(L, WD["opening"]["en"], wa(t, "opening"), y=H * P(0.76, 0.66), size=P(5.6, 7.2) * U)
    # ---- act 5: same desk, a different question
    tag(L, WD["reenactment"]["en"], wa(t, "reenactment"), y=H - 4.2 * U,
        plate=True)
    # vertical: in the dark gap between the tag and the plaque card, not on the card's small print
    sup(L, WD["proofs"]["en"], wa(t, "proofs"), y=H * P(0.8, 0.235), size=P(5.0, 6.6) * U)
    # ---- act 6: the logo, the question, the name
    Q = WD["question"]; q = Q["en"]
    qa = 1 - ss(t, *Q["out"])
    if Q["at"] <= t < Q["out"][1]:
        n = len(typed(q, *Q["type"], t)); size = P(6.0, 8.2) * U
        f = font("disp", size); ls = wrap(q, "disp", size) if VERT else [q]
        lh = size * 1.16; yc = H * P(0.5, 0.56); cx_, cy_ = None, None; used = 0
        for j, ln in enumerate(ls):
            y = yc + (j - (len(ls) - 1) / 2) * lh; x0 = W / 2 - f.getlength(ln) / 2
            k = max(0, min(len(ln), n - used)); used += len(ln) + 1
            if k > 0 or j == 0:
                L.text(ln[:k], x0, y, size, "disp", INK, qa, anchor="lm"); cx_, cy_ = x0 + f.getlength(ln[:k]), y
        blink = 1 if (t < Q["type"][1] or int(t * 2.2) % 2 == 0) else 0
        L.caret(cx_ + 0.5 * U, cy_, size * 0.95, qa * blink)
    if t >= A6 + 4.2:
        # under the turning logo (centred 0.27 H from the top, ~0.43 H tall)
        L.text(WD["name"]["en"], W / 2, H * P(0.575, 0.488), P(7.2, 10.4) * U, "disp-sb", INK, ca(t, "name"))
        L.text(WD["tagline"]["en"], W / 2, H * P(0.65, 0.551), P(3.5, 5.0) * U, "disp", GOLD2, ca(t, "tagline"))
        L.text(WD["site"]["en"], W / 2, H * P(0.711, 0.597), P(2.5, 3.6) * U, "mono", INK, ca(t, "site"))
        L.text(WD["institute"]["en"], W / 2, H * P(0.9, 0.80), P(1.65, 2.3) * U, "ui-m", MUTED, ca(t, "institute"), spacing=0.22)
    subtitles(L, t)


def transitions(a, t):
    for b in (9.0, A5, A6):
        d = 1 - clamp(abs(t - b) / 0.2)
        if d > 0: a = a * (1 - 0.92 * d)
    a = a * ss(t, 0.0, 0.5) * (1 - ss(t, TL.T - 0.55, TL.T))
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


def timing_rows():
    """the cue sheet: every act, line, word and screen text of script.json with its start and end (s). Voice
    lines end where their measured audio ends (out/vo.json); text that stays up ends with its act."""
    S = TL.SCRIPT; act_end = {a["act"]: a["t1"] for a in S["acts"]}; rows = []
    def row(t0, t1, act, kind, key, en, zh): rows.append((t0, t1, act, kind, key, en, zh))
    def act_of(t): return [a["act"] for a in S["acts"] if a["t0"] <= t < a["t1"]][0]
    for a in S["acts"]: row(a["t0"], a["t1"], a["act"], "act", a["scene"], a["en"], a["zh"])
    for c in VO:
        x = S["lines"][c["i"]]; t0 = c["t0"] + c["shift"]
        row(t0, t0 + c["dur"], act_of(t0), "voice" + ("+subtitle" if c["sub"] else ""), f"line{c['i']}", x["en"], x["zh"])
    for k, w in enumerate(S["words"]):
        if w["kind"] in ("super", "tag"): t0, t1 = w["at"], w["until"]
        elif w["kind"] == "typed": t0, t1 = w["at"], w["out"][1]
        elif w["kind"] == "card": t0, t1 = w["in"][0], TL.T
        else: continue
        row(t0, t1, act_of(t0), w["kind"], w["id"], w["en"], w["zh"])
    C = S["chat"]
    for k, c in enumerate(C["act1"]):
        row(c["type"][0], c["send"], 1, "chat.typed", f"prompt{k}", c["en"], c["zh"])
        row(c["send"], act_end[1], 1, "chat.reply", f"reply{k}", c["reply"], c["reply_zh"])
    row(C["draft"]["type"][0], act_end[1], 1, "chat.typed", "draft", C["draft"]["en"], C["draft"]["zh"])
    row(TL.A5, C["draft"]["erase"][1], 5, "chat.erased", "draft", C["draft"]["en"], C["draft"]["zh"])
    row(C["ask"]["type"][0], C["ask"]["send"], 5, "chat.typed", "ask", C["ask"]["en"], C["ask"]["zh"])
    for k, x in enumerate(S["terminal"]):
        row(TL.A5_TERM + 0.1 + x["dt"], TL.A5_PLAQUE, 5, "terminal", f"term{k}", x["en"], x["zh"])
    cross = [next((tt / 100 for tt in range(900, 1600) if TL.front_year(tt / 100) >= m["year"]), 9.0)
             for m in S["milestones"]]
    for k, m in enumerate(S["milestones"]):
        row(cross[k], cross[k + 1] if k + 1 < len(cross) else 19.4, 2, "milestone", m["label"], m["en"], m["zh"])
    return sorted(rows, key=lambda r: (r[0], r[2], r[3] != "act"))


def main(argv):
    argv = [a for a in argv if a != "--vert"]
    if argv[0] == "timing":
        with open(argv[1], "w", encoding="utf-8") as f:
            f.write("start\tend\tact\tkind\tid\ten\tzh\n")
            for t0, t1, act, kind, key, en, zh in timing_rows():
                f.write(f"{t0:.2f}\t{t1:.2f}\t{act}\t{kind}\t{key}\t{en}\t{zh}\n")
        return 0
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
