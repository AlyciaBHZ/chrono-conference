# Conference Keynote Redesign Pipeline (M03 NyxID)

Deterministic code-first + hybrid cinema production pipeline for chapter `M03` (`136.700 s`, `4,101 frames`) at `1920 × 818`, constant `30/1` fps, H.264 `yuv420p` (`bt709`), `48 kHz` stereo AAC (`256k`, `+faststart`).

## Files

- `cues_spec.json`: Single source of truth for bilingual captions, `1.000×` narration copy, shot frame bounds, polarity sequence, quiet-breath dips, silence vacuums, and Kinetic Foley SFX events.
- `build_audio.py`: Synthesizes `1.000×` speech via the shared film TTS helper, sculpts the checked-in `score.mp3` chapter intervals, synthesizes stereo Kinetic Foley SFX in NumPy/SciPy, masters to `-14.2 LUFS` / `< -1.5 dBTP`, and emits `timeline.json`, `subtitles_en.srt`, `subtitles_zh.srt`, and `mix.wav`.
- `m03_scene.html`: Deterministic `window.renderFrame(t, frameIndex, fps)` studio composition for NyxID combining real sanitized staging captures with floating 3D optical planes, depth-of-field rack focus, matte-titanium mobile framing, and obsidian vault zero-secret proof (`HTTP 200 → HTTP 401`).
- `prepare_m03_assets.py`: Copies the official NyxID SVG lockups and writes the cleanly cropped M03 stills the scene uses.
- `render.py`: End-to-end audio + browser CDP frame render + sample-locked mux runner.

## Reproducible Commands

```sh
# 1. Audio + timelines + bilingual SRTs
python tools/project/cinema/redesign/build_audio.py \
  --spec tools/project/cinema/redesign/cues_spec.json \
  --model-dir "$MODEL_DIR" \
  --score books/launch-keynote/films/virtual-launch-2026/music/score.mp3 \
  --out-root "$OUT_ROOT" \
  --chapters M03

# 2. Full chapter renders (or pass --preview-frames 0,340,600,... for a quick style sample)
python tools/project/cinema/redesign/render.py \
  --out-root "$OUT_ROOT" \
  --cdp-script "$UVS_RENDER_CDP" \
  --skip-audio \
  --chapters M03
```
