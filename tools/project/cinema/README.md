# Keynote cinema pipeline

Use `pipeline.py` to capture the eight v11 venue takes and rebuild the ten-chapter v12 edit. The work directory defaults to `.cache/cinema`. The checkout includes the edit clocks and the archival inputs. Each stage writes its output to the work directory. Use one work directory per shoot.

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

In a second shell, activate the cinema Python environment. Run the voice synthesis step below before editing. Set `CINEMA_METAVERSE_SHARE_URL` to the share URL issued for the Marina Bay workspace and set `METAVERSE_REF` to a compatible viewer revision. The capture records live counters for overlays.

The Marina Bay checkout contains the workspace configuration and requires a snapshot pull. A credential-free `pull --assets` with the stock configuration exits 1 at the NyxID token lookup. For an external shoot, obtain a read-enabled share URL for the workspace's configured space ID, in the form `https://HOST/s/SPACE#share=TOKEN`. The SDK's `pull --share … --assets` reads public snapshots and their assets without a NyxID login. For the Dec 6 scene, use viewer revision `b71976ebaf9d5ea33321aecb1f8c4432ec02fe92` and a share that grants access to snapshot 339. Put the URL in the environment or use `--share-url`. An already authenticated SDK session is an alternative.

```sh
cinema=tools/project/cinema/pipeline.py
python "$cinema" capture-live
python "$cinema" deep-assets
python "$cinema" decks
python "$cinema" camera --metaverse-ref "$METAVERSE_REF" --scene-seq 339 --deep-lobby
python "$cinema" edit
```

