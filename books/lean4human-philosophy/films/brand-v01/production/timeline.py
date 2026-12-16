"""Shared clock for the Lean4Human brand film: Blender scenes and the 2D overlay both read this file."""
import math
FPS = 24
T = 75.0
# render segments: (act, t0, t1) — each segment is one Blender scene
SEGMENTS = [(1, 0.0, 9.0), (2, 9.0, 24.4), (3, 24.4, 39.0), (4, 39.0, 53.0), (5, 53.0, 68.0), (6, 68.0, 75.0)]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ss(t, a, b):
    if b == a: return 1.0 if t >= b else 0.0
    x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x)
def sss(t, a, b):  # smootherstep
    x = clamp((t - a) / (b - a)) if b != a else (1.0 if t >= b else 0.0); return x * x * x * (x * (x * 6 - 15) + 10)
def lerp(a, b, x): return a + (b - a) * x
def win(t, a, b, f=0.3): return ss(t, a, a + f) * (1 - ss(t, b - f, b))
def frames(t0, t1): return range(int(round(t0 * FPS)), int(round(t1 * FPS)))

# Act 1 / Act 5: the chat on the laptop. (prompt, type start, type end, send, reply)
P1 = [("Rewrite this email.", .25, 1.05, 1.2, "Sure! Here's a more polished version of your email…"),
      ("Summarize this meeting.", 1.35, 2.05, 2.2, "Key points: 1) Timeline 2) Owners 3) Next steps"),
      ("Make this sound more professional.", 2.35, 3.0, 3.12, "Certainly. Here is a refined, professional version…"),
      ("Make it shorter.", 3.25, 3.62, 3.74, "Here's a shorter version."),
      ("Shorter.", 3.86, 4.1, 4.22, "Ok.")]
D1 = ("Summarize this paper.", 4.7, 5.7)            # typed, never sent
A5_DEL = (53.6, 54.5)                                # backspace the draft
A5_TYPE = ("Can we find a counterexample?", 54.75, 56.3)
A5_SEND = 56.5
A5_BROWSER, A5_CLICK, A5_TERM, A5_PLAQUE, A5_PULL = 56.7, 58.2, 58.7, 61.3, 63.0

# Act 2: the tech tree. Years map to x; the growth front's year at time t.
def year_x(y): return (y - 1400) / 100.0
MILESTONES = [(1440, "Printing press", "c. 1440"), (1712, "Steam engine", "1712"), (1882, "Electric power grid", "1882"),
              (1945, "Electronic computer", "1945"), (1983, "Internet", "1983"), (2017, "AI", "2010s")]
def front_year(t):
    # 9.0 → 1400, 14.9 → 2017 (AI node), then the AI burst runs ahead to the frontier
    if t < 9.0: return 1400.0
    if t < 14.9:
        x = (t - 9.0) / 5.9
        return 1400 + 617 * (x ** 0.75 * 0.55 + x ** 2.2 * 0.45)
    return 2017 + 9 * ss(t, 14.9, 16.2)
def burst(t): return sss(t, 15.0, 18.6)   # 0..1 growth of the post-AI branches

# Act 3: the line
PAPER = (24.4, 29.6)
CHART = (29.6, 36.2)
LEAN = (36.2, 39.0)
HERO_V = 2.00034
def chart_scale(t):
    """world units per unit of the quantity (ebits) on the y axis"""
    return 2.2 * math.exp(math.log(1500 / 2.2) * sss(t, 33.1, 34.6))
def hero_value(t):
    return lerp(1.9995, HERO_V, sss(t, 33.4, 34.3))

# Act 4
GATE_OPEN = (49.3, 51.0)
MESH_GROW = (51.2, 53.0)
