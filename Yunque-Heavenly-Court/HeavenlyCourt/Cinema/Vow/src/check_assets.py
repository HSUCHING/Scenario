"""Verify upstream character data independently of the main sha256sum manifest."""
import hashlib,json
from pathlib import Path
d=Path(__file__).resolve().parents[1]/'assets'
index=json.loads((d/'source.json').read_text())
paths=set()
for row in index['files']:
    p=d/row['file']
    assert p.is_file() and p not in paths and p.parent==d
    with p.open('rb')as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256'],p
    paths.add(p)
assert set(d.iterdir())-paths=={d/'source.json'}
print(len(paths),'character source files verified')
