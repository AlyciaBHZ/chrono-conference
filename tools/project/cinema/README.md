# Keynote cinema pipeline

Use a dedicated work directory per shoot. The default is `.cache/cinema`.

## Catalog

Run `python tools/project/cinema/pipeline.py catalog` or add `--json` for paths, commands, and input requirements. The catalog inventories 37 published film, cinema output, and checked-in video entries, plus one unpublished example film. It lists the two checked-in music inputs separately.

| Category | Reproduction |
| --- | --- |
| 8 published book films | `./tbook build films --book BOOK --film FILM` using the book and film IDs in the catalog. |
| 14 widescreen masters | `python tools/project/cinema/pipeline.py build` produces Feature 1080p and 720p, Teaser 1080p and 720p, and M01–M10. The camera uses the read-only online venue share in [specs/venue.json](specs/venue.json). |
| 1 M03 NyxID redesign | `python tools/project/cinema/pipeline.py redesign` uses the bundled CDP renderer. The 19 sanitized staging PNGs must be supplied separately. [Redesign instructions](redesign/README.md) |
| 5 archival clips | `c02`, `c04`, `c05`, `p1`, and `ui05` are checked-in footage used as source inputs. |
| 9 prebuilt Finance clips | `fin00`–`fin08` are checked-in MP4s. Their generators are missing, so the MP4s are the available source. [Shot sheet](assets/FINANCE_SHOT_SHEET.md) · [Batch 2 shot sheet](assets/FINANCE_SHOT_SHEET_BATCH2.md) |
| 2 scores | `books/launch-keynote/films/virtual-launch-2026/music/score.mp3` and `tools/project/cinema/assets/trailer_score.mp3` are checked-in audio inputs. |
| 1 unpublished example film | The site hides `example-monograph / golden-deficit`. The current publishing configuration excludes it from `tbook build`. |

## Setup

Use macOS or Linux with Python 3.12 or 3.13, Node 22.18 or later, npm, Git, and FFmpeg with `libx264`, AAC, and `ffprobe`. On Linux, install the GPU driver and give the rendering user access to the GPU device. If system browser libraries are missing, run `npx playwright-chromium install-deps chromium` after `npm ci`. System font fallback on Linux uses Fontconfig and a CJK font.

```sh
git clone --branch dev https://github.com/ChronoAIProject/chrono-conference.git
cd chrono-conference
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r tools/project/cinema/requirements.txt pytest
npm ci
npx playwright-chromium install chromium
tools/fetch-fonts.sh
theme/film/setup.sh
cinema=tools/project/cinema/pipeline.py
python "$cinema" doctor
```

`doctor` checks the browser, Python dependencies, voice runtime, fonts, and network inputs. `doctor --dry-run` lists the probes without running them. `CHROME_BIN` selects a specific browser.

macOS defaults to Metal. On headless Linux, the launcher tries the default GPU backend, Vulkan, and EGL in order and uses software rendering if none initializes WebGL 2 on hardware. Set `CINEMA_GPU=vulkan`, `CINEMA_GPU=gl-egl`, or `CINEMA_GPU=swiftshader` to select a backend. The probe reports the active WebGL 2 renderer.

```sh
node tools/project/cinema/browser.mjs --probe
```

Prepare and serve the conference site in a separate process.

```sh
./tbook build html viz site
./tbook serve --port 8000
```

## Build with an online venue

After setup on a fresh GPU machine, `build` and `camera` use the read-only online venue share shipped in [`tools/project/cinema/specs/venue.json`](specs/venue.json) without any extra environment variables. `--viewer-url` or `CINEMA_VIEWER_URL` overrides the default. For a private share, set `CINEMA_VIEWER_URL` through a prompt with input echo disabled. The online camera installs `three@0.184.0` into the work directory on first use. `--three-dir` selects an existing compatible build.

```sh
python "$cinema" build
```

`build` runs `capture-live`, `deep-assets`, `decks`, `camera --deep-lobby`, `voice`, `edit`, and `verify` in order. It accepts `--site-base`, `--work-dir`, and `--model-dir`. It stops on a failed stage. `--mount-local` updates the local screening room after verification. The captured site, current venue scene, map imagery, fonts, and encoder versions affect the rendered bytes.

