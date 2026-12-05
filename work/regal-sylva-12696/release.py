"""Promote the approved game, carrying the immutable common data bank forward."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
from assemble import HERE, VERSION, BANK, BANK_HASH, GAME_HASH, build, sha
NOTES=('CHANGELOG.md','PROGRESS.md','TESTING.md')
def archive(repo,out,size):
    html=(repo/'archive.html').read_text()
    entry=re.search(r'<li data-version="1\.26\.94">.*?</li>',html)[0]
    assert '現行配布' in entry and 'data-version="1.26.95"' not in html
    current=re.sub(r'[\d.]+ MB',f'{size/10**6:.2f} MB',entry.replace('1.26.94',VERSION))
    prev='<li data-version="1.26.95"><a href="releases/1.26.95/game.html">Ver. 1.26.95 をブラウザで開く</a><small> ・ <a href="https://github.com/lion000097/monster-biyori/tree/066442306b977aa1ac47491b2fa69609d0f81151/releases/1.26.95">当時のファイル一覧</a></small></li>'
    html=html.replace(entry,'\n'.join([current,prev,entry.replace(' ・ 現行配布','')]),1)
    config=(repo/'_config.yml').read_text()
    fallback=(repo/'404.html').read_text()
    table=re.search(r'^const historical=(\{[^\n]+\});$',fallback,re.M)
    history=json.loads(table[1])
    for v in ('1.26.88','1.26.89'):
        prefix=f'releases/{v}/'
        download=f'https://github.com/lion000097/monster-biyori/releases/download/v{v}/monster-biyori-{v}.zip'
        link=f' ・ <a href="{prefix}game.html">ブラウザで開く</a>'
        assert html.count(link)==1 and html.count('href="'+download+'"')==1
        html=html.replace(link,'',1)
        for name in ('game.html','launcher-game.html',f'town-unlocks-{v}.js'):
            path=prefix+name
            assert '"'+path+'"' not in config and path not in history
            config+=f'  - "{path}"\n'
            history[path]=[v,download,f'Ver. {v} のZIP']
    assert 'releases/1.26.94/'+BANK not in config
    assert re.findall(r'href="releases/([\d.]+)/game.html"',html)[:6]==[VERSION,'1.26.95','1.26.94','1.26.92','1.26.91','1.26.90']
    (out/'archive.html').write_text(html)
    (out/'_config.yml').write_text(config)
    (out/'404.html').write_text(fallback[:table.start(1)]+json.dumps(history,ensure_ascii=False,separators=(',',':'))+fallback[table.end(1):])

def package(repo,out,prior):
    old=repo/'releases/1.26.94'
    base=json.loads((old/'checked.json').read_text())
    assert sha(prior.read_bytes())==base['zip_sha256']=='d537fbe774ca5b169e4ae85fa17f7865557eb86290a526963db215a3de74444c'
    with ZipFile(prior) as z:
        before=set(z.namelist())
        assert len(before)==base['zip_entries'] and sha(z.read(BANK))==BANK_HASH
        assert sha(z.read('game.html'))==base['launcher_sha256']
    manifest=build(repo,out,old/BANK)
    assert manifest['sha256']=='d58f78d459347ef223eb4cebfa82cbf1d77f6271bc25e5391910984ba3cbb610'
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
        added=list(remove)
        for v in ['1.26.95',VERSION]:
            folder=f'releases/{v}'
            for name in (NOTES if v==VERSION else ('CHANGELOG.md','TESTING.md')):
                entry=folder+'/'+name
                if entry not in before:added.append(entry)
        for item in added:
            src=(repo/item if item.startswith('releases/1.26.95/') else path/Path(item).name)
            target=tmp/item
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,target);os.chmod(target,0o644);os.utime(target,(1796428800,1796428800))
        env=dict(os.environ,TZ='UTC')
        subprocess.run(['zip','-q','-d',str(dest),*remove],cwd=tmp,env=env,check=True)
        subprocess.run(['zip','-q','-X','-9',str(dest),*added],cwd=tmp,env=env,check=True)
    with ZipFile(dest) as z:
        names=z.namelist()
        assert set(names)==(before-set(remove))|set(added)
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
