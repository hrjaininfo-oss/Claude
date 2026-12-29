#!/usr/bin/env bash
# Builds the placeholder campaign film from the stills in public/media.
# Replace public/video/campaign.{mp4,webm} with real footage when it exists.
set -euo pipefail
cd "$(dirname "$0")/.."
out=public/video; mkdir -p "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
fps=25; secs=4; n=$((fps * secs))
shot() { # name, zoom expression, x, y
  ffmpeg -loglevel error -y -loop 1 -framerate $fps -t $secs -i "public/media/$1.jpg" \
    -vf "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z='$2':x='$3':y='$4':d=1:s=1280x720:fps=$fps,setsar=1" \
    -frames:v $n -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p "$tmp/$1.mp4"
}
cx='iw/2-(iw/zoom/2)'; cy='ih/2-(ih/zoom/2)'
shot hall-coat    "1.02+0.12*on/$n" "(iw-iw/zoom)*(0.35+0.4*on/$n)" "$cy" &
shot cloth        "1.25"            "(iw-iw/zoom)*on/$n" "(ih-ih/zoom)*(1-on/$n)" &
shot signature    "1.18-0.14*on/$n" "(iw-iw/zoom)*0.7" "$cy" &
shot hall-gown    "1.02+0.16*on/$n" "(iw-iw/zoom)*0.8" "$cy" &
wait
shot atelier      "1.2"             "(iw-iw/zoom)*(1-on/$n)" "$cy" &
shot hall-overcoat "1.2-0.16*on/$n" "(iw-iw/zoom)*0.85" "$cy" &
wait
d=0.8; step=$(echo "$secs-$d" | bc)
args=(); for s in hall-coat cloth signature hall-gown atelier hall-overcoat hall-coat; do args+=(-i "$tmp/$s.mp4"); done
fc=""; prev="[0:v]"
for i in 1 2 3 4 5 6; do fc+="${prev}[$i:v]xfade=transition=fade:duration=$d:offset=$(echo "$step*$i" | bc)[v$i];"; prev="[v$i]"; done
# Start inside the first shot and end as it returns, so the loop has no visible seam
fc+="[v6]trim=start=$d:end=$(echo "$step*6+$d" | bc),setpts=PTS-STARTPTS,noise=alls=5:allf=t[v]"
ffmpeg -loglevel error -y "${args[@]}" -filter_complex "$fc" -map "[v]" -an -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart "$out/campaign.mp4"
ffmpeg -loglevel error -y -i "$out/campaign.mp4" -an -c:v libvpx-vp9 -crf 38 -b:v 0 -row-mt 1 -cpu-used 4 "$out/campaign.webm"
ls -lh "$out"
