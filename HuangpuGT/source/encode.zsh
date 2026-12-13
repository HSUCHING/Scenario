#!/bin/zsh
set -eu
cd "${0:a:h:h}"
mkdir -p review
python3 - <<'PY'
from pathlib import Path
from PIL import Image
import hashlib
root=Path('film/frames')
seen=set()
for i in range(1800):
 p=root/f'gt{i:04}.jpg'
 data=p.read_bytes()
 with Image.open(p) as im:
    assert im.size==(2560,1440),p
 assert data.endswith(b'\xff\xd9'),p
 seen.add(hashlib.sha256(data).digest())
print(len(seen),'distinct images of 1800')
assert len(seen)==1800
PY
python3 source/mix.py
ffmpeg -hide_banner -loglevel warning -nostdin -stats_period 5 -stats -xerror -framerate 60 -start_number 0 -i film/frames/gt%04d.jpg -i film/HuangpuGT.wav -map 0:v:0 -map 1:a:0 -vf "scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p,eq=saturation=1.058:gamma=1.033:contrast=1.014,fade=t=out:st=29.63:d=0.37" -c:v libx264 -preset veryfast -crf 15 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a aac -b:a 256k -ar 48000 -metadata title='Huangpu GT  |  浦江昼行' -n HuangpuGT_1440p60.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration,channels,sample_rate,pix_fmt:format=size,duration -of json HuangpuGT_1440p60.mp4 > review/video.json
cat review/video.json
