#!/usr/bin/env bash
# Denoise + stabilise every phone clip once (pans are kept, hand-shake is removed).
# Reel_2 is already steady; its burnt-in captions are cropped off here instead.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p work
one() { local n=$1
  [ -f "work/$n.mp4" ] && return 0
  local dn="fps=30,hqdn3d=1.5:1.2:4:3"
  ffmpeg -v error -y -threads 2 -i "footage/$n.mp4" -an -vf "$dn,vidstabdetect=shakiness=5:accuracy=12:result=work/$n.trf" -f null -
  ffmpeg -v error -y -threads 2 -i "footage/$n.mp4" -an -vf "$dn,vidstabtransform=input=work/$n.trf:smoothing=14:maxshift=28:maxangle=0.03:optzoom=0:zoom=9:crop=keep:interpol=bicubic" \
    -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p "work/$n.tmp.mp4"
  mv "work/$n.tmp.mp4" "work/$n.mp4"; }
for n in IMG_8505 IMG_8509 IMG_8511 IMG_8514 IMG_8520 IMG_8521; do one $n & done
( [ -f work/Reel_2.mp4 ] || { ffmpeg -v error -y -i footage/Reel_2_Party_Moments.mov -an -vf "fps=30,crop=800:1422:140:238" -c:v libx264 -preset veryfast -crf 10 work/Reel_2.tmp.mp4 && mv work/Reel_2.tmp.mp4 work/Reel_2.mp4; } ) &
wait; ls -la work/*.mp4
