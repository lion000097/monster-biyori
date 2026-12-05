"""Derive the release loader from the verified v1.26.96 loader and approved artwork."""
from pathlib import Path
from hashlib import sha256
import difflib, json, subprocess, sys, tempfile
HERE=Path(__file__).resolve().parent
VERSION='1.26.97'
BANK='town-unlocks-1.26.94.js'
BANK_HASH='2e93be5de40a4e1951f2b6ab119760230416d29b5fca9e6a8584197d354b14fa'
OLD_HASH='8d4dde3a2832bf3d3d6998d30ae65998f574b6c50faaeadcd75e36fe93fcf231'
GAME_HASH='e3b9c0e8b7c6173293c0d5cd8e762d636b13b2c5c088af364d39dbdf0cc9974b'
def sha(b):return sha256(b).hexdigest()
def build(repo,out,bank):
    out.mkdir(parents=True,exist_ok=True)
    raw=(repo/'game.html').read_bytes()
    manifest=json.loads((repo/'latest.json').read_text())
    assert sha(raw)==manifest['sha256']=='d58f78d459347ef223eb4cebfa82cbf1d77f6271bc25e5391910984ba3cbb610'
    assert manifest['version']=='1.26.96' and sha(bank.read_bytes())==BANK_HASH
    with tempfile.TemporaryDirectory() as td:
        old=Path(td)/'old.html'
        new=Path(td)/'new.html'
        subprocess.run(['node',HERE/'check.cjs',repo/'game.html',bank,OLD_HASH,old],check=True)
        subprocess.run([sys.executable,HERE/'build.py',old,new],check=True)
        assert sha(new.read_bytes())==GAME_HASH
        a=old.read_text().split('\n')
        b=new.read_text().split('\n')
        edits=[[i,j-i,b[k:l]] for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes() if tag!='equal']
        edits.reverse()
        for i,n,lines in edits:a[i:i+n]=lines
        assert a==b
        del a,b
    code=json.dumps(edits,ensure_ascii=False,separators=(',',':'))
    assert '</script' not in code.lower() and len(code)<100000
    shell=raw.decode().replace("const GAME_APP_VERSION='1.26.96';","const GAME_APP_VERSION='1.26.97';",1)
    at=' if(!html.includes("GAME_APP_VERSION='
    assert shell.count(at)==1
    patch=""" // Apply the guardian egg sprites to the verified v1.26.96 game.
 {
  const rows=html.split('\\n');
  const diff=__EDITS__;
  for(const [start,count,fresh] of diff)rows.splice(start,count,...fresh);
  html=rows.join('\\n');
 }
 if(await hash35(encoder.encode(html))!=='__HASH__')throw Error('1.26.97 integrity');
""".replace('__EDITS__',code).replace('__HASH__',GAME_HASH)
    shell=shell.replace(at,patch+at)
    assert not any(s in shell for s in ('exampleTown','biyori.eggs97','window.pages97','data-game=','開発用牧場','本人用','ranch='))
    target=out/'game.html'
    target.write_bytes(shell.encode())
    subprocess.run(['node',HERE/'check.cjs',target,bank,GAME_HASH],check=True)
    manifest.update(version=VERSION,sha256=sha(target.read_bytes()),html_url=manifest['html_url'].replace('1.26.96',VERSION))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    return manifest
if __name__=='__main__':print(build(*(Path(i).resolve() for i in sys.argv[1:])))
