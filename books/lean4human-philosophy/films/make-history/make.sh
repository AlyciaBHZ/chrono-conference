#!/bin/sh
# Lean4Human promo film "Make History": the one entry for every step, run from anywhere.
#
#   ./make.sh setup            npm ci (three.js, esbuild, opentype.js, web fonts)
#   ./make.sh assets           fonts.js, logo.js, tex/page.jpg, tl.js, nodes.js   (needs LEAN4HUMAN)
#   ./make.sh bundle           src/*.js -> bundle.js
#   ./make.sh tts              script.json -> vo/*.wav and timeline.json         (Kokoro, film venv)
#   ./make.sh score            narration + score -> out/mix_voice.wav            (theme/film music.py, mix.py)
#   ./make.sh stills T...      PNG frames at times T (seconds) -> out/stills/
#   ./make.sh render           frames 0-2290 in three parallel segments -> out/seg{A,B,C}.mp4
#   ./make.sh finish           out/lean4human-make-history-{1080p,720p,short-1080p}.mp4, loudness report
#   ./make.sh all              assets bundle tts score render finish
#
# Environment:
#   LEAN4HUMAN   a checkout of the-omega-institute/lean4human holding commit $LOGO_REF (assets step)
#   FILM_CACHE   the film venv and Kokoro model from theme/film/setup.sh (default <repo>/.cache/film)
#   PYTHON       default $FILM_CACHE/venv/bin/python
#   NODE_PATH    where require('playwright') resolves (default: npm root -g)
# Exit status: the first failing command's.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../../.." && pwd)
cd "$HERE"
FILM_CACHE=${FILM_CACHE:-$REPO/.cache/film}
PYTHON=${PYTHON:-$FILM_CACHE/venv/bin/python}
export FILM_CACHE KOKORO_MODEL_DIR="${KOKORO_MODEL_DIR:-$FILM_CACHE/models}"
FRAMES=2290
N=lean4human-make-history
# The site renderer behind the end-card logo (web/src/observatoryGl.ts), as on lean4human dev.
LOGO_REF=f1db8e10f33a453f6a3a8b5c67da8995e96e3621
# Goldbach to Euler, 7 June 1742, as printed in Fuss, Correspondance mathématique et physique (1843),
# p. 127; scan from the Euler Archive.
LETTER_URL=http://eulerarchive.maa.org//correspondence/letters/OO0765.pdf
LETTER_SHA256=f95094065997869a0b1c249f3355558f8403772ee1729808cbd60bc0ce6a2c2c

im() { if command -v magick >/dev/null 2>&1; then magick "$@"; else convert "$@"; fi; }

assets() {
  mkdir -p out tex
  node tools/fonts.mjs fonts.js
  : "${LEAN4HUMAN:?set LEAN4HUMAN to a lean4human checkout}"
  rm -rf out/l4h && mkdir -p out/l4h
  git -C "$LEAN4HUMAN" archive "$LOGO_REF" web/src/observatoryGl.ts web/src/mathModels.ts | tar -x -C out/l4h
  printf "import { createGlObservatory } from './l4h/web/src/observatoryGl'\n;(window as any).L4H = { createGlObservatory }\n" > out/logo-entry.ts
  ./node_modules/.bin/esbuild out/logo-entry.ts --bundle --format=iife --target=es2022 --outfile=logo.js --log-level=warning
  if [ ! -f out/OO0765.pdf ]; then curl -fsSL -m 120 -o out/OO0765.pdf "$LETTER_URL"; fi
  echo "$LETTER_SHA256  out/OO0765.pdf" | shasum -a 256 -c -
  pdftoppm -r 600 -f 2 -l 2 -png out/OO0765.pdf out/letter
  im out/letter-2.png -crop 3200x5084+3560+0 +repage -colorspace Gray out/p127.png
  im out/p127.png -level 0%,100% +level-colors "#241b12","#dccaa4" \
    \( -size 3200x5084 xc:gray50 -seed 1742 +noise Gaussian -blur 0x1.2 -colorspace Gray \) \
    -compose softlight -composite -quality 90 tex/page.jpg
  node tools/prepare.mjs
}

