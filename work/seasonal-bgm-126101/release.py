"""Promote the approved game, carrying the immutable common data bank forward."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
HERE=Path(__file__).resolve().parent
VERSION='1.26.101'
BASE='7807957e0ae02d2cdf97ac42030a55bb51e0a20d'
BANK='town-unlocks-1.26.94.js'
BANK_HASH='2e93be5de40a4e1951f2b6ab119760230416d29b5fca9e6a8584197d354b14fa'
GAME_HASH='0acd023fad034f58d4c9675f372ba21e4d70a567422a39be076cbbf76aeda346'
HTML_HASH='2ca418d8160b2a1385b09e076e65f21281a822c633aa7d92e22cd6c11327faa8'
def sha(data):return sha256(data).hexdigest()
def build(repo,out,bank):
    out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((repo/'latest.json').read_text())
    assert manifest['version']=='1.26.100' and manifest['sha256']==sha((repo/'releases/1.26.100/game.html').read_bytes())
    assert sha(bank.read_bytes())==BANK_HASH and sha((repo/'game.html').read_bytes())==HTML_HASH
    subprocess.run(['node',HERE/'check.cjs',repo/'game.html',bank,GAME_HASH],check=True)
    shutil.copyfile(repo/'game.html',out/'game.html')
    manifest.update(version=VERSION,sha256=HTML_HASH,html_url=manifest['html_url'].replace('1.26.100',VERSION))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest
NOTES=('CHANGELOG.md','PROGRESS.md','TESTING.md')
def archive(repo,out,size):
    html=(repo/'archive.html').read_text()
    entry=re.search(r'<li data-version="1\.26\.100">.*?</li>',html)[0]
    assert '現行配布' in entry and 'data-version="1.26.101"' not in html
    current=re.sub(r'[\d.]+ MB',f'{size/10**6:.2f} MB',entry.replace('1.26.100',VERSION))
    html=html.replace(entry,'\n'.join([current,entry.replace(' ・ 現行配布','')]),1)
    config=(repo/'_config.yml').read_text()
    fallback=(repo/'404.html').read_text()
    table=re.search(r'^const historical=(\{[^\n]+\});$',fallback,re.M)
    history=json.loads(table[1])
    # No v1.26.95 ZIP exists. Link its pinned original HTML and its required bank.
    v='1.26.95'
    prefix=f'releases/{v}/'
    download=f'https://raw.githubusercontent.com/lion000097/monster-biyori/{BASE}/{prefix}game.html'
    files='https://github.com/lion000097/monster-biyori/tree/066442306b977aa1ac47491b2fa69609d0f81151/releases/1.26.95'
    link=f'<a href="{prefix}game.html">Ver. {v} をブラウザで開く</a><small>'
    assert html.count(link)==1 and files in html
    html=html.replace(link,f'<a href="{download}" download>Ver. {v} のゲームHTML</a><small>同じフォルダに <a href="releases/1.26.94/{BANK}" download>共通データ</a> も保存してください',1)
    for name in ('game.html','launcher-game.html'):
        path=prefix+name
        assert '"'+path+'"' not in config and path not in history
        config+=f'  - "{path}"\n'
        history[path]=[v,download,f'Ver. {v} のゲームHTML',files]
    assert 'releases/1.26.94/'+BANK not in config
    assert re.findall(r'href="releases/([\d.]+)/game.html"',html)==[VERSION,'1.26.100','1.26.99','1.26.98','1.26.97','1.26.96']
    (out/'archive.html').write_text(html)
    (out/'_config.yml').write_text(config)
    (out/'404.html').write_text(fallback[:table.start(1)]+json.dumps(history,ensure_ascii=False,separators=(',',':'))+fallback[table.end(1):])

def package(repo,out,prior):
    old=repo/'releases/1.26.100'
    base=json.loads((old/'checked.json').read_text())
    assert sha(prior.read_bytes())==base['zip_sha256']=='6f8f1e3fe77eaf2bc7ebd44c713b3ea9da9a55eacf6afbd74ffde84b5ea8a171'
    with ZipFile(prior) as z:
        before=set(z.namelist())
        assert len(before)==base['zip_entries'] and sha(z.read(BANK))==BANK_HASH
        assert sha(z.read('game.html'))==base['launcher_sha256']
    manifest=build(repo,out,repo/'releases/1.26.94'/BANK)
    assert manifest['sha256']==HTML_HASH
    path=out/'releases'/VERSION
    path.mkdir(parents=True,exist_ok=True)
    for filename in ('game.html','launcher-game.html'):
        shutil.copyfile(out/'game.html',path/filename)
    for name in NOTES:shutil.copyfile(HERE/name,path/name)
    dest=path/f'monster-biyori-{VERSION}.zip'
    shutil.copyfile(prior,dest)
    remove=['game.html',*NOTES]
    assert set(remove)<=before
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        added=remove+[f'releases/{VERSION}/{name}' for name in NOTES]
        for item in added:
            src=path/Path(item).name
            target=tmp/item
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,target);os.chmod(target,0o644);os.utime(target,(1796428800,1796428800))
        env=dict(os.environ,TZ='UTC')
        subprocess.run(['zip','-q','-d',str(dest),*remove],cwd=tmp,env=env,check=True)
        subprocess.run(['zip','-q','-X','-9',str(dest),*added],cwd=tmp,env=env,check=True)
    with ZipFile(dest) as z:
        names=z.namelist()
        assert len(names)==821 and set(names)==(before-set(remove))|set(added)
        assert sha(z.read(BANK))==BANK_HASH and all(z.read(f)==(path/f).read_bytes() for f in NOTES)
    archive(repo,out,dest.stat().st_size)
    # Single full inspection of the completed distribution.
    subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
    report=dict(version=VERSION,web_sha256=manifest['sha256'],launcher_sha256=manifest['sha256'],bank_sha256=BANK_HASH,
                bank_path='releases/1.26.94/'+BANK,launcher_expected_game_sha256=GAME_HASH,launcher_bytes=(out/'game.html').stat().st_size,
                zip_name=dest.name,zip_sha256=sha(dest.read_bytes()),zip_entries=len(names),zip_bytes=dest.stat().st_size,full_zip_crc_passes=1)
    (path/'checked.json').write_text(json.dumps(report,indent=2)+'\n')
    (path/'SHA256SUMS').write_text(''.join(f'{report[k]}  {v}\n' for k,v in [('zip_sha256',dest.name),('web_sha256','game.html'),('launcher_sha256','launcher-game.html'),('bank_sha256',BANK)]))
    print(json.dumps(report,indent=2))
if __name__=='__main__':package(*(Path(x).resolve() for x in sys.argv[1:]))
