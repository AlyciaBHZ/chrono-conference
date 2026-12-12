# M03 NyxID redesign

The M03 scene produces 4,101 frames at 1920 × 818 and constant 30 fps. The chapter master combines BT.709 H.264 video and 48 kHz stereo AAC in a faststart MP4.

Run the [cinema setup](../README.md#setup) first. The renderer uses the Chromium and FFmpeg installations from that setup. It selects the film Python environment when the active interpreter lacks the narration dependencies.

## Prepare assets

Use the same output root for preparation and rendering. The default render root is `.cache/cinema/redesign`.

```sh
out_root=.cache/cinema/redesign
python tools/project/cinema/redesign/prepare_m03_assets.py \
  --assets-root "$out_root/assets" --brand-only
```

The six official NyxID SVGs are bundled verbatim in [redesign/brand/](brand/). The command copies them offline and prints their SHA-256 checksums. It fetches any missing bundled SVG from the public frontend directory. Use `--brand-src DIRECTORY` to select a different local copy. [Public SVG source](https://github.com/ChronoAIProject/NyxID/tree/main/frontend/public)

The 19 sanitized raw staging UI PNGs remain external until they are committed. Full rendering requires these originals. Supply their directories with `--stills-dirs`. The preparation script writes 18 crops and copies `before.png` and `after.png` into the scene's assets.

- `after.png`, `balance.png`, `before.png`, `brief.png`, `catalog.png`, `connect.png`, `crew.png`
- `grants.png`, `history.png`, `machine-setup.png`, `memory.png`, `metric.png`, `overview.png`
- `phone.png`, `remember.png`, `revoke.png`, `schedule.png`, `settings-channels.png`, `team.png`

```sh
python tools/project/cinema/redesign/prepare_m03_assets.py \
  --assets-root "$out_root/assets" --stills-dirs "$STILLS_DIR"
```

## Render

```sh
python tools/project/cinema/redesign/render.py --chapters M03 --out-root "$out_root"
```

The public cinema entry point is `python tools/project/cinema/pipeline.py redesign --chapters M03`. Add `--preview-frames 0,340,600` to write `m03/preview_sample.png` with the selected frame labels. Use `--skip-audio` to reuse the existing timeline and mix, and `--no-gpu` to force software rendering. The full run writes `m03/final.mp4`.

The chapter timing and narration are in [cues_spec.json](cues_spec.json). The audio builder writes the timeline, two subtitle tracks, and mix. The [HTML scene](m03_scene.html) uses the bundled motion helper and relative assets. The [CDP renderer](render_cdp.mjs) serves those files over loopback HTTP, calls the scene once per frame, and streams the captures to the shared encoder.
