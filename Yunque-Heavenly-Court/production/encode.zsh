#!/bin/zsh
set -eu
cd "${0:a:h:h}"
python3 - <<'PY'
from pathlib import Path
import struct
files=list(Path('frames').glob('Pass_*.png'))
assert len(files)==720,len(files)
for i in range(1,721):
    p=Path('frames/Pass_%04d.png'%i)
    with p.open('rb')as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n',i
        f.seek(16);assert struct.unpack('>II',f.read(8))==(1920,1080),i
        f.seek(-8,2);assert f.read(4)==b'IEND',i
PY
ffmpeg -nostdin -hide_banner -loglevel warning -xerror -framerate 24 -start_number 1 -i frames/Pass_%04d.png -i production/山风与钟声.wav \
 -map 0:v:0 -map 1:a:0 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
 -c:v libx264 -preset slow -crf 15 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
 -movflags +faststart -c:a aac -b:a 256k -ar 48000 -metadata title='栖云寺 · 雪后' -n Snowbound_1080p24.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration,channels,sample_rate,pix_fmt:format=size,duration -of json Snowbound_1080p24.mp4 > review/film.json
ffmpeg -v error -xerror -i Snowbound_1080p24.mp4 -vf "select='eq(n,0)+eq(n,55)+eq(n,106)+eq(n,167)+eq(n,168)+eq(n,233)+eq(n,300)+eq(n,359)+eq(n,360)+eq(n,411)+eq(n,455)+eq(n,503)+eq(n,504)+eq(n,566)+eq(n,640)+eq(n,719)',scale=448:252,tile=4x4" -frames:v 1 -q:v 1 review/final-check.jpg
cat review/film.json
