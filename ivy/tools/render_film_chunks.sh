#!/usr/bin/env bash
# Render the film in three chunks (a restart only costs the chunk in flight), then join them without re-encoding.
#   tools/render_film_chunks.sh [--workers 4] [--crf 20]
set -euo pipefail
cd "$(dirname "$0")/.."
DUR=$(node -e "const c=require('./film/cues.json'); console.log(c.duration)")
EDGES=(0 15 30 "$DUR")
: > build/film-parts.txt
for i in 0 1 2; do
  part="build/film-part$i.mp4"
  if [ ! -s "$part" ] || ! ffprobe -v error "$part" >/dev/null 2>&1; then
    node tools/render.mjs --page film/index.html --from "${EDGES[$i]}" --to "${EDGES[$((i+1))]}" --out "$part" "$@"
  fi
  echo "file '$(basename "$part")'" >> build/film-parts.txt
done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i build/film-parts.txt -c copy -movflags +faststart build/film-video.mp4
cp build/film-part2.mp4.events.json build/film-video.mp4.events.json
echo "joined: build/film-video.mp4"
