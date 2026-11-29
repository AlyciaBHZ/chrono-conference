# THE AGE OF SHARED GLORY (Taiji Dual-Polarity Futurist Cut)

> 与智能体共创荣耀（曜白 ⇄ 星穹） · December 17, 2026 · 10:00 a.m. SGT

The film opens at Donna’s desk in the Singapore sky-office. A station turns quietly on a screen above the lobby. NyxID’s live terminal, the 1,108-seat Tide Arena and the 253-metre Marina Bay screen share the ceramic-white frame. As the camera crosses Earth’s horizon, the frame changes to deep-space glass and the orbital screen reveals The Omega Institute. Inside the station, the tour follows the department relays, the observatory’s four modes and eight spiral Truth Galaxies.

Four honors accompany the live Lean terminal, verification graph, Mathematical Atlas and bilingual library. The three green theorem badges appear on the evidence rail. The final invitation brings the sunlit bay and orbital station together through the last frame. [Pinned declarations](film.json)

## Picture and sound

The director’s cut runs for 14,400 frames at 30 fps. Its ten scenes start at 0, 51, 104, 157, 208, 245, 277, 318, 368 and 432 seconds. The 1920×818 scene clips include fifteen additional frames each. The final fifteen ascent frames continue into scene eight across the master cut. [Scene files and SHA-256 digests](clips.json)

The 78 English voice cues share their timing with both subtitle rows. Director’s takes use the built-in female voice at 1.08× with pitch-preserving edits to the recorded score. “One more thing.” runs from 319.100 to 319.978 seconds. The last line ends at 475.000, leaving the D-major coda five seconds. The browser edition synthesizes at 1.27× with its own measured cue timings. [Bilingual screenplay and director’s scene windows](script.json)

## Local mastering

Stage the files listed in the clip manifest under `out/clips/`, with the director’s measured timeline and matching audio mix in `out/`. Render both resolutions with the self-hosted fonts.

```sh
film=books/launch-keynote/films/virtual-launch-2026
export FILM_REQUIRE_CLIPS=1 FILM_STRICT=1
theme/film/film.sh "$film" frames
```

Both masters use the same stereo AAC and chapter marks. The closing image carries the final captions during narration and holds the invitation through frame 14,399. The browser player and export use the same full-bleed Taiji Split cover. Its sky-office inset is the lobby camera’s eight-second exposure. [Taiji Split cover](assets/cover-taiji.jpg)

Singapore regional imagery is credited to Esri, Vantor, Earthstar Geographics and the GIS User Community. [Terrestrial and cloud textures](https://github.com/turban/webgl-earth)
