import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.3'
VERSION='1.26.4'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='c86b3d50d5d3ba4309f6a42cfcc9ed95480c7f23e278b95781e9f8849703565c'
BASE_LAUNCHER='198c90bc48b9b2e757efc5046fbc09a2d04edf0d83aa03956625dae2d562082f'
BASE_ZIP='f7b52624f0c76747dbb1f7c5ca30bd883cc6ef08fe189a76927087f18e918a0b'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s,launcher):
    js=(HERE/'menu.js').read_text()
    css=(HERE/'menu.css').read_text()
    s=once(s,'</head>','<style>'+css+'</style>\n</head>')
    a='function renderBuildFilters80('
    s=once(s,a,js+'\n'+a)
    if launcher:
        end="$('facilityRoles').after(e)}}const Zf="
        s=once(s,end,"$('facilityRoles').after(e)}showBuildLocks1264(t)}const Zf=")
    else:
        end="$('facilityRoles').after(results);\n  }\n}"
        s=once(s,end,"$('facilityRoles').after(results);\n  }\n  showBuildLocks1264(panel);\n}")
    boot='claimSave12556();const Tu=load();' if launcher else 'claimSave12556();\nconst didLoad=load();'
    focus='''const renderTabBeforeLocks1264=renderTab;
renderTab=function(){
  const focused=document.activeElement?.id==='buildLocksToggle1264';
  renderTabBeforeLocks1264();
  if(focused)document.getElementById('buildLocksToggle1264')?.focus({preventScroll:true});
};
'''
    s=once(s,boot,focus+boot)
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    return once(s,'Ver.'+OLD+' — まものの宮殿と街の9施設','Ver.'+VERSION+' — 建築メニューを見やすく')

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
