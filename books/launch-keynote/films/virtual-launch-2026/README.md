# THE AGE OF SHARED GLORY · The 2026 Virtual Launch (`virtual-launch-2026`)

> 面向未来的造物 · 2026 线上发布会全片

## Overview

Grounded in one conviction—that truly great agents are teammates of flesh and blood with taste who know what is good, right, and beautiful—this 8:00 launch film follows a 5.9 MB phone scan sculpted over 87 iterations into Marina Bay and Tide Arena, scoped keycard trust with NyxID, engine-independent craft across every device with Ornn and heca, a round-the-clock NyxBot watch and “Hey Nyx” physical companions, nine tireless teammates carrying the midnight shift into golden dawn alongside Donna and Blossom, and—on "One more thing"—the independent The Omega Institute's live Orbital Command Station and four sculpted Agent Hall of Honor medals, closing without fading out over a living dual-world horizon for the December 17, 10:00 a.m. SGT opening. The story runs across six chapters and 78 bilingual cues in [script.json](script.json).

The film pipeline synthesizes the English narration with `af_heart` at 1.08× over a lush five-movement 120 BPM orchestral-electronic score (`music/score.mp3`). Each cue has one English row and one Chinese row. The three green theorem badges cite the frozen declarations in [film.json](film.json).

## Capture and verification

Stage the ten forward-only 1920×818 H.264 masters in `out/clips/`. Each includes at least half a second of moving picture beyond its scene. Use the measured `out/timeline.json` for sound cues. The MP4s include editing handles. [Clip filenames and SHA-256 digests](clips.json)

The scan replay, blueprint arena with scoped credentials, orbital studio, sky-office optical watch, midnight-to-dawn Singapore skyline, 3D Tide Arena, orbital station, medal citations, and non-fading dual-world closing frame sit cleanly inside the 1920×818 aperture. The chapter pills and theorem badges occupy separate obsidian bands around them. The still player uses [1920×818 plates](assets/) and changes the medal image as each citation begins. The poster uses the sunlit Tide Arena plate.

From the repository root, synthesize the timeline for scoring. After fitting the score, render both narrated editions and the full-resolution cover.

```sh
film=books/launch-keynote/films/virtual-launch-2026
theme/film/film.sh "$film" tts
FILM_REQUIRE_CLIPS=1 FILM_STRICT=1 FILM_WORKERS=2 theme/film/film.sh "$film" all narrated narrated_720p cover
```

The source score runs to 8:01.500. The coda pass preserves its recorded dynamics through the 8:00.000 picture cut.

The compositor verifies all ten clip hashes before rendering. The mux embeds the six chapters in the MP4s and writes the matching `out/chapters.vtt` for the preview player.