bundle() { ./node_modules/.bin/esbuild src/main.js --bundle --format=iife --outfile=bundle.js --log-level=warning; }

tts() { "$PYTHON" tools/tts.py; }

score() {
  # theme/film loads a film from books/<slug>/films/<name>, so the score runs in a throwaway book under out/.
  W=out/score-book; F=$W/films/make-history
  rm -rf "$W" && mkdir -p "$F/out"
  printf '[book]\ntitle = "Make History score"\n' > "$W/book.toml"
  cp audio/film.json script.json "$F/"
  cp timeline.json "$F/out/timeline.json"
  cp vo/narration.wav "$F/out/narration.wav"
  "$PYTHON" "$REPO/theme/film/music.py" "$F"
  "$PYTHON" tools/epic.py "$F/out/music_bed.wav"
  FILM_OUTPUTS=narrated_720p "$PYTHON" "$REPO/theme/film/mix.py" "$F"
  cp "$F/out/mix_voice.wav" out/mix_voice.wav
}

capture() { NODE_PATH=${NODE_PATH:-$(npm root -g)} node tools/capture.js "$@"; }

stills() { mkdir -p out/stills; capture stills out/stills "$@"; }

render() {
  mkdir -p out
  a=$((FRAMES / 3)); b=$((2 * FRAMES / 3))
  capture video out/segA.mp4 0 $a > out/segA.log 2>&1 & A=$!
  capture video out/segB.mp4 $a $b > out/segB.log 2>&1 & B=$!
  capture video out/segC.mp4 $b $FRAMES > out/segC.log 2>&1 & C=$!
  ea=0; eb=0; ec=0
  wait $A || ea=$?; wait $B || eb=$?; wait $C || ec=$?
  echo "render: exit A=$ea B=$eb C=$ec"
  [ $ea -eq 0 ] && [ $eb -eq 0 ] && [ $ec -eq 0 ]
}

finish() {
  cd out
  printf "file segA.mp4\nfile segB.mp4\nfile segC.mp4\n" > list.txt
  ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i list.txt -c copy video_raw.mp4
  ffmpeg -hide_banner -loglevel error -y -i video_raw.mp4 -i mix_voice.wav -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -movflags +faststart -t 76.3 $N-1080p.mp4
  ffmpeg -hide_banner -loglevel error -y -i $N-1080p.mp4 -vf scale=1280:720:flags=lanczos \
    -c:v libx264 -preset slow -crf 21 -c:a aac -b:a 160k -movflags +faststart $N-720p.mp4
  # short cut: from the 1742 letter through the kernel, then the call and the end card
  i=0; fc=""; cat=""
  for s in 7.3:40.75 57.15:76.3; do
    a=${s%:*}; b=${s#*:}; d=$(echo "$b - $a" | bc)
    fc="$fc[0:v]trim=$a:$b,setpts=PTS-STARTPTS[v$i];[0:a]atrim=$a:$b,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=$(echo "$d - 0.08" | bc):d=0.08[a$i];"
    cat="$cat[v$i][a$i]"; i=$((i + 1))
  done
  ffmpeg -hide_banner -loglevel error -y -i $N-1080p.mp4 -filter_complex "${fc}${cat}concat=n=$i:v=1:a=1[v][a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $N-short-1080p.mp4
  for f in $N-1080p.mp4 $N-short-1080p.mp4 $N-720p.mp4; do
    echo "$f $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f)"
    ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
  done
}

step=${1:-}
[ $# -gt 0 ] && shift
case "$step" in
  setup) npm ci ;;
  assets) assets ;;
  bundle) bundle ;;
  tts) tts ;;
  score) score ;;
  stills) stills "$@" ;;
  render) render ;;
  finish) finish ;;
  all) assets; bundle; tts; score; render; finish ;;
  *) sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2 ;;
esac
