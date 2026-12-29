#!/bin/bash
# tools/encode.sh            -> out/The_Last_Phone_Call_Part_<n>.mp4 and the joined film (needs out/frames and out/work/mix_<n>.wav)
set -e; cd "$(dirname "$0")/.."; N="The_Last_Phone_Call"; mkdir -p out
for p in ${@:-1 2 3}; do
  want=$(python3 -c "import json;print(round([q for q in json.load(open('production/timeline.json')) if q['id']==$p][0]['dur']*24))"); have=$(ls out/frames/p$p/*.jpg | wc -l)
  [ "$want" = "$have" ] || { echo "part $p: $have of $want frames"; exit 1; }
  ffmpeg -y -loglevel error -framerate 24 -i out/frames/p$p/%05d.jpg -i out/work/mix_$p.wav -c:v libx264 -preset slow -crf 20 -maxrate 6M -bufsize 12M -tune film -profile:v high -pix_fmt yuv420p -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 48 -c:a aac -b:a 224k -ar 48000 -shortest -movflags +faststart -metadata title="The Last Phone Call - Part $p" out/${N}_Part_$p.mp4
  ffmpeg -y -loglevel error -i out/work/mix_$p.wav -c:a aac -b:a 160k assets/mix_$p.m4a; ls -la out/${N}_Part_$p.mp4
done
if [ -f out/${N}_Part_1.mp4 ] && [ -f out/${N}_Part_2.mp4 ] && [ -f out/${N}_Part_3.mp4 ]; then
  for p in 1 2 3; do echo "file '$PWD/out/${N}_Part_$p.mp4'"; done > out/work/list.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i out/work/list.txt -c copy -movflags +faststart out/${N}_Full_Film.mp4; ls -la out/${N}_Full_Film.mp4; fi
