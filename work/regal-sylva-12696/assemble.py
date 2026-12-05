"""Apply the approved 1.26.96 changes on the 1.26.95 loader and its shared bank."""
from pathlib import Path
from hashlib import sha256
import json, subprocess
HERE=Path(__file__).resolve().parent
VERSION='1.26.96'
BANK='town-unlocks-1.26.94.js'
BANK_HASH='2e93be5de40a4e1951f2b6ab119760230416d29b5fca9e6a8584197d354b14fa'
GAME_HASH='8d4dde3a2832bf3d3d6998d30ae65998f574b6c50faaeadcd75e36fe93fcf231'
def sha(b): return sha256(b).hexdigest()
def build(repo,out,bank):
    out.mkdir(parents=True,exist_ok=True)
    raw=(repo/'game.html').read_bytes()
    manifest=json.loads((repo/'latest.json').read_text())
    assert sha(raw)==manifest['sha256']=='27a5a15a5955fd89804a8d952855feafb351d545661f337c06ffd194a5e7a303'
    assert manifest['version']=='1.26.95' and sha(bank.read_bytes())==BANK_HASH
    shell=raw.decode()
    changes=json.dumps(json.loads((HERE/'changes.json').read_text()),ensure_ascii=False,separators=(',',':'))
    assert '</script' not in changes.lower()
    shell=shell.replace("GAME_APP_VERSION='1.26.95'","GAME_APP_VERSION='1.26.96'").replace("html.replaceAll('1.26.94',GAME_APP_VERSION)","html.replaceAll('1.26.94','1.26.95')")
    shell=shell.replace("el.src=url;","el.src=location.protocol==='file:'?bank:url;")
    at=' if(!html.includes("GAME_APP_VERSION='
    assert shell.count(at)==1
    patch=""" // Restore exactly the tested game using immutable v1.26.95 line offsets.
 {
  const edits=__EDITS__;
  const rows=html.split('\\n');
  const index=rows.findIndex(line=>line.startsWith('const regalCells={'));
  if(index<0)throw Error('Palace atlas missing');
  rows[index]='const regalCells={'+edits.art+rows[index].slice('const regalCells={'.length);
  for(const [start,count,fresh] of edits.lines)rows.splice(start,count,...fresh);
  html=rows.join('\\n');
 }
 if(await hash35(encoder.encode(html))!=='__HASH__')throw Error('1.26.96 integrity');
""".replace('__EDITS__',changes).replace('__HASH__',GAME_HASH)
    shell=shell.replace(at,patch+at)
    assert not any(s in shell for s in ('exampleTown','biyori.loot96','window.qa96','data-game=','開発用牧場','本人用','ranch='))
    target=out/'game.html'
    target.write_bytes(shell.encode())
    subprocess.run(['node',str(HERE/'check.cjs'),str(target),str(bank),GAME_HASH],check=True)
    manifest.update(version=VERSION,sha256=sha(target.read_bytes()),html_url=manifest['html_url'].replace('1.26.95',VERSION))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    return manifest
if __name__=='__main__':
    import sys
    print(build(*(Path(i).resolve() for i in sys.argv[1:])))
