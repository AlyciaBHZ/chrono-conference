# Keynote cinema pipeline

Use `pipeline.py` to capture the eight v11 venue takes and rebuild the ten-chapter v12 edit. The work directory defaults to `.cache/cinema`. Each stage puts its inputs and outputs there or reads the explicitly supplied seed directory. Use one work directory per shoot.

## Setup

Use macOS or Linux with Python 3.12 or 3.13, Node 22.18 or later, npm, Git, and FFmpeg with `libx264`, AAC and `ffprobe`. Install Chrome or the Chromium browser supplied by the repository's pinned browser package. Linux also needs the browser's system libraries and, for system font fallback, Fontconfig and a CJK font.

Run these commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/project/cinema/requirements.txt pytest
npm ci
tools/fetch-fonts.sh
python tools/project/cinema/pipeline.py doctor
```

For the bundled browser, run `npx playwright install chromium` after `npm ci` and use the browser-dependency install command for your Linux distribution if required. `CHROME_BIN` can select a specific executable. On macOS the default GPU backend is Metal. On Linux the runner probes the default GPU and retries with SwiftShader when the probe fails. Use `--gpu swiftshader` when a browser has WebGL but the hardware path fails on the scene. The font resolver looks in `.cache/fonts` for Noto Sans SC, JetBrains Mono and Chakra Petch before using system fonts.

`doctor --dry-run` lists the probes without running them. Each stage returns zero on success and a nonzero code on failure. The capture stages promote complete encodes by renaming their temporary output. Re-run a failed stage with the same inputs once its error is resolved.

## Capture and edit

Use the registered publication build to serve the conference pages on port 8000. Run these preparation commands when ready to create site artifacts.

```sh
./tbook build html viz site
./tbook serve --port 8000
```

In a second shell with the same Python environment, set `CINEMA_STEMS` to a prepared seed directory. Set `CINEMA_METAVERSE_SHARE_URL` to the venue's authorized share URL if the checkout needs to pull the exact base scene. A separately authenticated upstream SDK can also pull it. Set `METAVERSE_REF` to the viewer revision used for the shoot, or `dev` to try the current upstream development branch.

```sh
cinema=tools/project/cinema/pipeline.py
python "$cinema" capture-live
python "$cinema" deep-assets
python "$cinema" decks --stems-dir "$CINEMA_STEMS"
python "$cinema" camera --metaverse-ref "${METAVERSE_REF:-dev}" --deep-lobby
python "$cinema" edit --stems-dir "$CINEMA_STEMS"
```

- `capture-live` takes 1920 × 1080 pictures at 30 fps. Use `--site-base` for a different build URL and repeat `--shot` for individual takes. `obs` is the v11 four-mode sequence. `observatory` is the 3D station and galaxy sequence. `books` produces the 32 s, 38 s and 30 s library plates. It writes book totals to `live-stats.json`, alongside the observatory counters recorded from the live scene. Experiment-card counts use distinct published preset IDs per lab.
- `deep-assets` renders the six M03 and M04 plates at 1920 × 1080. `decks` renders seven motion decks as H.264, each in 1920 × 818 and 1920 × 1080. `--number` selects one deck, including both forms.
- `camera` fetches the requested ref into the work directory, builds the upstream SDK and web viewer, and serves the local Marina Bay scene. It captures the eight original 1920 × 818, 30 fps paths and runs shot verification. `--deep-lobby` adds both v12 chapter-specific projections. `--scene-seq` selects an upstream snapshot sequence when pulling. Use `--ids 7 --scout` for stills from the final orbit. `--viewer-url` and `--three-dir` can use an existing compatible preview and the matching Three.js build.
- `TILE_CACHE_DIR` is optional. It accepts a `tile-index.json` and files named by the SHA-256 of the full tile URL, either directly or in `tiles/`. Missing tiles use OpenFreeMap live. The Earth ascent samples four separately prepared textures. `--earth-dir` can supply the original `earth.jpg`, `cloud-mask.jpg`, `regionwide.jpg` and `straits.jpg`. The default downloads replacements into the work directory using Earth maps from [Solar System Scope](https://www.solarsystemscope.com/textures/) and regional tiles from [World Imagery](https://www.arcgis.com/home/item.html?id=10df0be9f3504b6ea27c8da48d06a7eb).
- `edit` renders the feature, chapters, native widescreen covers, thumbnails, trailer and QA receipts. It leaves the rendered master and trailer under `edit/` and writes the screening-room media and `SHA256SUMS` to a new `frozen-*` directory. Use `--output-dir` to name that directory. The 1920 × 818 feature keeps the full 1238 × 696 UI raster above the caption well, uses horizontal subpixel travel at constant velocity where directed, and centers decks at 1634 × 696.

### Dated metrics and redaction

Supply `--metrics dec-06-metrics.json` to `decks`, `sound-patch` and `edit` to fill gaps in the live figures. Store integers under `decks` for `rebuilds`, `arena_seats`, `audited_skills`, `encrypted_devices`, `workflows`, `workflow_total`, `tests` and `frozen_theorems`. Use `observatory` for `truth_nodes`, `galaxies`, `departments` and `station_relays`, and `books` for `books`, `lean_verified`, `cited_declarations`, `labs`, `films` and `experiment_cards`. Record the snapshot date, source revision and counting definition with the data. When both sources carry a metric, `live-stats.json` supplies the value that appears in the capture.

`capture-live --blocklist PATH` accepts extra lowercase SHA-256 digests separated by whitespace. Hash normalized lowercase letters and numbers with punctuation and spaces removed. The capture checks DOM text, replaces matching text ranges, and hides the requested observatory telemetry. Review archival tape, embedded video and canvas pixels in the Dec 6 acceptance shoot.

### Optional cue replacement

For the Dec 6 edit, run the existing film TTS pipeline in a temporary directory with the cached ONNX model and voice bank. Install its Python dependencies from `theme/film/requirements.txt`. Supply the original M07 dry voice directory's parent and the modular feature score.

```sh
python "$cinema" sound-patch --work-dir "$SHOOT" --stems-dir "$CINEMA_STEMS" \
  --metrics "$SHOOT/dec-06-metrics.json" --model-dir .cache/film/models \
  --voice-dir "$V12/voice/modules" --feature-score "$V12/audio/feature_score_modular.wav"
