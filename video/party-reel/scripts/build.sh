#!/usr/bin/env bash
# footage/ -> out/party-reel.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p public/fonts out work
cp node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2 public/fonts/
bash scripts/stabilise.sh
python3 scripts/prep_clips.py
python3 scripts/mix_audio.py
npx remotion render src/index.ts PartyReel out/party-reel.mp4 --codec=h264 --crf=17 --pixel-format=yuv420p --audio-codec=aac --audio-bitrate=256k --concurrency=4 --log=error
# delivery copies: HD for Instagram / YouTube Shorts, small one for WhatsApp
enc() { ffmpeg -v error -y -i out/party-reel.mp4 -c:v libx264 -preset medium -b:v "$1" -maxrate "$2" -bufsize "$3" -pix_fmt yuv420p -c:a aac -b:a "$4" -movflags +faststart "$5"; }
enc 7M 10M 14M 192k out/Party_Reel_HD.mp4 & enc 2900k 4500k 6M 128k out/Party_Reel_WhatsApp.mp4 & wait
