#!/usr/bin/env bash
# Builds both one-camera films (1080x1920, 30 fps with a 1/48 s shutter, voiceover and cues, no music):
#   ./build.sh            both       ./build.sh mo-is-the-o | one-hire      one of them
#   DRAFT=1 ./build.sh    half size, 8 samples a frame
#   JOBS=2 ./build.sh   two browsers at once
# needs node + playwright (Chromium), ffmpeg, python3 + numpy/scipy; on a machine without a GPU install mesa-vulkan-drivers (about ten times faster).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out
film() { local f=$1 dur=$2 v=out/$1.video.mp4
  if [ "${DRAFT:-0}" = 1 ]; then node render.mjs "$f.html" "$v" --n 8 --fps 30 --shutter .625 --scale .5 --jobs 2; else   # 4 s segments, named after the source they came from: an interrupted build picks up where it stopped
    local k s=0 list; k=$(cat "$f.js" "$f.html" kit.js stage.js render.mjs | sha1sum | cut -c1-8)-n${N:-18}-30; mkdir -p "out/$f-$k"; list=out/$f-$k/list.txt; : > "$list"
    while [ "$(python3 -c "print(int($s < $dur))")" = 1 ]; do local seg; seg=out/$f-$k/$(printf %02d $s).mp4
      [ -f "$seg.ok" ] || { node render.mjs "$f.html" "$seg" --n "${N:-18}" --most 64 --fps 30 --shutter .625 --from $s --to $((s + 4)) --jobs "${JOBS:-1}" && touch "$seg.ok"; }
      echo "file '$PWD/$seg'" >> "$list"; s=$((s + 4)); done
    ffmpeg -y -v error -f concat -safe 0 -i "$list" -c copy "$v"; cp "out/$f-$k/00.cues.json" "out/$f.video.cues.json"; fi
  python3 audio.py "out/$f.video.cues.json" "$dur" "out/$f"
  [ -n "${PICTURE:-}" ] && return 0   # picture and sound only; edit.py cuts them together in Tesseract
  local I G; I=$(ffmpeg -hide_banner -nostats -i "out/$f.wav" -af ebur128 -f null - 2>&1 | awk '/Integrated loudness:/{f=1} f&&/ I:/{print $2; exit}')
  G=$(python3 -c "print(round(-13.6 - ($I), 2))")
  ffmpeg -y -v error -i "$v" -i "out/$f.wav" -map 0:v -map 1:a -af "volume=${G}dB,alimiter=limit=0.83:level=false:attack=2:release=80:asc=1" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$([ "${DRAFT:-0}" = 1 ] && echo "out/$f.draft.mp4" || echo "$f.mp4")"; }
case "${1:-all}" in mo-is-the-o) film mo-is-the-o 27.6;; one-hire) film one-hire 32.3;; *) film mo-is-the-o 27.6; film one-hire 32.3;; esac
