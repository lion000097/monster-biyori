import json
import re
import runpy
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
OLD='1.26.12'
VERSION='1.26.13'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='0b8f1a26dd5213c42e314485bf4f3b48990bd27e5eaf5353c0fded55d1b480a2'
BASE_LAUNCHER='76eb2bfe8621a5eef0212fd93b8f413c03a98aec43fdfa765f763e1e54d7efc9'
BASE_ZIP='502cbd6f82819ba2859a4f221aeae0060e0db0291d384259a4c2d69a785bdd13'

def digest(data): return sha256(data).hexdigest()

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'Unexpected source for {a[:80]!r}: {s.count(a)}')
    return s.replace(a,b,1)

def patch(s, launcher):
    role = '_' if launcher else 'facilityRole'
    card = re.search(r'<div class="info-card"><strong>🧱 施設の配置</strong><br>[^<]+</div>',s)
    inline = re.search(r'<p class="help">地図の建物を選ぶと、その下で強化・向き変更・移動ができるよ。[^<]+</p>',s)
    assert card and inline
    s=once(s,':`'+card[0]+'`',":''")
    target="e.insertAdjacentHTML('afterbegin',t);e.querySelectorAll('.build-option')" if launcher else "body.insertAdjacentHTML('afterbegin',tools); body.querySelectorAll('.build-option')"
    s=once(s,target,'if('+role+"==='terrain')"+target)
    s=once(s,f"`${{{role}==='terrain'?'':`{inline[0]}`}}`","''")
    begin=s.index('<section><h3>施設と区画</h3><p>'); end=s.index('</p></section>',begin)+len('</p></section>')
    old=s[begin:end]
    # Split the existing help into building, terrain, and opening land rather than duplicating it.
    help_sections=(
      '<section><h3>施設の配置</h3><p>「施設」で建物を選び、黄色い矢印が示す正面に道を1マス以上つなげよう。お店と素材牧場は世界樹Lv.1から建てられて、各1軒目は無料だよ。</p>'
      '<p>どんぐりの屋台は道沿いの草地1マスへ。街灯・風見飾り・水浴び鉢・きのこの腰かけは、正面に道がなくても置けるよ。シャボン玉のつぼと光るきのこの群生は空き地に、装飾品や露天風呂は道の上にも置けるよ。</p>'
      '<p>建物を選ぶと強化・向き変更・移動・回収ができるよ。設置・移動中は向きボタンか、地図の上でホイールを回して向きを変えてね。</p></section>'
      '<section><h3>道・池と開拓</h3><p>仲間と職員は道を歩くよ。「施設」→「地形」で道や池を置いたり消したりできるよ。ベンチや露天風呂を置いたあとでも道や石のタイルを敷けるよ。石のタイルと宮殿の白いタイルは100G、レンガは500G（各1マス）。木や石は「整地」で撤去できるよ。</p>'
      '<p>地図はドラッグで移動、「−」「＋」やホイールで拡大縮小できるよ。「−」「＋」は設置中も使えるよ（15%〜280%）。上下左右で接する未解放区画は、必要な世界樹レベルとおかねが揃うと開拓できるよ。最初の牧場のすぐ北と西はどちらも世界樹Lv.2・4,200Gだよ。</p></section>'
    )
    s=once(s,old,help_sections)
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    return once(s,'Ver.'+OLD+' — 施設に「地形」タブを追加','Ver.'+VERSION+' — 施設の配置ガイドを移動')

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
