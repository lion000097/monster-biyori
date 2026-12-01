import base64
import hashlib
import json
from pathlib import Path
import runpy
import struct
import sys
import zipfile
import zlib

from build import OLD, VERSION

repo, out, prior, report = map(Path, sys.argv[1:])
dest = out / 'releases' / VERSION
previous = zipfile.ZipFile(prior)
previous_bytes = prior.read_bytes()
dec = base64.b64decode
sha = lambda data: hashlib.sha256(data).hexdigest()
parent = json.loads((repo/'releases'/OLD/'checked.json').read_text())
assert sha(previous_bytes) == parent['zip_sha256']
rows, central = json.loads(zlib.decompress(Path(__file__).with_name('layout.z').read_bytes()))
bank = f'town-unlocks-{VERSION}.js'
zipname = f'monster-biyori-{VERSION}.zip'
path = dest / zipname
with path.open('wb') as stream:
    for name, header, packed, expected in rows:
        if packed is not None:
            payload = dec(packed)
        else:
            if name in ('game.html', bank):
                data = (dest / ('launcher-game.html' if name == 'game.html' else bank)).read_bytes()
            else:
                info = previous.getinfo(name)
                a,b = struct.unpack_from('<HH', previous_bytes, info.header_offset+26)
                start = info.header_offset + 30 + a + b
                payload = previous_bytes[start:start+info.compress_size]
                if sha(payload) == expected:
                    stream.write(dec(header) + payload)
                    continue
                data = previous.read(name)
            for level in (9,6,1,2,3,4,5,7,8,0):
                compressor = zlib.compressobj(level,zlib.DEFLATED,-15)
                payload = compressor.compress(data) + compressor.flush()
                if sha(payload) == expected:
                    break
            else:
                payload = data
        assert sha(payload)==expected, name
        stream.write(dec(header) + payload)
    stream.write(dec(central))
expected_zip = '0ea9213561e35b3a2e489a3bbdc494d3810e7f53bf480a95df02f27941d77baf'
assert sha(path.read_bytes()) == expected_zip
with zipfile.ZipFile(path) as archive:
    for name in ('CHANGELOG.md','TESTING.md','PROGRESS.md'):
        (dest/name).write_bytes(archive.read(name))
# Reuse the published archive rotation rules.
scope = {'OLD': OLD, 'VERSION': VERSION, 're': __import__('re'), 'json': json}
import ast
source = (repo/'work/monster-cutouts-12654/package.py').read_text()
fn = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name=='update_archive')
exec(ast.get_source_segment(source,fn),scope)
scope['update_archive'](repo,out,path.stat().st_size)
checked = json.loads(report.read_text())
checked.update(zip_name=zipname,zip_sha256=expected_zip,zip_bytes=path.stat().st_size,zip_entries=len(rows),full_zip_crc_passes=1)
(dest/'checked.json').write_text(json.dumps(checked,indent=2)+'\n')
(dest/'SHA256SUMS').write_text(''.join(f'{sha((dest/n).read_bytes())}  {n}\n' for n in (zipname,'game.html','launcher-game.html',bank)))
