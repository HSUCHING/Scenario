#!/usr/bin/env bash
# Run from the cache directory, after trace has written 720 RGB+Z buffers.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
output=${1:-"$here/云阙_飞鹤_三维动画预演.mp4"}
if test -e "$output"; then echo "Choose an unused file name" >&2; exit 1; fi
export OMP_NUM_THREADS=3
./lens 896 504 plates {1..720} | ffmpeg -v error -n -nostdin \
    -f rawvideo -pix_fmt rgb24 -s 896x504 -r 24 -i pipe:0 \
    -i "$here/../../../production/山风与钟声.wav" \
    -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
    -af 'afade=t=in:st=0:d=0.3,afade=t=out:st=29.1:d=0.9' \
    -map 0:v -map 1:a -c:v libx264 -crf 15 -preset medium -threads 3 \
    -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -c:a aac -b:a 224k -ar 48000 -ac 2 -movflags +faststart \
    -metadata title='云阙 · 飞鹤 | 三维动画预演' \
    -metadata comment='霁光 R3 / Blender 5.3.1 动画数据 / Embree 4 CPU 预演 / 24 fps' "$output"
