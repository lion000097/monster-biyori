import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.5'
VERSION='1.26.6'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='71a16e35d5969dce76950a1a0ae8b8c64b09c3f5b22bcc938bce389d05a30d47'
BASE_LAUNCHER='3b10367c086d64186060ed4315a6c47bc3ad2364fdfbe8f144d8c8f94f9f7324'
BASE_ZIP='f9f51f6dc66f7341490c55a17248eee8009886c4d2dc20939db5f087f782f35e'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s,launcher):
    if launcher:
        mark="if(!t&&e.lv>=10){z.fillStyle='#fff1a5';z.font='bold 11px sans-serif';z.fillText(e.lv>=25?'✦✦':'✦',ae+m-5,re+9)}"
    else:
        mark="    if(!clearInsect&&o.lv>=10){ctx.fillStyle='#fff1a5';ctx.font='bold 11px sans-serif';ctx.fillText(o.lv>=25?'✦✦':'✦',left+size-5,top+9)}\n"
    s=once(s,mark,'')
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    return once(s,'Ver.'+OLD+' — 世界樹と宮殿の新しい施設・装飾','Ver.'+VERSION+' — 街マップのレベル目印を非表示')

def build(repo,oldzip,out):
    rel=out/'releases'/VERSION
    rel.mkdir(parents=True,exist_ok=True)
    web=(repo/'game.html').read_bytes()
    old=(repo/'releases'/OLD/'launcher-game.html').read_bytes()
    assert digest(web)==BASE_WEB and digest(old)==BASE_LAUNCHER
    assert digest(oldzip.read_bytes())==BASE_ZIP
    meta=json.loads((repo/'latest.json').read_text())
    assert meta['version']==OLD and meta['sha256']==BASE_LAUNCHER
    public=patch(web.decode(),False).encode()
    codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    source=patch(codec['unpack_launcher'](old.decode()),True)
    packed=codec['pack'](source,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==source
    compact=packed.encode()
    assert len(compact)<=4*1024**2,len(compact)
    print('HTML',len(public),len(compact),flush=True)
    for target in (out/'game.html',rel/'game.html'): target.write_bytes(public)
    (rel/'launcher-game.html').write_bytes(compact)
    notes={n:(HERE/n).read_bytes() for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md')}
    for n,data in notes.items(): (rel/n).write_bytes(data)
    with ZipFile(oldzip) as before,ZipFile(rel/ZIP,'w',ZIP_DEFLATED,compresslevel=9) as after:
        assert before.read('game.html')==old
        for info in before.infolist():
            data=compact if info.filename=='game.html' else notes.get(info.filename,before.read(info))
            after.writestr(info,data)
        for n,data in notes.items(): after.writestr(f'releases/{VERSION}/{n}',data)
    with ZipFile(rel/ZIP) as check:
        assert check.testzip() is None and check.read('game.html')==compact
    with ZipFile(oldzip) as before, ZipFile(rel/ZIP) as after:
        assert all(before.getinfo(n).CRC==after.getinfo(n).CRC for n in before.namelist() if n!='game.html' and n not in notes)
    meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=digest(compact))
    (out/'latest.json').write_text(json.dumps(meta,indent=2)+'\n')
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    added=re.sub(r'\d+\.\d+ MB',f'{(rel/ZIP).stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,added+'\n'+row.replace(' ・ 現行配布','')))
    print('SHA-256',digest(public),digest(compact),digest((rel/ZIP).read_bytes()),flush=True)

if __name__=='__main__': build(*(Path(a).resolve() for a in sys.argv[1:]))
