"""Validate the full zstd streams, not just their Blender signatures."""
import json, hashlib, subprocess
from pathlib import Path
b=Path(__file__).resolve().parents[1]
results={}
for p in sorted(b.glob('云阙_渡愿_R*.blend')):
    name=p.stem.split('_')[-1]
    data=json.loads((b/f'log/{name}.json').read_text())
    with p.open('rb')as f:
        assert f.read(4)==bytes.fromhex('28b52ffd')
        f.seek(0)
        assert hashlib.file_digest(f,'sha256').hexdigest()==data['sha256']
    with subprocess.Popen(['zstd','-dcq',str(p)],stdout=subprocess.PIPE) as proc:
        header=proc.stdout.read(17)
        assert header.startswith(b'BLENDER') and header.endswith(b'0503')
        size=len(header)
        while buf:=proc.stdout.read(2**20):size+=len(buf)
        assert proc.wait()==0
    results[name]=dict(filename=p.name,sha256=data['sha256'],packed_size=p.stat().st_size,
                       expanded_size=size,header=header.decode('ascii'))
    print(name,header,size,flush=True)
assert results
(b/'log/binaries.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