python "$cinema" edit --work-dir "$SHOOT" --stems-dir "$CINEMA_STEMS" \
  --metrics "$SHOOT/dec-06-metrics.json" --patched-audio "$SHOOT/sound-patch" \
  --output-dir "$FROZEN"
```

The audio receipt records the five native-speed takes and carries their bilingual text onto the original cue clock. Each new take must be shorter than its original window. The dry score inputs and PCM samples outside the five windows remain identical.

Supply two native-rate, 48 kHz mono WAV takes. The patch subtracts the original voice gain and adds the replacement inside each fixed cue window. It retains the original PCM samples outside those windows and leaves the score files untouched.

```sh
python "$cinema" sound-patch --stems-dir "$CINEMA_STEMS" \
  --books-voice /path/to/books-cue.wav --trailer-voice /path/to/trailer-cue.wav
python "$cinema" edit --stems-dir "$CINEMA_STEMS" --patched-audio .cache/cinema/sound-patch
```

For local ONNX synthesis, supply `--voice-command`, `--voice-model`, `--books-text` and `--trailer-text`. The command receives `--model MODEL --output WAV` and the cue on stdin. The runner supplies its own tokenizer, voice files and PCM conversion. A take must fit the existing sample window at 1.000x. `--feature-pcm` optionally patches an existing 29,354-frame, little-endian interleaved float32 stereo master at the original M09 cue offsets.

### Local screening room

Run this after building the site and producing the frozen media. Provide the older frozen folders when those archive controls need to play locally.

```sh
python "$cinema" mount-local .cache/cinema/frozen-YYYYMMDDTHHMMSSZ \
  --rc2-dir /path/to/rc2-media --v03-dir /path/to/v03-media
