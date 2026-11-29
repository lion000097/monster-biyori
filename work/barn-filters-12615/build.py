import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.14'
VERSION='1.26.15'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='81df68883329f5dc7585ea69541d14b01e5b9f55b1cc92abf4e7dff5fea0a1a8'
BASE_LAUNCHER='23c78e1077f9af775dc6e63bb9255b6c1da1fa9b99e61d6f7ab5521b9289cc9a'
BASE_ZIP='f8a43eff368bf5c8625f41b55cc0dfd39d8b39f38bf21fb0813d2f7b6f09920b'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s, launcher):
    species='J' if launcher else 'SPECIES'
    view='t' if launcher else 'view'
    monster='e' if launcher else 'm'
    state_name='Lc' if launcher else 'barnView'
    found='M' if launcher else 'found'
    s=once(s,"query:'', shiny:false, favorite:false, stamp:''" if not launcher else "query:'',shiny:false,favorite:false,stamp:''",
        "query:'',shiny:false,favorite:false,rarity:'',order:'',stamp:''")
    control='<label>レア度 <select id="barnRarity"><option value="">すべて</option>${[...new Set('+species+'.map(k=>k.rarity).filter(Boolean))].map(r=>\'<option>\'+esc(r)+\'</option>\').join(\'\')}</select></label><label>並び順 <select id="barnOrder"><option value="">元の順</option><option value="high">Lv.高い順</option><option value="low">Lv.低い順</option></select></label>'
    s=once(s,'id="barnFavorite"> お気に入り</label></div>','id="barnFavorite"> お気に入り</label>'+control+'</div>')
    selector='(!t.favorite||e.favorite138)&&' if launcher else '(!view.favorite || m.favorite138) &&'
    pred=f"(!{view}.rarity||{species}[{monster}.kind].rarity==={view}.rarity)&&"
    s=once(s,selector,selector+pred)
    next_page='const _=Math.max(1,Math.ceil(M.length/Sc));' if launcher else 'const pages = Math.max(1,Math.ceil(found.length / barnPageSize));'
    s=once(s,next_page,f"if({view}.order){found}.sort((a,b)=>{view}.order==='high'?b.lv-a.lv:a.lv-b.lv);"+next_page)
    name_line="' ・ Lv.'+"+monster+".lv+'</small>'+monsterExperience("+monster+")"
    s=once(s,name_line,"' ・ Lv.'+"+monster+".lv+' ・ '+esc("+species+"["+monster+".kind].rarity)+'</small>'+monsterExperience("+monster+")")
    marker="$('barnFavorite').checked=false;"
    s=once(s,marker,marker+f"{state_name}.rarity={state_name}.order=$('barnRarity').value=$('barnOrder').value='';")
    s=once(s,"['barnSearch','barnShiny','barnFavorite'].includes","['barnSearch','barnShiny','barnFavorite','barnRarity','barnOrder'].includes")
    marker=f"{state_name}.favorite=$('barnFavorite').checked;"
    s=once(s,marker,marker+f"{state_name}.rarity=$('barnRarity').value;{state_name}.order=$('barnOrder').value;")
    s=once(s,'.barn-tools input[type="search"]{flex:1 1 180px;','.barn-tools select{min-height:36px;max-width:100%;border:1px solid #acbfb0;border-radius:6px;background:#fffef8;color:#284d3e;font:inherit;font-size:16px}\n.barn-tools input[type="search"]{flex:1 1 180px;')
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    return once(s,'Ver.'+OLD+' — ほしぞら展望台の3×3と入口の道','Ver.'+VERSION+' — おやすみ牧舎の絞り込み')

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
