#!/usr/bin/env bash
# Five stills from the archive, original score and a 30-second edit.
# No Blender invocation. Requires FFmpeg with drawtext and libx264.
set -euo pipefail
cd "$(dirname "$0")"
output=${1:-云阙_霁光_静帧审片.mp4}
font=${FONT:-/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc}
test -r "$font"
if test -e "$output"; then printf 'File exists: %s\n' "$output" >&2; exit 1; fi

# Pan a rectangular window within the still at subpixel precision. The two
# corner positions below are left, top, crop fraction for each endpoint.
window() {
    local last=$1 t x y w
    t="(on/$last-0.46*sin(2*PI*on/$last)/(2*PI))"
    x="($2+($5-($2))*$t)"
    y="($3+($6-($3))*$t)"
    w="($4+($7-($4))*$t)"
    printf 'perspective=eval=frame:interpolation=cubic:sense=source:x0=%s:y0=%s:x1=%s+W*%s:y1=%s:x2=%s:y2=%s+H*%s:x3=%s+W*%s:y3=%s+H*%s' "$x" "$y" "$x" "$w" "$y" "$x" "$y" "$w" "$x" "$w" "$y" "$w"
}
start='scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,setsar=1,setpts=PTS-STARTPTS'
a=$(window 119 42 74 .892 51 9 .935)
b=$(window 143 104 85 .872 24 2 .976)
c=$(window 95 14 30 .906 96 34 .895)
d=$(window 167 5 51 .85 3 1 .996)
e=$(window 191 48 56 .919 0 0 1)
opacity="if(lt(t,0.6),0,if(lt(t,1.4),(t-0.6)/0.8,if(lt(t,3.35),1,max(0,(4.3-t)/0.95))))"
label="drawtext=fontfile=$font:fontcolor=0xffefd3:shadowcolor=black@0.70:shadowx=1:shadowy=2:alpha='$opacity'"
ffmpeg -nostdin -hide_banner -loglevel error -n -filter_complex_threads 4 \
  -loop 1 -framerate 24 -t 5 -i ../../../review/R4/F0064.png \
  -loop 1 -framerate 24 -t 6 -i ../../review/Court/F0192.png \
  -loop 1 -framerate 24 -t 4 -i ../../../review/R4/F0432.png \
  -loop 1 -framerate 24 -t 7 -i ../review/R3/F0432.png \
  -loop 1 -framerate 24 -t 8 -i ../review/R3/F0621.png \
  -i ../../../production/山风与钟声.wav \
  -filter_complex "
  [0:v]$start,$a,fade=t=in:s=0:n=17,$label:text='云  阙':fontsize=66:x=72:y=74,$label:text='霁 光    /    静 帧 审 片':fontsize=20:x=75:y=164[v0];
  [1:v]$start,$b[v1];
  [2:v]$start,$c[v2];
  [3:v]$start,$d[v3];
  [4:v]$start,$e,fade=t=out:s=164:n=27[v4];
  [v0][v1][v2][v3][v4]concat=n=5:v=1:a=0,format=yuv420p[edit]" \
  -map '[edit]' -map 5:a:0 -c:v libx264 -threads 4 -preset medium -crf 15 \
  -r 24 -fps_mode cfr -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart \
  -metadata title='云阙 · 霁光 | 五镜静帧审片' \
  -metadata comment='雪寺 R4、天宫初版、霁光 R3 静帧剪辑。非三维动画成片。' "$output"
