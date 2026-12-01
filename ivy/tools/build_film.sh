#!/usr/bin/env bash
# The voice-led film, end to end: voice edit -> word times -> cues -> score -> picture (motion-blurred) -> mux -> stills.
#   tools/build_film.sh [--workers 4] [--crf 20]
# Needs: node 22+, python 3.10+ (numpy scipy soundfile pyloudnorm faster-whisper), ffmpeg, Chromium (playwright-core).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/vo film/stills

python3 tools/vo.py                 # build/vo/vo_edit.wav, regions.json
python3 tools/vo_words.py           # build/vo/words.json, film/vo.json (local Whisper, region by region)
node tools/film_cues.mjs > film/cues.json
python3 tools/score.py              # build/film_mix.wav (-14 LUFS)
node tools/render.mjs --page film/index.html --out build/film-video.mp4 "$@"
ffmpeg -hide_banner -loglevel error -y -i build/film-video.mp4 -i build/film_mix.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart film/final.mp4
cp build/film-video.mp4.events.json film/final.mp4.events.json
# a light copy for the site and for sharing
ffmpeg -hide_banner -loglevel error -y -i film/final.mp4 -c:v libx264 -preset slow -crf 23 -maxrate 7M -bufsize 14M \
  -x264-params aq-mode=3 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -movflags +faststart film/final-web.mp4
# stills: the hook, the bill, the hero tap, the end
for t in 1.0 6.6 33.4 44.6; do
  ffmpeg -hide_banner -loglevel error -y -ss "$t" -i film/final.mp4 -frames:v 1 -q:v 2 "film/stills/t$t.jpg"
done
echo "done: film/final.mp4"