```

The command mounts the folders under `_site/cinema/` and derives the page from `static/cinema/index.html`. Release prefixes become `./media/`, `./media-rc2/` and `./media-v03/`. Serve the result with `./tbook serve --port 8000`.

## Reproducibility matrix

| Stage | Fresh-clone inputs and result | External seed inputs for the 16:18 master |
| --- | --- | --- |
| M03 and M04 graphic plates | Six silent 1920 × 1080 plates render entirely from source with the installed fonts and encoders. | None |
| Local conference takes | The checked-out site's build and its live dependencies supply arena, portal, operations, DAG and three supporting visualizations. | None for these takes |
| Public observatory | The v11 four-mode gestures and the frame-indexed station and galaxy camera render against the current live page. The 3D API and data must be compatible. | None for these live takes |
| Public library | The current catalog and lab pages supply all three timed plates. The browser choreography was rebuilt from the surviving v12 visual record. | None for these live takes |
| Seven decks | The original design, digit counters and screen crops render from source. Several lenses show historical product footage. | `c02`, `c04`, `c05`, `p1` and `ui05` |
| Eight v11 tracks and v12 lobby plates | The v11 path and flight files are byte-identical. The interpolation has the original formulas. The upstream scene needs a compatible web revision, its authorized base snapshot, screen decks and the live `o1` plate. | Both exact original Earth appearance and venue state depend on matching their input assets. |
| Feature picture | The v12 cue cuts, aperture, track and deck geometry are reproducible with matching picture and timing inputs. The library insert uses the surviving frame schedule and a reconstructed compositor. | Historical `c02`, `p3`, `ui05`, `m2`, `m5` and `m6` footage, plus timing JSON. |
| Feature sound and trailer | Reuse the v12 natural-speed narration, assembled movement score and 13-cue trailer rhythm. Cut the trailer picture from the captured shots and the seeded scan-to-world clip. | Chapter mix WAVs, library mix, trailer premix and cue timing. The Dec 6 patch uses isolated voice and score stems. |

Live websites, map imagery, fonts, browser versions and encoder builds affect the rendered bytes. The original capture used a specific venue snapshot and historical assets, and the source pack alone does not establish frame-hash equality with that master. Full live capture and macOS and Linux screening acceptance are pending the Dec 6 shoot.

### Seed directory or release archive

Use this layout. Give archival clips the named prefix, followed by an underscore and any descriptive suffix. Keep one clip per prefix. Use recordings with the original durations and framing for the v11 lens crops and v12 edit ranges.

```text
seed/
  archive/{c02,c04,c05,p1,p3,ui05,m2,m5,m6}_*.mp4
  audio/modular-timings.json
  audio/modules/M01_mix.wav ... M09_mix.wav
  books/m09-timeline.json
  books/M09_mix.wav
  books/{m09_score,M09-07,M09-08,M09-10,t11b_books}.wav    patch stems
  trailer/edit.json
  trailer/teaser-premix.wav                  original 74.5-second v12 premix
```

The timing files carry original bilingual cue text and exact sample ranges. The trailer edit supplies the final frame count, Books insert, closing hold and all 13 narration windows. Use `--seed-archive` in place of `--stems-dir` for a tar or ZIP with this layout. An archive can be local or an HTTPS release asset URL. Pass `--seed-sha256` if you have its published digest. The distribution of stems and archival footage is external to this checkout.

## Source verification

```sh
python3 -m unittest discover -s tools/project/cinema -p 'test_*.py' -v
pytest tools/project/
mise run harness-check --base origin/dev
```

The Python tests verify the original camera source hashes, geometry against pixel arrays, command construction with mocked processes, and the text tree against hashed prohibited terms. The browser and encoder commands report actual capture timing and media properties when run separately.
