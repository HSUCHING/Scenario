"""Regression checks against the unmodified driver. Run with Python + NumPy."""
import hashlib, json, struct
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]

def load(path):
    raw=path.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,total,kind)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    size,kind=struct.unpack_from('<I4s',raw,20+n)
    assert kind==b'BIN\0' and len(raw)==28+n+size
    data=raw[28+n:]
    def view(i):
        v=doc['bufferViews'][i]
        at=v.get('byteOffset',0)
        return data[at:at+v['byteLength']]
    def positions(i):
        a=doc['accessors'][i]
        assert a['componentType']==5126 and a['type']=='VEC3'
        v=np.zeros((a['count'],3),dtype=np.float32)
        if 'bufferView' in a:
            assert not doc['bufferViews'][a['bufferView']].get('byteStride')
            v[:]=np.frombuffer(view(a['bufferView']),dtype='<f4',offset=a.get('byteOffset',0),
                               count=a['count']*3).reshape(-1,3)
        if 'sparse' in a:
            sparse=a['sparse']
            idx=sparse['indices']
            values=sparse['values']
            utype={5121:'u1',5123:'<u2',5125:'<u4'}[idx['componentType']]
            rows=np.frombuffer(view(idx['bufferView']),dtype=utype,
                               offset=idx.get('byteOffset',0),count=sparse['count'])
            v[rows]=np.frombuffer(view(values['bufferView']),dtype='<f4',
                                 offset=values.get('byteOffset',0),count=sparse['count']*3).reshape(-1,3)
        assert np.isfinite(v).all()
        return v
    images={i['name']:hashlib.sha256(view(i['bufferView'])).hexdigest() for i in doc['images']}
    nodes={v['name']:v for v in doc['nodes']}
    pieces={}
    for part in ('DriverHead','DriverArms','DriverBody'):
        mesh=doc['meshes'][nodes[part]['mesh']]
        keys=mesh.get('extras',{}).get('targetNames',[])
        expected={'DriverHead':['Blink'],'DriverArms':['SteerLeft','SteerRight'],'DriverBody':[]}
        assert keys==expected[part]
        for p in mesh['primitives']:
            name=doc['materials'][p['material']]['name']
            assert len(p.get('targets',[]))==len(keys)
            assert 'TEXCOORD_0' in p['attributes']
            pieces[part,name]=positions(p['attributes']['POSITION'])
            for action,delta in zip(keys,p.get('targets',[])):
                pieces[part,name,action]=positions(delta['POSITION'])
    if 'Brows' in nodes:
        assert [doc['nodes'][i]['name'] for i in nodes['DriverHead']['children']]==['Brows']
        strands=doc['meshes'][nodes['Brows']['mesh']]['primitives'][0]
        assert doc['accessors'][strands['indices']]['count']==430*4*6
        positions(strands['attributes']['POSITION'])
    return pieces,images,nodes

def check():
    old,tex,nodes=load(ROOT/'game/Driver.glb')
    new,after,newnodes=load(ROOT/'art/Portrait/Driver.glb')
    assert 'Brows' in newnodes
    for name in nodes:
        for key in ('translation','rotation','scale','matrix'):
            assert nodes[name].get(key)==newnodes[name].get(key)
    assert len(tex)==3
    expected={'driver_chestnut':tex['driver_chestnut']}
    for name in ('lian_skin','lian_iris'):
        expected[name]=hashlib.sha256((ROOT/'art/Portrait'/(name+'.png')).read_bytes()).hexdigest()
    assert after==expected,after

    assert old.keys()==new.keys()
    delta=0
    for key,v in old.items():
        part,mat=key[:2]
        assert v.shape==new[key].shape
        if part!='DriverHead' or mat.startswith(('Chestnut','Vermeil')):
            assert np.array_equal(v,new[key]),key
        elif mat.startswith('Porcelain') and len(key)==2:
            delta=np.linalg.norm(v-new[key],axis=1).max()*1000
    assert 2<delta<18,delta
    print('PASS embedded UV textures, hair, earrings, body, hands, steering and head hierarchy')
    print('PASS 430 brow strands, Blink, maximum facial vertex displacement %.2f mm'%delta)
if __name__=='__main__':
    check()
