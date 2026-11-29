"""Create both game distributions from the verified 1.26.2 release."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE=Path(__file__).resolve().parent
OLD='1.26.2'
VERSION='1.26.3'
BANK='town-facilities-1.26.3.js'
BASE_WEB='1f69882ef4717ea75971eb59ec7a61dfc519a6abd7c32ecbcd8b75fb80d5a387'
BASE_LAUNCHER='3e216d8d8afff6a8d47be655624767720ee15e8c7d9cbe4288f1b11d0ed93d2b'
BASE_ZIP='b5cf684c2c4fc4edf50108e89a84503afefdb7fcb7662961e56c3f0e30d12ff4'


def digest(data):return sha256(data).hexdigest()


def once(text,before,after):
    if text.count(before)!=1:raise ValueError('Unexpected base source near '+before[:70])
    return text.replace(before,after,1)


def uri(name):
    return 'data:image/webp;base64,'+base64.b64encode((HERE/'art'/name).read_bytes()).decode('ascii')


def patch(source,launcher,bank):
    block=(HERE/'renderer.js').read_text()
    block=once(block,'__TOWN_LAYOUT__',(HERE/'art/layout.json').read_text().strip())
    if launcher:
        # Only these outer variables have different names in the official minified base.
        for name,short in {'state':'Se','cachedOverview':'Qn'}.items():
            block=re.sub(r'\b'+name+r'\b',short,block)
        install="townFacilities1263.install("+json.dumps(uri('compact.webp'))+",1).catch(()=>{});\n"
        install+="loadTownArtBank("+','.join(json.dumps(v) for v in (BANK,VERSION,digest(bank),'MBTownFacilities1263'))+",v=>typeof v==='string'&&v.startsWith('data:image/webp;base64,'),v=>townFacilities1263.install(v,2).catch(()=>{})).catch(()=>{});"
        start="const m=Z[e.type]?townMapArt(e,t,o,s)"
        source=once(source,start,"const facility=townFacilities1263.frame(e.type,n,t,e.type==='farm'&&!o?townFacilities1263.cropPhase(Fe):'ripe');const m=facility?.art || (Z[e.type]?townMapArt(e,t,o,s)")
        end=":spriteBuildingV161(e.type,n,t);z.drawImage(m,f.x,f.y,f.w,f.h);if(!o){"
        source=once(source,end,":spriteBuildingV161(e.type,n,t));z.drawImage(m,f.x,f.y,f.w,f.h);if(!o){if(facility)townFacilities1263.place(z,facility,f);")
        start="const d=nightOpacity125();if(d>0){z.fillStyle='rgba(10,23,64,'+d+')';z.fillRect(0,0,s,l);"
        source=once(source,start,start.replace("z.fillStyle","const glowCount=townFacilities1263.capture(z);z.fillStyle")+"townFacilities1263.illuminate(z,glowCount,d);")
        source,n=re.subn(r"El\.src='data:image/webp;base64,[^']+'","El.src='"+uri('retained-facilities.webp')+"'",source)
        if n!=1:raise ValueError('Base facility sheet missing')
        anchor='claimSave12556();const Tu=load();'
    else:
        install="townFacilities1263.install("+json.dumps(uri('full.webp'))+",2).catch(()=>{});"
        start='const art=townCatalog[b.type]?townMapArt(b,facing,preview,now)'
        source=once(source,start,"const facility=townFacilities1263.frame(b.type,level,facing,b.type==='farm'&&!preview?townFacilities1263.cropPhase(tickAccum):'ripe');\n  const art=facility?.art || (townCatalog[b.type]?townMapArt(b,facing,preview,now)")
        end=':spriteBuildingV161(b.type,level,facing);\n  ctx.drawImage(art,rect.x,rect.y,rect.w,rect.h);\n  if(!preview){'
        source=once(source,end,end.replace('level,facing);','level,facing));')+"\n    if(facility)townFacilities1263.place(ctx,facility,rect);")
        start="ctx.fillStyle='rgba(10,23,64,'+dark+')';ctx.fillRect(0,0,width,height);"
        source=once(source,start,'const glowCount=townFacilities1263.capture(ctx);\n    '+start+'\n    townFacilities1263.illuminate(ctx,glowCount,dark);')
        anchor='claimSave12556();\nconst didLoad=load();'
    block=once(block,'__TOWN_INSTALL__',install)
    source=once(source,anchor,block+'\n'+anchor)
    for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),
                (f'Ver.{OLD} |',f'Ver.{VERSION} |'),
                (f'Ver.{OLD} — 星を宿す世界樹とその庭</footer>',f'Ver.{VERSION} — まものの宮殿と街の9施設</footer>')]:
        source=once(source,a,b)
    return source


def build(repo,old_zip,out):
    meta=json.loads((repo/'latest.json').read_text())
    web=(repo/'game.html').read_bytes();oldpack=(repo/'releases'/OLD/'launcher-game.html').read_bytes()
    assert meta['version']==OLD and digest(web)==BASE_WEB
    assert meta['sha256']==BASE_LAUNCHER==digest(oldpack) and digest(old_zip.read_bytes())==BASE_ZIP
    rel=out/'releases'/VERSION;rel.mkdir(parents=True,exist_ok=True)
    bank=('globalThis.MBTownFacilities1263='+json.dumps(uri('full.webp'))+';\n').encode()
    public=patch(web.decode(),False,bank).encode()
    (out/'game.html').write_bytes(public);(rel/'game.html').write_bytes(public);(rel/BANK).write_bytes(bank)
    codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    restored=patch(codec['unpack_launcher'](oldpack.decode()),True,bank)
    packed=codec['pack'](restored,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==restored
    compact=packed.encode()
    print('Browser and launcher:',len(public),len(compact),flush=True)
    assert len(compact)<=4*1024**2
    (rel/'launcher-game.html').write_bytes(compact)
    notes={n:(HERE/n).read_bytes() for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md')}
    for n,data in notes.items():(rel/n).write_bytes(data)
    zipname='monster-biyori-'+VERSION+'.zip'
    with ZipFile(old_zip) as before,ZipFile(rel/zipname,'w') as after:
        assert before.read('game.html')==oldpack
        for info in before.infolist():
            n=info.filename;data=compact if n=='game.html' else notes.get(n,before.read(info))
            after.writestr(info,data)
            if n.endswith('.js') and '/' not in n:(rel/n).write_bytes(data)
        item=ZipInfo(BANK,(2026,11,29,0,0,0))
        after.writestr(item,bank,compress_type=ZIP_DEFLATED,compresslevel=9)
    meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=digest(compact))
    (out/'latest.json').write_text(json.dumps(meta,indent=2)+'\n')
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    latest=re.sub(r'\d+\.\d+ MB',f'{(rel/zipname).stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,latest+'\n'+row.replace(' ・ 現行配布','')))
    (out/'PROGRESS.md').write_bytes(notes['PROGRESS.md']+b'\n'+(repo/'PROGRESS.md').read_bytes())
    print('SHA-256',digest(public),digest(compact),digest(bank),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('repo','old_zip','out'):p.add_argument(name,type=Path)
    a=p.parse_args()
    build(a.repo.resolve(),a.old_zip.resolve(),a.out.resolve())
