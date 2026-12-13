"""Combine the compressed scene and viewer in a single offline page."""
import json,sys,base64,zlib,subprocess
from pathlib import Path
source=Path(sys.argv[1])
target=Path(sys.argv[2])
if target.exists():raise FileExistsError(target)
data=source.read_text()
scene=json.loads(data)
assert len(scene['cameras'])==720 and len(scene['shots'])==5
for a in scene['actors']:
    m=scene['meshes'][a['mesh']]
    n=len(zlib.decompress(base64.b64decode(m['pos'])))//(2*m['size'])
    assert n>0 and a['start']+len(a['frames'])-1<=720
    for k in a['frames']:
        assert len(k)>=16 and len(k)%2==0 and all(0<idx<n for idx in k[16::2])
for shot,count in zip(scene['shots'],scene['stats']):
    buf=zlib.decompress(base64.b64decode(shot))
    ptr=tot=0
    while ptr<len(buf):
        size=int.from_bytes(buf[ptr:ptr+4],'little')
        assert size>0
        ptr+=28+22*size;tot+=size
    assert tot==count and ptr==len(buf)
assert '</script' not in data.lower()
template=Path(__file__).with_name('tour.html').read_text()
track=Path(__file__).resolve().parents[4]/'production/山风与钟声.wav'
audio=subprocess.check_output(['ffmpeg','-v','error','-i',str(track),'-codec:a','libmp3lame','-b:a','160k','-f','mp3','pipe:1'])
template=template.replace('RVER','R'+str(scene['rev'])).replace('/*SCORE*/',base64.b64encode(audio).decode())
target.write_text(template.replace('/*DATA*/null',data))
print('R',scene['rev'],'actors',len(scene['actors']),'triangles',scene['stats'],'bytes',target.stat().st_size)
