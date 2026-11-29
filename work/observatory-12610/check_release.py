"""Compare the release with the exact browser and launcher inputs that passed local QA."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
def digest(data): return sha256(data).hexdigest()
def catalog(archive):
    out=sha256()
    for name in sorted(archive.namelist()):
        out.update(name.encode('utf-8')+b'\0'+sha256(archive.read(name)).digest())
    return out.hexdigest()
def inspect(stage):
    rel=stage/'releases/1.26.10'
    with ZipFile(rel/'monster-biyori-1.26.10.zip') as z:
        assert not z.testzip() and len(z.namelist())==len(set(z.namelist()))
        for file in rel.glob('*.js'):assert file.read_bytes()==z.read(file.name),file.name
        assert z.read('game.html')==(rel/'launcher-game.html').read_bytes()
        return {'browser_sha256':digest((stage/'game.html').read_bytes()),'launcher_sha256':digest(z.read('game.html')),
          'launcher_bytes':len(z.read('game.html')),'zip_entries':len(z.namelist()),'zip_contents_sha256':catalog(z),
          'bank_sha256':digest(z.read('town-facilities-1.26.10.js'))}
if __name__=='__main__':
    root=Path(sys.argv[1]);actual=inspect(root)
    expected=json.loads((HERE/'validation.json').read_text())
    assert all(actual[k]==expected[k] for k in actual),(expected,actual)
    assert actual['launcher_bytes']<=4194304
    print('Verified the approved 1.26.10 games, native art bank, and every ZIP entry.')
