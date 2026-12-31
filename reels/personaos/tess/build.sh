#!/usr/bin/env bash
# ./build.sh one-hire | mo-is-the-o     builds the Tesseract project (out/<film>.tsrct, opens in the app) and exports <film>.mp4 at 24 fps
set -e; cd "$(dirname "$0")"; export PATH="$PATH:$HOME/.local/share/Tesseract/bin"
NODE_PATH=$(npm root -g); export NODE_PATH; [ -f assets/cursor.png ] || node icons.mjs
python3 "${1//-/_}.py"
tsrct export --project "out/$1.tsrct" --fps 24 --audio-bitrate 256 --output "$1.mp4" --encoder-backend external-ffmpeg-command --ffmpeg-path "$(command -v ffmpeg)"
