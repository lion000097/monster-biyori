import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.7'
VERSION='1.26.8'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='6e0edc00bcdc2ca02e21e26d191986b1dbab08b769e49d1cceb2816efb74a431'
BASE_LAUNCHER='8333e3a86a11f0d8ddb57bd168c92320203eb5cd99e9e99d316c40d134d17037'
BASE_ZIP='fa6e6aafc65ef5e5d56387382f8cc0594d1fd4d32d9d63d0e1a78653b6a99683'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s,launcher):
 def once(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b,1)
 once("function frame(type, level, facing, phase='ripe')", "function frame(type, level, facing, phase='ripe', showUpgradeMarks=true)")
 once("const tier = level >= 4 ? 4 : level >= 2 ? 2 : 1;", "const tier = showUpgradeMarks ? (level >= 4 ? 4 : level >= 2 ? 2 : 1) : 1;")
 once("  function place(g,material,rect) {","  function mapFrame(type,level,facing,phase) { return frame(type,level,facing,phase,false); }\n\n  function place(g,material,rect) {")
 once("return {frame,place,capture,illuminate,cropPhase,install,quality:()=>quality};","return {frame,mapFrame,place,capture,illuminate,cropPhase,install,quality:()=>quality};")
 m=re.search(r"townFacilities1263\.frame\((?:b|e)\.type,.*?\?'|townFacilities1263\.frame\((?:b|e)\.type,",s)
 assert m
 once("townFacilities1263.frame("+m[0].split("(")[1].split(",")[0]+",","townFacilities1263.mapFrame("+m[0].split("(")[1].split(",")[0]+",")
 once("GAME_APP_VERSION='"+OLD+"'", "GAME_APP_VERSION='"+VERSION+"'")
 once("Ver."+OLD+" |", "Ver."+VERSION+" |")
 once("Ver."+OLD+" — 建物の強化マークを非表示","Ver."+VERSION+" — 街マップの強化マークを修正")
 return s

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
