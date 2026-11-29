"""Compare a release artifact to the browser-tested local build."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
checks=json.loads((here/'validation.json').read_text())
for name,expected in checks['release_files'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
repo=Path.cwd()
codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
rel=root/'releases/1.26.3'
restored=codec['unpack_launcher']((rel/'launcher-game.html').read_text())
assert hashlib.sha256(restored.encode()).hexdigest()==checks['restored_launcher_sha256']
index=json.loads((here/'approved/index.json').read_text())
assert len(index['facilities'])==10
for t,meta in index['facilities'].items():
    f=here/'approved'/meta['source']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['sha256']
    with ZipFile(f) as z:assert z.testzip() is None
with ZipFile(rel/'monster-biyori-1.26.3.zip') as z:
    for p in rel.glob('*.js'):
        assert z.read(p.name)==p.read_bytes(),p.name
print('Game and restored launcher match the tested programs. All ten approved archives and local art banks verified.')
