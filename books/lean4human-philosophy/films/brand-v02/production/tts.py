"""Narration for the Lean4Human brand film: one line per VO cue of ../script.json -> out/tts/*.wav + out/vo.json.

  python tts.py [VOICE] [SPEED]        defaults: script.json narration.voice / narration.speed

The voice model is the one theme/film/setup.sh installs: $KOKORO_MODEL_DIR, else $FILM_CACHE/models, else
<repository>/.cache/film/models."""
import json, os, sys, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL
ROOT = HERE.parents[4]
M = pathlib.Path(os.environ.get("KOKORO_MODEL_DIR") or
                 pathlib.Path(os.environ.get("FILM_CACHE") or ROOT / ".cache/film") / "models")
NAR = TL.SCRIPT["narration"]
VOICE = sys.argv[1] if len(sys.argv) > 1 else NAR["voice"]
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else NAR["speed"]
# start (s), text, shift (s, added to the start in the mix and the subtitles), shown as a subtitle?
# (the lines that are on screen as supers or the end card have no subtitle)
LINES = [(x["t"], x["en"], x["shift"], x["subtitle"]) for x in TL.SCRIPT["lines"]]
k = Kokoro(str(M / "kokoro-v1.0.onnx"), str(M / "voices-v1.0.bin"))
out = HERE / "out/tts"; out.mkdir(parents=True, exist_ok=True)
cues = []
for i, (t0, text, shift, sub) in enumerate(LINES):
    s, sr = k.create(text, voice=VOICE, speed=SPEED, lang=NAR["language"])
    s = np.asarray(s, dtype=np.float32)
    # trim leading/trailing near-silence so the cue time is the first audible syllable
    a = np.abs(s); thr = 0.01 * a.max(); nz = np.where(a > thr)[0]
    s = s[max(0, nz[0] - int(.02 * sr)): nz[-1] + int(.08 * sr)]
    f = out / f"vo{i:02d}.wav"; sf.write(f, s, sr)
    cues.append({"i": i, "t0": t0, "shift": shift, "sub": sub, "dur": round(len(s) / sr, 3), "text": text,
                 "wav": str(f.relative_to(HERE)), "sr": sr})
    print(f"{i:02d} {t0:5.1f} +{len(s)/sr:4.2f}s  {text}")
json.dump({"voice": VOICE, "speed": SPEED, "cues": cues}, open(HERE / "out/vo.json", "w"), indent=1)
