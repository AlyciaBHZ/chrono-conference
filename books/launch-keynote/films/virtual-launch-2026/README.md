# Build for What Comes Next: The 2026 Virtual Launch (`virtual-launch-2026`)

> 面向未来的造物 · 2026 线上发布会全片

## Overview

Across six chapters and ten scenes (`7:54`), the launch film flies from ChronoAI Pte. Ltd.'s Singapore office to Tide Arena over Marina Bay, demonstrates `NyxID`, the complete five-layer vehicle, executable Rust judges, and nine standalone AI employee roles live on screen, and—after an iconic "One more thing." orbital jump—enters the independent research observatory of The Omega Institute (`live.trureturing.org`) for live Lean 4 kernel verification before closing on simultaneous views of sunlit Marina Bay and the observatory's galaxies.

The narration (`af_heart`, built-in template female voice), bilingual single-row subtitles, and six chapter openings are in [script.json](script.json). The pipeline synthesizes the English narration natively with the built-in voice and ducks the five-movement 120 BPM cinematic electronic-orchestral soundtrack ([music/score.mp3](music/score.mp3)) under speech at broadcast loudness (`-14 LUFS`). [scenes.js](scenes.js) times kinetic titles and telemetry to those lines across uniform obsidian cinema framing. Green `LEAN ✓` labels cite the three frozen theorems in [film.json](film.json); open questions carry red `OPEN` labels, and analogies carry amber labels.

## Capture and verification

[clips.json](clips.json) lists the ten forward-only 1920×1080 H.264 masters by scene and records each clip's SHA-256 digest. Stage the ten MP4s in the ignored `out/clips/` directory. Each clip plays forward at 30 fps beyond its measured scene duration—chaining both 3D WebGL worlds, live running product captures, and six live interactive laboratory inserts (`NYXID//VAULT`, `VEHICLE//STACK`, `HARNESS//DELTA`, `OPS//LEDGER`, `LAUNCH//ARENA`, and `TRUTH//DAG`)—and the finale transitions from the orbital return flight into a live 960×1080 dual-world split with a two-pixel divider. The canvas preview uses [JPEG plates](assets/) for all ten scenes.

From the repository root, render both narrated editions and regenerate the poster with the measured timeline and self-hosted fonts.

```sh
film=books/launch-keynote/films/virtual-launch-2026
FILM_REQUIRE_CLIPS=1 FILM_STRICT=1 theme/film/film.sh "$film" all narrated narrated_720p cover
FILM_STRICT=1 theme/film/film.sh "$film" poster
```

The compositor verifies all ten clip hashes before rendering. The mux embeds the six chapters in the MP4s and writes the matching `out/chapters.vtt` for the preview player.
