"""Package browser and launcher from the matching preceding release."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
from patch import HERE, OLD, NEW, BANK, patch, bank_bytes

def build(base, out, codec_path):
    release = out/'releases'/NEW
    release.mkdir(parents=True, exist_ok=True)
    old = json.loads((base/'latest.json').read_text())
    if old['version'] != OLD: raise ValueError('Base version changed.')
    source = (base/'game.html').read_bytes().decode()
    previous = (base/'launcher-game.html').read_bytes()
    if hashlib.sha256(previous).hexdigest() != old['sha256']: raise ValueError('Base launcher hash differs.')
    web = patch(source).encode()
    (out/'game.html').write_bytes(web)
    (release/'game.html').write_bytes(web)
    codec = runpy.run_path(str(codec_path))
    launcher = patch(codec['unpack_launcher'](previous.decode()), launcher=True)
    with tempfile.TemporaryDirectory() as tmp:
        decoded, small = (Path(tmp)/p for p in ('source.html','min.html'))
        decoded.write_bytes(launcher.encode())
        subprocess.run(['node',str(HERE/'compact.cjs'),str(decoded),str(small)],check=True)
        raw = small.read_bytes().decode()
    packed = codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    if codec['unpack_launcher'](packed)!=raw: raise ValueError('Launcher round trip failed.')
    compact = packed.encode()
    if len(compact)>4*1024*1024: raise ValueError(f'Launcher exceeds 4 MiB at {len(compact)} bytes.')
    (release/'launcher-game.html').write_bytes(compact)
    bank=bank_bytes()
    (release/BANK).write_bytes(bank)
    files = {name:(HERE/name).read_bytes() for name in ('CHANGELOG.md','TESTING.md')}
    for name,data in files.items(): (release/name).write_bytes(data)
    name=f'monster-biyori-{NEW}.zip'
    with ZipFile(base/f'monster-biyori-{OLD}.zip') as src,ZipFile(release/name,'w') as dst:
        if src.read('game.html')!=previous: raise ValueError('ZIP and launcher differ.')
        for item in src.infolist():
            n=item.filename
            data=compact if n=='game.html' else files[n] if n in files else src.read(item)
            dst.writestr(item,data)
            if n.endswith('.js') and '/' not in n: (release/n).write_bytes(data)
        dst.writestr(BANK,bank,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(release/name) as check:
        if check.testzip() or check.read(BANK)!=bank: raise ValueError('ZIP terrain bank differs.')
    old.update(version=NEW,html_url=old['html_url'].replace(OLD,NEW),sha256=hashlib.sha256(compact).hexdigest())
    (out/'latest.json').write_text(json.dumps(old,indent=2)+'\n')
    archive=(base/'archive.html').read_text()
    item=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    new_item=re.sub(r'\d+\.\d+ MB',f'{(release/name).stat().st_size/1024**2:.2f} MB',item.replace(OLD,NEW))
    new_item=new_item.replace(f'releases/{NEW}/{name}',f'https://github.com/lion000097/monster-biyori/releases/download/v{NEW}/{name}')
    (out/'archive.html').write_text(archive.replace(item,new_item+'\n'+item.replace(' ・ 現行配布',''),1))
    print(f'{NEW} launcher {len(compact)} bytes; {old["sha256"]}',flush=True)

if __name__=='__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
