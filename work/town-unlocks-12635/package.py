"""Create the single distribution ZIP, inspect it once, and seal its digest."""
import json
from pathlib import Path, PurePosixPath
import re
import runpy
import shutil
import subprocess
import sys
from zipfile import ZipFile

from programs import BANK, BASE_ZIP, HERE, OLD, VERSION, digest

NOTES = ('CHANGELOG.md', 'PROGRESS.md', 'TESTING.md')
ARCHIVE = f'monster-biyori-{VERSION}.zip'


def make(base, old_zip, build, out):
    checked = json.loads((build/'approved.json').read_text())
    assert digest(old_zip.read_bytes()) == BASE_ZIP
    rel = out/'releases'/VERSION
    rel.mkdir(parents=True, exist_ok=True)
    archive = rel/ARCHIVE
    if archive.exists():
        raise FileExistsError('A distribution ZIP already exists in this output directory')
    web = (build/'game.html').read_bytes()
    compact = (build/'launcher-game.html').read_bytes()
    assert digest(web) == checked['webSHA256']
    assert digest((build/'offline-program.html').read_bytes()) == checked['unpackedLauncherSHA256']
    assert digest(compact) == checked['launcherSHA256']
    (out/'game.html').write_bytes(web)
    (rel/'game.html').write_bytes(web)
    (rel/'launcher-game.html').write_bytes(compact)
    # Start with the actual prior release and update only the changed members.
    # Info-ZIP copies the unchanged compressed payload directly.
    shutil.copyfile(old_zip, archive)
    changes=out/'zip-changes'
    (changes/'releases'/VERSION).mkdir(parents=True)
    (changes/'game.html').write_bytes(compact)
    updated=['game.html']
    for target in [changes/BANK,rel/BANK]:
        shutil.copyfile(build/BANK,target)
    updated.append(BANK)
    for name in NOTES:
        note=(HERE/name).read_bytes()
        for path in (changes/name,changes/'releases'/VERSION/name,rel/name):
            path.write_bytes(note)
        updated.extend([name,f'releases/{VERSION}/{name}'])
    subprocess.run(['zip','-q','-9',str(archive.resolve()),*updated],cwd=changes,check=True)
    manifest=json.loads((base/'latest.json').read_text())
    assert manifest['version']==OLD
    manifest.update(version=VERSION,html_url=manifest['html_url'].replace('/'+OLD+'/', '/'+VERSION+'/'),sha256=digest(compact))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    index=(base/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',index)[0]
    added=re.sub(r'\d+\.\d+ MB',f'{archive.stat().st_size/10**6:.2f} MB',row.replace(OLD,VERSION))
    assert index.count(row)==1 and ' ・ 現行配布' in row
    index=index.replace(row,added+'\n'+row.replace(' ・ 現行配布',''),1)
    (out/'archive.html').write_text(index)

    # One inspection of the actual final file. The project's checker runs the one all-entry CRC pass.
    with ZipFile(old_zip) as old,ZipFile(archive) as final:
        old_names=set(old.namelist())
        expected=old_names | {BANK} | {f'releases/{VERSION}/{n}' for n in NOTES}
        names=final.namelist();assert len(names)==len(expected) and set(names)==expected
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names)
        for n in old_names-set(updated):
            before=old.getinfo(n);now=final.getinfo(n)
            assert (before.CRC,before.file_size,before.compress_size)==(now.CRC,now.file_size,now.compress_size),n
        for n in NOTES:
            assert final.read(n)==final.read(f'releases/{VERSION}/{n}')==(HERE/n).read_bytes()
            assert VERSION.encode() in (HERE/n).read_bytes()
    check=runpy.run_path(str(base/'tools/release_preflight.py'))['check']
    version,nbytes,launcher_hash=check(lambda name:(out/name).read_bytes())
    assert (version,nbytes,launcher_hash)==(VERSION,len(compact),checked['launcherSHA256'])
    from playwright.sync_api import sync_playwright
    with ZipFile(archive) as sealed:
        for name in ['game.html',*(n for n in names if '/' not in n and n.endswith('.js'))]:
            (changes/name).write_bytes(sealed.read(name))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--no-sandbox'])
        for path in [changes/'game.html',out/'game.html']:
            page=browser.new_page();errors=[]
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.route('https://**/*',lambda route:route.abort())
            page.goto(path.resolve().as_uri(),timeout=100000)
            page.wait_for_function("document.querySelector('#tabBody')?.innerText.length>0",timeout=45000)
            assert VERSION in page.title() and '確認版' not in page.title()
            page.wait_for_function("!!JSON.parse(localStorage.getItem('monster_biyori_guarded_save_v1')||'{}').buildingUpdateDelivery",timeout=45000)
            page.add_init_script("""(()=>{const k='monster_biyori_guarded_save_v1';const raw=localStorage.getItem(k);if(!raw)return;const s=JSON.parse(raw);s.worldTreeLevel=s.villageLv=30;delete s.starterGuide;delete s.buildingUpdateDelivery;for(const b of s.buildings)if(b.type==='worldtree')b.level=30;localStorage.setItem(k,JSON.stringify(s));})()""")
            page.reload(wait_until='load',timeout=100000)
            gift=page.locator('dialog.update-delivery[open]')
            gift.locator('button').wait_for(timeout=45000)
            gift.locator('button').click()
            gift.locator('.stage91:not([hidden]) canvas').wait_for(timeout=10000)
            assert 'かくれんぼ切り株' in gift.locator('header').inner_text()
            assert not errors,errors
            page.close()
        browser.close()
    archive_hash=digest(archive.read_bytes())
    record={'version':version,'zip_name':ARCHIVE,'zip_sha256':archive_hash,'zip_entries':len(names),
            'zip_bytes':archive.stat().st_size,'full_zip_crc_passes':1,'previous_zip_sha256':BASE_ZIP,
            'web_sha256':digest(web),'launcher_sha256':launcher_hash,'launcher_bytes':nbytes,
            'receipt_decorations':9,'catalog_visuals_checked':154,'removed_buildings':0,'startup_checked':['browser','launcher_zip'],'bank_sha256':digest((build/BANK).read_bytes())}
    (rel/'checked.json').write_text(json.dumps(record,indent=2)+'\n')
    (rel/'SHA256SUMS').write_text(f'{archive_hash}  {ARCHIVE}\n{digest(web)}  game.html\n{launcher_hash}  launcher-game.html\n{record["bank_sha256"]}  {BANK}\n')
    print(json.dumps(record,indent=2),flush=True)


if __name__=='__main__':
    make(*(Path(a).resolve() for a in sys.argv[1:]))
