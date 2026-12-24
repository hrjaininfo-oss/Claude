#!/bin/bash
# Full rebuild: voices -> timeline -> soundtrack -> animation -> final film.  Needs KOKORO_DIR (see README).
set -e; cd "$(dirname "$0")"
[ -n "$SKIP_VOICES" ] || python3 voices.py
python3 timeline.py; python3 audio.py; [ -n "$SKIP_RENDER" ] || node render.js
python3 -c "import json;print('\n'.join(f\"file 'shots/{s['id']}.mp4'\" for s in json.load(open('timeline.json'))))" > build/list.txt
# video: light film grain; audio: loudness-normalised to -16 LUFS, true peak -1.5 dB
L=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=14:print_format=json -f null - 2>&1 | python3 -c "import sys,re,json;j=json.loads(re.findall(r'\{[^{}]*\}',sys.stdin.read())[-1]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
if [ -n "$AUDIO_ONLY" ]; then  # new soundtrack on the existing picture
  ffmpeg -y -loglevel error -i the_haunted_house.mp4 -i build/mix.wav -map 0:v -map 1:a -map 0:s -c copy -af "loudnorm=I=-16:TP=-1.5:LRA=14:$L,aresample=48000" -c:a aac -b:a 224k \
    -metadata:s:a:0 language=hin -movflags +faststart build/new.mp4 && mv build/new.mp4 the_haunted_house.mp4; exit; fi
ffmpeg -y -loglevel error -f concat -safe 0 -i build/list.txt -i build/mix.wav -i subtitles_hi.srt -i subtitles_en.srt \
  -map 0:v -map 1:a -map 2 -map 3 -vf "eq=gamma=1.1:saturation=1.05,noise=c0s=2:c0f=t" -c:v libx264 -preset fast -crf 22 -maxrate 3M -bufsize 9M -pix_fmt yuv420p -r 24 \
  -af "loudnorm=I=-16:TP=-1.5:LRA=14:$L,aresample=48000" -c:a aac -b:a 224k -c:s mov_text -metadata:s:a:0 language=hin -metadata:s:s:0 language=hin -metadata:s:s:1 language=eng \
  -disposition:s:0 0 -disposition:s:1 0 -metadata title="THE HAUNTED HOUSE" -movflags +faststart the_haunted_house.mp4
