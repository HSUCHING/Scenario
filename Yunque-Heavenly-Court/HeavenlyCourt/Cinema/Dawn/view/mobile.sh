#!/usr/bin/env bash
# Encode the same timeline for phones, plus an inline sample for clients without MP4 players.
set -euo pipefail
cd "$(dirname "$0")/.."
r=$1
[[ "$r" =~ ^(13|14|15)$ ]]
ffmpeg -n -nostdin -v error -i yunque-r${r}.mp4 -map 0:v:0 -map 0:a:0 \
  -vf "scale=640:360:flags=lanczos,format=yuv420p" -c:v libx264 -profile:v baseline -level 3.0 \
  -crf 21 -maxrate 1600k -bufsize 2400k -threads 3 -preset medium -g 48 \
  -force_key_frames 5,11,15,22 -c:a aac -b:a 96k -ar 48000 -ac 2 -movflags +faststart \
  -metadata title="云阙 · 晓霁 R${r} | 五镜三维预演 · 轻量版" yunque-r${r}-mobile.mp4

ffmpeg -n -nostdin -v error -i yunque-r${r}.mp4 -an -filter_complex_threads 2 \
  -filter_complex "[0:v]select='between(n,158,205)+between(n,378,425)+between(n,577,624)',setpts=N/24/TB,fps=12,scale=384:216:flags=lanczos,split[aa][bb];[aa]palettegen=max_colors=220[palette];[bb][palette]paletteuse=dither=bayer:bayer_scale=3" \
  -loop 0 yunque-r${r}-sample.gif