Use `--local-venue` to build the SDK from the local checkout and serve a local preview. `--metaverse-ref` selects the SDK revision. The preview pulls the checked-in share by default. `--share-url` or `CINEMA_METAVERSE_SHARE_URL` selects a different share, and `--scene-seq` selects a specific snapshot. These scene selectors also select the local preview when no viewer URL override is set.

## Individual stages

- `capture-live` records live plates and writes `live-stats.json`. Repeat `--shot` for individual takes. Use `--site-base` to select the conference site and `--blocklist PATH` to add normalized SHA-256 text digests to the live capture filters.
- `deep-assets` renders the six M03 and M04 plates. `decks` renders seven decks at 1920 × 818 and 1920 × 1080. `--number` selects one deck in both sizes.
- `camera` records tracks 0–10 at 1920 × 818 and 30 fps and checks their decoded timing, motion, and projection. `--deep-lobby` adds and verifies both 540-frame chapter-specific lobby shots. `--ids 0 --scout` captures JPEGs and a scene receipt under `camera/`. It needs deck 00 and the stations plate from the preceding stages. Track 6 prepares the default Earth textures on demand. `--earth-dir` supplies the four prepared textures. `TILE_CACHE_DIR` can supply `tile-index.json` and tiles named by the SHA-256 of their URLs.
- `voice` synthesizes 105 feature and 13 teaser cues at 1.000× and mixes the checked-in scores. It uses the film environment when the active interpreter lacks the dependencies. `--model-dir` defaults to `.cache/film/models` and `--output` defaults to `WORK/seed`. `--score` and `--trailer-score` select alternate music beds with compatible timing. The result contains ten chapter WAVs and `teaser-premix.wav`.
- `edit` renders the masters, covers, thumbnails, and chapter timings. It publishes the media in a new `frozen-*` directory with manifests and `SHA256SUMS`. Use `--output-dir` to specify its name. The default input is the voice output from the same work directory.

Metrics resolve per field from the live capture, then `--metrics` or `CINEMA_METRICS`, then [the dated repository defaults](specs/metrics.json). The five December 6–7 narration revisions are stored on the original sample clocks in `specs/`. The chapter named M09 in the modular source clock supplies finished chapter M10. The Books clock independently supplies finished chapter M09.

## Verify and mount

```sh
python "$cinema" verify .cache/cinema/frozen-release
python "$cinema" mount-local .cache/cinema/frozen-release
python "$cinema" verify-site
```

`verify` scans all 14 MP4s for constant 30 fps, faststart, black, blank, duplicate, and frozen frames, integrated loudness, true peak, A/V timing, and chapter joins. It validates `SHA256SUMS`, compares the two feature encodes with their bilingual caption clock, and writes the 36-frame feature and 16-frame teaser sheets. `--out-dir` defaults to `WORK/qa`. `--skip-captions` omits the feature caption scan. Supply `--ocr-bin` to scan additional sampled frames and cover and thumbnail images. The executable accepts image paths as arguments and returns a JSON object mapping each path to recognized lines. `--audio-receipt` adds cue speeds and padding from an existing receipt.

`mount-local` creates relative links under `_site/cinema/media`. Use `--rc2-dir` and `--v03-dir` to mount the comparison releases locally as well. The screening-room verifier checks asset range responses, browser errors, artwork, overflow, and playback on desktop and mobile. `--url` defaults to `http://127.0.0.1:8000/chrono-conference/cinema/` and `--out-dir` defaults to `WORK/qa/site`. For private GitHub release assets, put a read token in `GH_TOKEN` or name another environment variable with `--github-token-env`.

## Clean local outputs

```sh
python "$cinema" clean --work-dir .cache/cinema --dry-run
```

Run without `--dry-run` to remove the generated stage outputs and frozen folders in that work directory. `--book-out` includes untracked book film output directories. `--site-media` removes generated screening-room media symlinks. The command checks the Git index and preserves directories with tracked files.

## Source verification

```sh
mise run harness-check --base origin/dev --list
mise run harness-check --base origin/dev
.venv/bin/python -m unittest discover -s tools/project/cinema -p 'test_*.py' -v
pytest tools/project/
node --test tools/project/cinema/browser.test.mjs tools/project/cinema/camera/world.test.mjs tools/project/cinema/redesign/render_cdp.test.mjs
./tbook check
```