- `capture-live` takes 1920 × 1080 pictures at 30 fps. Use `--site-base` for a different build URL and repeat `--shot` for individual takes. `obs` is the v11 four-mode sequence. `observatory` is the 3D station and galaxy sequence. `books` produces the 32 s, 38 s and 30 s library plates. The same stage shoots the 32 s M08 verification-ledger take. It writes book totals to `live-stats.json`, alongside the observatory counters recorded from the live scene. Experiment-card counts use distinct published preset IDs per lab.
- `deep-assets` renders the six M03 and M04 plates at 1920 × 1080. `decks` renders seven motion decks as H.264, each in 1920 × 818 and 1920 × 1080. `--number` selects one deck, including both forms.
- `camera` fetches the requested ref into the work directory, builds the upstream SDK and web viewer, and serves the local Marina Bay scene. It captures the eight original 1920 × 818, 30 fps paths and three additional continuous takes for the arena return, bay descent and coda. IDs 8–10 select the additional takes. Shot verification runs on the selected tracks. `--deep-lobby` adds both v12 chapter-specific projections. `--scene-seq` selects an upstream snapshot sequence when pulling. Use `--ids 7 --scout` for stills from the final orbit. `--viewer-url` and `--three-dir` can use an existing compatible preview and the matching Three.js build.
- `TILE_CACHE_DIR` is optional. It accepts a `tile-index.json` and files named by the SHA-256 of the full tile URL, either directly or in `tiles/`. Missing tiles use OpenFreeMap live. The Earth ascent samples four separately prepared textures. `--earth-dir` can supply the original `earth.jpg`, `cloud-mask.jpg`, `regionwide.jpg` and `straits.jpg`. The default downloads replacements into the work directory using Earth maps from [Solar System Scope](https://www.solarsystemscope.com/textures/) and regional tiles from [World Imagery](https://www.arcgis.com/home/item.html?id=10df0be9f3504b6ea27c8da48d06a7eb).
- `edit` renders the feature, chapters, native widescreen covers, thumbnails, trailer and QA receipts. It leaves the rendered master and trailer under `edit/` and writes the screening-room media and `SHA256SUMS` to a new `frozen-*` directory. Use `--output-dir` to name that directory. The 1920 × 818 feature keeps the full 1238 × 696 UI raster above the caption well, uses horizontal subpixel travel at constant velocity where directed, and centers decks at 1634 × 696.

### Dated metrics and redaction

Supply `--metrics "$METRICS"` to `decks`, `sound-patch` and `edit` to fill gaps in the live figures. Store integers under `decks` for `rebuilds`, `arena_seats`, `audited_skills`, `encrypted_devices`, `workflows`, `workflow_total`, `tests` and `frozen_theorems`. Use `observatory` for `truth_nodes`, `galaxies`, `departments` and `station_relays`, and `books` for `books`, `lean_verified`, `cited_declarations`, `labs`, `films` and `experiment_cards`. Record the snapshot date, source revision and counting definition with the data. When both sources carry a metric, `live-stats.json` supplies the value that appears in the capture.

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

## Rebuild inputs

`specs/` supplies the three bilingual edit clocks. Feature timing uses 48 kHz sample offsets and trailer picture uses 30 Hz frame offsets. The modular file preserves the original source identity for the Taiji mix, `audio/modules/M09_mix.wav`. Its `feature_id` is M10. The separate Books timeline owns M09 in the finished feature and uses `books/M09_mix.wav`. Only that timeline receives Books caption changes.

### Narration and music

Install the film dependencies and download the local voice assets using the existing setup entry point. The following command writes the ten chapter mixes and trailer premix needed by `edit`.

```sh
theme/film/setup.sh
.cache/film/venv/bin/python tools/project/cinema/audio_voice.py --model-dir .cache/film/models
```

`audio_voice.py` reads the three specs, synthesizes 105 feature and 13 trailer cues through the film ONNX pipeline at 1.000×, and places the takes on the sample clock. It mixes the repository's keynote `music/score.mp3` with feature narration, and `assets/trailer_score.mp3` with trailer narration. The script conforms the trailer score to the edit before ducking music under speech. `--score` and `--trailer-score` accept alternate beds with the same timing. `--output` defaults to `.cache/cinema/seed`. Use `--stems-dir` on `edit` when you write the mixes to another directory.

`audio_score.py` reconstructs the earlier eight-minute five-movement arrangement. It supplies the movement prompts, tempos, durations and seeds to a locally installed [GPU backend](https://github.com/repositories/1050131556). Use the backend's Python environment with NumPy, SciPy and SoundFile installed. Set `GPU_HANDLER` to the backend's handler module and class joined by a colon. The handler must expose `initialize_service`, and the adjacent `inference` module must expose `GenerationParams`, `GenerationConfig` and `generate_music`. Set `GPU_ROOT` to the installed backend directory and `GPU_CHECKPOINT` to its selected checkpoint. Use `--gpu-device` to select the device when automatic selection is unsuitable.

```sh
python tools/project/cinema/audio_score.py generate --gpu-handler "$GPU_HANDLER" \
  --gpu-root "$GPU_ROOT" --gpu-checkpoint "$GPU_CHECKPOINT"
python tools/project/cinema/audio_score.py master --output .cache/cinema/score/score.mp3
```

An external generator command can also follow `generate --`. It accepts `--output`, `--duration`, `--bpm`, `--key`, `--seed` and `--caption` and emits exact-length 48 kHz stereo PCM. The default selection generates the five base movements. To generate the alternate take, select `--take 3-alt` and supply `--third-seed`. The mastering command includes the original movement clock.

Different generators or weights can produce different waveforms from the same prompts and seeds. The eight-minute arrangement predates the ten-chapter cut, which uses the checked-in 16:18 score.

### Archival footage

The clips under `assets/` are historical recordings used by the decks and the edit. The offsets below are half-open windows on the original recordings.

| Input | Original interval | Encoded raster and use |
| --- | --- | --- |
| `c04_heca_multidevice_docker.mp4` | 2–18.4 s | 848 × 282 for the 847 × 282 engine lens |
| `c05_daily_life_chef_supervision.mp4` | 18.1–23.6 s | Two 414 × 170 views packed side by side for the 414 × 169 lenses |
| `p1_nyxid_live.mp4` | 22–36 s | 890 × 210 CLI lens with its three original crops |
| `ui05_ornn_heca_live.mp4` | 0–16 s | 1238 × 696 for the M04 aperture and the Ornn / heca lens |
| `c02_metaverse_scan_to_world.mp4` | 0–26 s | 1920 × 1080 for M02, the trailer and deck01 |

For a repeat of the frozen shoot, `--stems-dir` or `--seed-archive` can supply original timeline JSON and archived camera or browser takes. Put optional originals under `archive/` with one MP4 per original key prefix. Original files use their original offsets and crops. Bundled trims use the offsets and geometry in `decks/screens.py`.

Live data, scene revision, map imagery, fonts and encoder builds affect the rendered bytes. An external shoot reconstructs the edit and motion from the available scene, while the frozen shoot used its pinned snapshots and previously recorded tracks.

## Source verification

```sh
python3 -m unittest discover -s tools/project/cinema -p 'test_*.py' -v
pytest tools/project/
mise run harness-check --base origin/dev
```

The Python tests verify the original camera source hashes, geometry against pixel arrays, command construction with mocked processes, and the text tree against hashed prohibited terms. The browser and encoder commands report actual capture timing and media properties when run separately.
