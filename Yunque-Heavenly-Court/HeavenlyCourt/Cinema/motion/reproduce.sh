#!/usr/bin/env bash
# Requires Linux, libembree-dev 4, g++, FFmpeg, and the bpy 5.3.1 Python environment.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cache=$(mktemp -d)
echo "Working directory $cache"
output=$(realpath -m "${1:-$cache/flight.mp4}")
if test -e "$output"; then echo 'Use a new output location' >&2; exit 1; fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
cd "$cache"
for task in bake trace lens; do
    g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp "$here/$task.cpp" -l:libembree4.so.4 -o "$task"
done
python "$here/export.py" "$cache"
python "$here/wing_cache.py" "$here/云阙_飞鹤运镜.blend" "$cache"
./bake
./trace 896 504 4 plates {1..720}
bash "$here/encode.sh" "$output"
ffmpeg -v error -xerror -i "$output" -f null -
echo "$output"
