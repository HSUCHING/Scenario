"""Scatter plane trees along the outside of the elevated road, with OSM exclusion zones."""
from pathlib import Path
import json
import random
import shapely as geo

root=Path(__file__).resolve().parents[1]
db=json.loads((root/'game/yanan.json').read_text())
footprints=[geo.Polygon(b['p']).buffer(3.8) for b in db['buildings']]
for r in db['roads']:
    if not r['tunnel']:
        lanes=r['lanes'] or (1 if r['type'].endswith('_link') else 2)
        footprints.append(geo.LineString(r['p']).buffer(lanes*1.65+1.7))
overlap=geo.STRtree(footprints)
rng=random.Random(580)
trees=[]
for road in ('west','east'):
    points=db[road]
    for j in range(2,len(points)-2,3):
        x,z=points[j]
        dx,dz=points[j+1][0]-points[j-1][0],points[j+1][1]-points[j-1][1]
        for row in [0,1,2]:
            if row and rng.random()<.42: continue
            a=rng.uniform(18,21)+row*13.5
            b=rng.uniform(-2,2)+row%2*5.5
            xx=round(x+(-a*dz+b*dx)/8,2)
            zz=round(z+(a*dx+b*dz)/8,2)
            if len(overlap.query(geo.Point(xx,zz),predicate='intersects')):continue
            scale=round(rng.uniform(.38,.63),3)
            trees.append([xx,zz,scale,round(rng.uniform(0,6.283),3)])
print(len(trees),'decorative trees')
(root/'game/avenues.json').write_text(json.dumps(trees,separators=(',',':'))+'\n')
