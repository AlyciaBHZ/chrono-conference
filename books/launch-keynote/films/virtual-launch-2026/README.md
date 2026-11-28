# Build for What Comes Next: The 2026 Virtual Launch (`virtual-launch-2026`)

> 面向未来的造物 · 2026 线上发布会全片

## Overview

A phone scan of the Singapore lobby grows into Tide Arena over Marina Bay. ChronoAI’s teammates revoke a lease, pair devices through heca, and check what they can see at the dinner table. The independent Omega Institute replays eight departments’ handoffs and honors its agents’ contributions. The story runs across six chapters in [script.json](script.json).

The film pipeline synthesizes the English narration with `af_heart` at 1.12×. Each cue has one English row and one Chinese row. The three green theorem badges cite the frozen declarations in [film.json](film.json).

## Capture and verification

Stage the ten forward-only 1920×1080 H.264 masters in `out/clips/`. Each includes at least half a second of moving picture beyond its scene. Use the measured `out/timeline.json` for sound cues. The MP4s include editing handles. [Clip filenames and SHA-256 digests](clips.json)

The scan replay, Docker sessions, dining observations, orbital station and medal citations have typography in the captures. The chapter pills and theorem badges occupy separate bands around them. The still player uses [1920×818 plates](assets/) and changes the medal image as each citation begins. The poster uses the diagonal phone-scan and Tide Arena plate.

From the repository root, synthesize the timeline for scoring. After fitting the score, render both narrated editions and the full-resolution cover.

```sh
film=books/launch-keynote/films/virtual-launch-2026
theme/film/film.sh "$film" tts
FILM_REQUIRE_CLIPS=1 FILM_STRICT=1 theme/film/film.sh "$film" all narrated narrated_720p cover
```

The compositor verifies all ten clip hashes before rendering. The mux embeds the six chapters in the MP4s and writes the matching `out/chapters.vtt` for the preview player.
