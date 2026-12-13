"""Decode TreeGen Studio's PTT1 interchange. Run with system python3."""
from pathlib import Path
import zlib,struct,json,numpy as np
from PIL import Image
art=Path(__file__).resolve().parents[1]/'art'
for path in sorted(art.glob('lane*.ptt')):
 with path.open('rb') as f:
    assert f.read(4)==b'PTT1'
    r=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
    d=zlib.decompress(f.read());off=0
    for p in r['parts']:
      n=p['n'];name=path.stem+p['name']
      def get(k,w,t='<f'):
        global off
        v=np.frombuffer(d,t,k*w,off).reshape(-1,w);off+=v.nbytes
        return v
      xyz,nrm,col,uv,tri=get(n,3),get(n,3),get(n,3),get(n,2),get(p['i']//3,3,'<I')
      for i,(w,h) in enumerate(p['maps']):
        data=get(w*h,4,'B')
        if i==0: Image.frombytes('RGBA',(w,h),data.tobytes()).save(art/(name+'.png'))
      np.savez(art/(name+'.npz'),v=xyz[:,[0,2,1]]*[1,-1,1],t=tri,uv=uv*[1,-1]+[0,1],col=col)
      print(name,len(tri),'triangles')
    assert off==len(d)
