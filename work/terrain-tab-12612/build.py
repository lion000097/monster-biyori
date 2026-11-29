import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.11'
VERSION='1.26.12'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='5e588d5fd9f71e5e0a61deb5fa38d543239a211c6ac72c1f565429d3e3c3d4b4'
BASE_LAUNCHER='cc288b76af8c82179ad57e6b186e5c6c699975d41c9a769170218d9eec2ad5cd'
BASE_ZIP='6cb47325eebe6c0854bce58d318ec4841f2495089c61e6dd2e2531d9ed774e7a'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s, launcher):
    tab = 'Le' if launcher else 'tab'
    role = '_' if launcher else 'facilityRole'
    mode = 'ua' if launcher else 'terrainMode'
    s=once(s,"'fountain211']}","'fountain211']},terrain:{name:'地形',types:[]}")
    # Retain native click handlers and move the same controls to this category.
    start=s.index('<div class="info-card"><strong>🧱 施設サイズと地形ツール')
    end=s.index('</div></div>`;',start)+len('</div></div>')
    old=s[start:end]
    buttons=dict(re.findall(r'<button[^>]*data-id="(\w+)"[^>]*>(.*?)</button>',old))
    assert set(buttons)=={'road','stone','brick','white','pond','roadErase','pondErase'},buttons
    def button(key):
        label=buttons[key].replace('道けし','道消し')
        return f'<button type="button" class="small-button ${{{mode}===\'{key}\'?\'primary\':\'secondary\'}}" data-v16-action="terrain" data-id="{key}" aria-pressed="${{{mode}===\'{key}\'}}">{label}</button>'
    def group(label,keys):
        return '<div role="group" aria-label="'+label+'" class="info-card"><strong>'+label+'</strong><div class="facility-actions" style="margin-top:8px;flex-wrap:wrap">'+''.join(map(button,keys))+'</div></div>'
    terrain=('<div id="terrainTools12612"><p class="help">道や池は1マスずつ、またはドラッグで1列に置けるよ。</p>'
        +group('置く',('road','stone','brick','white','pond'))
        +group('消す',('roadErase','pondErase'))
        +f"${{{mode}?'<div class=\"facility-actions\"><button type=\"button\" class=\"small-button secondary\" data-v16-action=\"terrainOff\">✖ 解除</button></div>':''}}</div>")
    base='<div class="info-card"><strong>🧱 施設の配置</strong><br>'+old.split('<br>',1)[1].split('<div class="facility-actions"',1)[0].replace('道・池は1マスずつ置くか、ドラッグでまっすぐ1列まとめて置けるよ。','').replace('「道けし」で元の草地に戻せるよ。','')+'</div>'
    # On terrain, hide generic build help and the property-based facility search.
    s=once(s,'`'+old+'`',f"{role}==='terrain'?`{terrain}`:`{base}`")
    h=re.search(r"(<p class=\"help\">地図の建物を選ぶと、その下で強化・向き変更・移動ができるよ。[^<]+</p>)",s)
    assert h
    s=once(s,h[1],f"${{{role}==='terrain'?'':`{h[1]}`}}")
    hide = "e.hidden=Le!=='build';if(e.hidden)return;" if launcher else "tools.hidden = tab!=='build';\n  if (tools.hidden) return;"
    s=once(s,hide,hide.replace("!=='build'","!=='build'||"+role+"==='terrain'"))
    # Leaving the terrain category also leaves its armed tool, so there is no hidden editing mode.
    switch="_=t;if(Re&&!roleIncludes(Re))" if launcher else "facilityRole=role;\n  if(buildMode&&!roleIncludes(buildMode))"
    choice='t' if launcher else 'role'
    s=once(s,switch,f"if({role}==='terrain'&&{choice}!=='terrain'&&{mode})stopTerrainEditing();"+switch)
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    s=once(s,'Ver.'+OLD+' — 宮殿の白いタイルと夜の街灯','Ver.'+VERSION+' — 施設に「地形」タブを追加')
    if launcher:
        # Keep runtime assets unchanged; remove only known explanatory CSS/JS comments.
        for line in (
            '/* v1.2 new map navigation and encyclopedia */',
            '/* v1.4 – richer panels and higher-density original pixel artwork */',
            "/* v1.7.0: a low, wide, field-side battle strip inspired by the reference's layout (original artwork). */",
            '/* v1.13.8: collection controls fit narrow management panels. */',
            '/* v1.9.7 right-hand controls: larger readable panels */',
            '// Thumbnail canvases and the facing selector use the same native silhouette.',
            '// Both atlases share native coordinates. The updater can draw the embedded',
            '// miniature immediately, including during its first offline start.',
            '// Clock, routes, ownership, save recovery and walk animations come from the town simulation.',
            '// Stand on the grass in front of the plinth with the struck bell beside the shoulder.',
            '// Approach from behind by passing the nearest stone post first.',
        ):
            s=once(s,line,'')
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
