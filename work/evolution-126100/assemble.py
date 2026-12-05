"""Derive the release loader from the verified v1.26.99 loader and approved evolution changes."""
from pathlib import Path
from hashlib import sha256
import difflib, json, subprocess, sys, tempfile
HERE=Path(__file__).resolve().parent
VERSION='1.26.100'
BANK='town-unlocks-1.26.94.js'
BANK_HASH='2e93be5de40a4e1951f2b6ab119760230416d29b5fca9e6a8584197d354b14fa'
OLD_HASH='0dbdba4549b841fb5ded0fa367d4a7e118eba4f7a82082bdd9d53d970d97e026'
GAME_HASH='95502e70da62a46dc36fea20b042c1d2c32682f1e8c2146f51bc1b7695f89673'
def sha(b):return sha256(b).hexdigest()
def build(repo,out,bank):
    out.mkdir(parents=True,exist_ok=True)
    raw=(repo/'game.html').read_bytes()
    manifest=json.loads((repo/'latest.json').read_text())
    assert sha(raw)==manifest['sha256']=='aac86ba1a85b3361909c70123a62eec5a9c0831e43d1633f437ae0dc62ba78df'
    assert manifest['version']=='1.26.99' and sha(bank.read_bytes())==BANK_HASH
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
    shell=raw.decode().replace("const GAME_APP_VERSION='1.26.99';","const GAME_APP_VERSION='1.26.100';",1)
    at=' if(!html.includes("GAME_APP_VERSION='
    assert shell.count(at)==1
    patch=""" // Play and replay Regal and Sylva evolutions in the monster details.
 {
  const rows=html.split('\\n');
  const diff=__EDITS__;
  for(const [start,count,fresh] of diff)rows.splice(start,count,...fresh);
  html=rows.join('\\n');
 }
 if(await hash35(encoder.encode(html))!=='__HASH__')throw Error('1.26.100 integrity');
""".replace('__EDITS__',code).replace('__HASH__',GAME_HASH)
    shell=shell.replace(at,patch+at)
    assert not any(s in shell for s in ('window.pages100','biyori.evolution100','openDetails','window.pages99','biyori.sylva99','exampleTown','biyori.raid98','window.pages98','pointer98','biyori.eggs97','window.pages97','data-game=','開発用牧場','本人用','ranch='))
    target=out/'game.html'
    target.write_bytes(shell.encode())
    subprocess.run(['node',HERE/'check.cjs',target,bank,GAME_HASH],check=True)
    manifest.update(version=VERSION,sha256=sha(target.read_bytes()),html_url=manifest['html_url'].replace('1.26.99',VERSION))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    return manifest
if __name__=='__main__':print(build(*(Path(i).resolve() for i in sys.argv[1:])))
