"""Shared clock for the Lean4Human brand film (v2): Blender scenes, score and the 2D overlay all read this file.

The words, the narration and their times come from ../script.json (the bilingual script, the single source of
what is said and shown); this file adds the animation beats that carry no words.

v2 drops v1's act 3 (the worked example). v1's acts 4-6 run SHIFT seconds earlier; v1's act 4 (the minds and
the gate) now continues the technology tree inside one 3D scene (act 2), so 9.0-35.75 s is one continuous shot."""
import json, math, os
SCRIPT = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "script.json"),
                        encoding="utf-8"))
WORDS = {w["id"]: w for w in SCRIPT["words"]}
FPS = SCRIPT["fps"]
SHIFT = 17.25                    # v1 time - v2 time for the desk and end-card acts (a whole number of frames)
# render segments: (act, t0, t1) — each segment is one Blender scene
SEGMENTS = [(a["act"], a["t0"], a["t1"]) for a in SCRIPT["acts"]]
T = SEGMENTS[-1][2]
A5, A6 = [a[1] for a in SEGMENTS if a[0] == 5][0], [a[1] for a in SEGMENTS if a[0] == 6][0]   # act 5 (the same desk) and act 6 (the logo) start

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
_C = SCRIPT["chat"]
P1 = [(c["en"], c["type"][0], c["type"][1], c["send"], c["reply"]) for c in _C["act1"]]
D1 = (_C["draft"]["en"], *_C["draft"]["type"])          # typed, never sent
A5_DEL = tuple(_C["draft"]["erase"])                    # backspace the draft
A5_TYPE = (_C["ask"]["en"], *_C["ask"]["type"])
A5_SEND = _C["ask"]["send"]
A5_BROWSER, A5_CLICK, A5_TERM, A5_PLAQUE, A5_PULL = A5 + 3.7, A5 + 5.2, A5 + 5.7, A5 + 8.3, A5 + 10.0
TERMINAL = SCRIPT["terminal"]                  # the agent's terminal lines: dt after A5_TERM, tone, text

# Act 2, part one: the technology tree grows upward; the growth front's year at time t.
MILESTONES = [(m["year"], m["en"], m["label"]) for m in SCRIPT["milestones"]]
def front_year(t):
    # 9.0 → 1400, 14.9 → 2017 (AI node), then the AI burst runs ahead to the frontier
    if t < 9.0: return 1400.0
    if t < 14.9:
        x = (t - 9.0) / 5.9
        return 1400 + 617 * (x ** 0.75 * 0.55 + x ** 2.2 * 0.45)
    return 2017 + 9 * ss(t, 14.9, 16.2)
def burst(t): return sss(t, 15.0, 18.6)   # 0..1 growth of the post-AI branches
FRONTIER = (17.4, 19.4)                   # the hollow frontier nodes appear

# Act 2, part two: a million minds in the same space (v1 act 4, SHIFT earlier)
MINDS = 21.75                             # the minds start to appear
WIRES = (25.75, 27.95)                    # every mind wired through one gate to a handful of questions
MISSED = (29.65, 31.85)                   # the questions nobody chose flicker and go dark
GATE_OPEN = (32.05, 33.75)
MESH_GROW = (33.95, A5)
