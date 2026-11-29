# THE AGE OF SHARED GLORY (Director's Cut)

> 与智能体共创荣耀（导演剪辑版） · December 17, 2026, 10:00 a.m. SGT

Street Corner opens at 10:00 a.m. Singapore time. The closing invitation lists live.trureturing.org, nyxid.ai and contact@chrono-ai.fun.

The camera enters the Singapore office through the flower-mat doorway and settles on the ChronoAI logo wall. Six keynote decks follow the team's work from a 5.9 MB lobby scan to a 1,108-seat arena. NyxID, Ornn and heca, and the nine-role operating team appear on the physical office LED wall as well as on the full screen. The flight from the office to Earth and the nebula introduces The Omega Institute. Four medal citations follow, including the public replay of Levent Alpöge’s Riemann proof.

## Picture and sound

The ten scenes run from 0, 51, 104, 157, 208, 245, 277, 318, 368 and 432 seconds to the final cut at 480 seconds. The scene clips are 1920×818 at 30 fps. Each has a 15-frame moving handle. Scene 8 opens with the remainder of the preceding camera take. The final invitation is part of the moving dual-world image. [Clip manifest and SHA-256 digests](clips.json)

The public build synthesizes the 78 English cues at 1.18× to fit the recorded score and times the English and Chinese subtitle rows to the resulting narration. The director's master starts with 1.08× takes and fits them to the same five-movement score using edited pauses and pitch-preserving timing adjustments. Both editions use the [bilingual script](script.json). The three theorem badges in scene 9 cite the declarations in [film.json](film.json).

## Local mastering

Place the clips listed in the manifest under `out/clips/` and the 78 locally mastered narration takes under `voice/`. Measure the narration and run the clip compositor with self-hosted fonts.

```sh
film=books/launch-keynote/films/virtual-launch-2026
export FILM_REQUIRE_CLIPS=1 FILM_STRICT=1
theme/film/film.sh "$film" tts
theme/film/film.sh "$film" frames
theme/film/film.sh "$film" cover
```

For the director's audio master, import the recorded score with the music step. Restore the recorded coda in the imported bed at the same gain from 475 seconds to the picture cut, then run the mix step. Mux both resolutions with the same level-checked 48 kHz AAC track. The closing invitation holds through frame 14,399.

The Earth pull-out includes the Cosmic Reef image by NASA, ESA and STScI. Singapore regional imagery is credited to Esri, Vantor, Earthstar Geographics and the GIS User Community. [Cosmic Reef image](https://esahubble.org/images/heic2007a/) · [Terrestrial and cloud textures](https://github.com/turban/webgl-earth)
