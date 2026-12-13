set -e
blender -b preview/Layout.blend --python-exit-code 1 -P production/refit.py > preview/refit.log 2>&1
ffmpeg -v error -y -framerate 4 -pattern_type glob -i 'preview/p_*.jpg' -vf "fps=24,format=yuv420p" -c:v libx264 -crf 15 preview/HeavenlyCourt_Blocking.mp4
ffmpeg -v error -y -framerate 4 -pattern_type glob -i 'preview/p_*.jpg' -vf "select='eq(n,0)+eq(n,10)+eq(n,19)+eq(n,20)+eq(n,32)+eq(n,43)+eq(n,44)+eq(n,52)+eq(n,59)+eq(n,60)+eq(n,74)+eq(n,87)+eq(n,88)+eq(n,104)+eq(n,119)',tile=3x5" -frames:v 1 -q:v 2 preview/check.jpg
