"""Narration for the Lean4Human brand film: one voice line per VO cue -> out/tts/*.wav + out/vo.json."""
import json, os, sys, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
# the voice model theme/film/setup.sh installs: $KOKORO_MODEL_DIR, else $FILM_CACHE/models, else <repository>/.cache/film/models
M = pathlib.Path(os.environ.get("KOKORO_MODEL_DIR") or pathlib.Path(os.environ.get("FILM_CACHE") or ROOT / ".cache/film") / "models")
VOICE, SPEED = sys.argv[1] if len(sys.argv) > 1 else "af_heart", float(sys.argv[2]) if len(sys.argv) > 2 else 0.94
# start (s), text; subtitles show the same text
LINES = [
    (9.6, "For thousands of years, we've been unlocking the technology tree."),
    (14.0, "Then we unlocked something that can help us unlock the rest."),
    (29.0, "The numbers said two."),
    (33.1, "Exact arithmetic said otherwise."),
    (36.4, "That was our AI."),
    (40.0, "Imagine a million AI scientists."),
    (43.0, "All working on questions chosen by a handful of people."),
    (46.8, "How many discoveries would we miss?"),
    (49.3, "Science shouldn't have an entrance exam."),
    (51.3, "So we're opening it up."),
    (63.4, "The next great question might never occur to us."),
    (66.6, "But it might occur to you."),
    (72.6, "Bring your AI. Bring your why."),
]
k = Kokoro(str(M / "kokoro-v1.0.onnx"), str(M / "voices-v1.0.bin"))
out = HERE / "out/tts"; out.mkdir(parents=True, exist_ok=True)
cues = []
for i, (t0, text) in enumerate(LINES):
    s, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
    s = np.asarray(s, dtype=np.float32)
    # trim leading/trailing near-silence so the cue time is the first audible syllable
    a = np.abs(s); thr = 0.01 * a.max(); nz = np.where(a > thr)[0]
    s = s[max(0, nz[0] - int(.02 * sr)): nz[-1] + int(.08 * sr)]
    f = out / f"vo{i:02d}.wav"; sf.write(f, s, sr)
    cues.append({"i": i, "t0": t0, "dur": round(len(s) / sr, 3), "text": text, "wav": str(f.relative_to(HERE)), "sr": sr})
    print(f"{i:02d} {t0:5.1f} +{len(s)/sr:4.2f}s  {text}")
json.dump({"voice": VOICE, "speed": SPEED, "cues": cues}, open(HERE / "out/vo.json", "w"), indent=1)
