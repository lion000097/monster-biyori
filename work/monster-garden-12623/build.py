"""Prepare 1.26.23 from both shipped 1.26.22 editions."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import base64, json, re, runpy, sys
from launcher import patch as launcher_patch, once
from web import apply as web_patch

HERE=Path(__file__).resolve().parent
OLD='1.26.22'
VERSION='1.26.23'
TITLE='まものの庭園と六つの装飾'
BANK='garden-'+VERSION+'.js'
GLOBAL='MBMonsterGarden12623'
OLD_WEB='89e961e3c110fff0f5ce3870cfa468aafe81501da18589d8d7f66b0509a03551'
OLD_LAUNCHER='6a797affba81d777ab6d9593a92d24a5007744c6db1136a0510600127d59b9ee'
OLD_ZIP='dbcaf92bde10dfcead60d992d0b9bfa0258f5e29642f868b3269e3a01eb041d2'
ZIP='monster-biyori-'+VERSION+'.zip'

def digest(data):
    return sha256(data).hexdigest()

def bump(source):
    for old,new in [("GAME_APP_VERSION='"+OLD+"'", "GAME_APP_VERSION='"+VERSION+"'"),
                    ('Ver.'+OLD+' |','Ver.'+VERSION+' |'),
                    ('Ver.'+OLD+' — 強化・成長の保存エラー修正</footer>','Ver.'+VERSION+' — '+TITLE+'</footer>')]:
        source=once(source,old,new)
    return source

def editions(repo,out,save_unpacked=False):
    rel=out/'releases'/VERSION;rel.mkdir(parents=True,exist_ok=True)
    raw=(repo/'game.html').read_bytes();previous=(repo/'releases'/OLD/'launcher-game.html').read_bytes()
    meta=json.loads((repo/'latest.json').read_text())
    assert digest(raw)==OLD_WEB and digest(previous)==meta['sha256']==OLD_LAUNCHER and meta['version']==OLD
    full='data:image/webp;base64,'+base64.b64encode((HERE/'src/garden-atlas.webp').read_bytes()).decode()
    bank=('globalThis.'+GLOBAL+'='+json.dumps(full)+';\n').encode()
    (rel/BANK).write_bytes(bank)
    published=bump(web_patch(raw.decode())).encode()
    (out/'game.html').write_bytes(published);(rel/'game.html').write_bytes(published)
    codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    source=bump(launcher_patch(codec['unpack_launcher'](previous.decode()),[BANK,VERSION,digest(bank),GLOBAL]))
    if save_unpacked:(out/'unpacked.html').write_text(source)
    packed=codec['pack'](source,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==source
    compact=packed.encode()
    if len(compact)>4*1024**2:raise ValueError(f'Launcher would exceed its update limit: {len(compact)}')
    (rel/'launcher-game.html').write_bytes(compact)
    meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=digest(compact))
    (out/'latest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Verified edition sources',digest(published),digest(source.encode()),'launcher bytes',len(compact),'bank',digest(bank),flush=True)

def package(repo,previous,out):
    rel=out/'releases'/VERSION;target=rel/ZIP
    if target.exists():raise FileExistsError(target)
    assert digest(previous.read_bytes())==OLD_ZIP
    compact=(rel/'launcher-game.html').read_bytes()
    docs={n:(HERE/n).read_bytes() for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md')}
    for n,d in docs.items():(rel/n).write_bytes(d)
    with ZipFile(previous) as before,ZipFile(target,'x',ZIP_DEFLATED,compresslevel=9) as after:
        for item in before.infolist():
            name=item.filename
            if name=='game.html':value=compact
            elif name in docs:value=docs[name]
            else:value=before.read(item)
            after.writestr(item,value)
        for name,contents in [(BANK,(rel/BANK).read_bytes()),*[(f'releases/{VERSION}/{n}',v) for n,v in docs.items()]]:
            entry=ZipInfo(name,(2026,11,30,0,0,0));entry.external_attr=0o100644<<16
            after.writestr(entry,contents,compress_type=ZIP_DEFLATED,compresslevel=9)
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    current=re.sub(r'\d+\.\d+ MB',f'{target.stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,current+'\n'+row.replace(' ・ 現行配布','')))

if __name__=='__main__':
    repo,out=map(lambda s:Path(s).resolve(),sys.argv[1:3])
    editions(repo,out,'--unpacked' in sys.argv)
    if '--zip' in sys.argv:package(repo,Path(sys.argv[sys.argv.index('--zip')+1]).resolve(),out)
