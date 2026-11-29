import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.6'
VERSION='1.26.7'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='524261f8568abec4a47c0e8d26d7d796a28047ae5b33b2a34c2bba0f2d43b92f'
BASE_LAUNCHER='38aef4ff5c5121279206ad11eb0bbb8db0f208efb65ace154829feb0fc7df4c3'
BASE_ZIP='e961f1f10788c287b64c0376b433afa581b040baeaa68c27c92dc7a93f18df0f'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s,launcher):
    start=s.index('function drawVillageUpgradeMarks(')
    end=s.index('function villageSprite(',start)
    if s.count('drawVillageUpgradeMarks(')!=3 or '#f1b64f' not in s[start:end]:
        raise ValueError('Unexpected building-level marker renderer')
    s=s[:start]+s[end:]
    if launcher:
        s=once(s,';drawVillageUpgradeMarks(e,u,t)','')
        matches=re.findall(r"if\([^;{}]*bench211[^;{}]*lamp211[^;{}]*\)drawVillageUpgradeMarks\([^;{}]+\);",s)
        if len(matches)!=1: raise ValueError(f'Unexpected special marker calls: {len(matches)}')
        s=once(s,matches[0],'')
    else:
        s=once(s,'    drawVillageUpgradeMarks(g,size,upgradeMarks);\n','')
        s=once(s,"  if(type==='bench211'||type==='lamp211')drawVillageUpgradeMarks(g,frame.size,variant,frame.size-(type==='lamp211'?10:16));\n",'')
    assert 'drawVillageUpgradeMarks' not in s
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    return once(s,'Ver.'+OLD+' — 街マップのレベル目印を非表示','Ver.'+VERSION+' — 建物の強化マークを非表示')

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
