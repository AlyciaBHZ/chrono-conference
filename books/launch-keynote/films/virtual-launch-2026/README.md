# THE AGE OF SHARED GLORY (Four-Screen Director's Cut)

> 与智能体共创荣耀（四屏导演剪辑版） · December 17, 2026, 10:00 a.m. SGT

Street Corner opens at 10:00 a.m. Singapore time. The closing invitation lists live.trureturing.org, nyxid.ai and contact@chrono-ai.fun.

The camera enters through the flower-mat doorway with the lobby LED wall already lit. The manifesto opens on that screen, then NyxID, Ornn and heca return to it. The 1,108-seat Tide Arena projects the spatial rebuild and the nine teammates’ work. NyxBot moves the watch to Marina Bay’s 253-metre waterfront screen. The unbroken flight out of Singapore reveals Earth before The Omega Institute appears on the 5,306-kilometre orbital screen. The fourth medal celebrates 223 collaborating scholars, 32 joint papers and the resolution of 127 problems that had been open for at least a decade. The oldest had stood for 47 years.

## Picture and sound

The ten scenes run from 0, 51, 104, 157, 208, 245, 277, 318, 368 and 432 seconds to the final cut at 480 seconds. The scene clips are 1920×818 at 30 fps. Each has a 15-frame moving handle. Scene 8 opens with the remainder of the preceding camera take. The final invitation is part of the moving dual-world image. [Clip manifest and SHA-256 digests](clips.json)

The public build synthesizes the 78 English cues at 1.18× to fit the recorded score and times the English and Chinese subtitle rows to the resulting narration. The director's master starts with 1.08× takes and fits them to the same five-movement score using edited pauses and pitch-preserving timing adjustments. Both editions use the [bilingual script](script.json). The three theorem badges in scene 9 cite the declarations in [film.json](film.json).

## Local mastering

Place the clips listed in the manifest under `out/clips/`. Use the verified director’s timeline in `out/timeline.json` and its matching narration mix for both resolutions. Render with self-hosted fonts.

```sh
film=books/launch-keynote/films/virtual-launch-2026
export FILM_REQUIRE_CLIPS=1 FILM_STRICT=1
theme/film/film.sh "$film" frames
```

Stream-copy the verified director’s AAC and chapter marks into both masters. The D-major coda runs from 475 to 480 seconds, and the closing invitation holds through frame 14,399. The web poster and the full-resolution cover use the *Horizon* artwork. The Canvas poster draws the full-bleed artwork, including its original lettering.

The Earth pull-out includes the Cosmic Reef image by NASA, ESA and STScI. Singapore regional imagery is credited to Esri, Vantor, Earthstar Geographics and the GIS User Community. [Cosmic Reef image](https://esahubble.org/images/heic2007a/) · [Terrestrial and cloud textures](https://github.com/turban/webgl-earth)
