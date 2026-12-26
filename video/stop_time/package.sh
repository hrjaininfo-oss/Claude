#!/bin/bash
# Mux picture, sound and subtitles into build/master.mp4, then make the delivery MP4 (two-pass, under 100 MB).
set -e; cd "$(dirname "$0")"
${PYTHON:-python3} - <<'P'
import json
from stoptime.script import LINES
v = json.load(open("build/voice/visemes.json")); f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
open("subtitles_en.srt", "w").write("\n".join(f"{i}\n{f(t)} --> {f(t + v[k]['dur'] + .5)}\n{en}\n" for i, (k, t, _, _, en) in enumerate(LINES, 1)))
P
ffmpeg -y -loglevel error -i build/picture.mp4 -i build/mix.wav -i subtitles_en.srt -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:a:0 language=hin -metadata title="The Boy Who Could Stop Time" -movflags +faststart -t 120 build/master.mp4
X="-c:v libx264 -preset medium -b:v 5700k -passlogfile build/x264"
ffmpeg -y -loglevel error -i build/master.mp4 -map 0:v $X -pass 1 -f null -
ffmpeg -y -loglevel error -i build/master.mp4 -map 0 $X -pass 2 -c:a copy -c:s copy -movflags +faststart the_boy_who_could_stop_time.mp4
