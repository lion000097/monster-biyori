"""Rebuild the two approved raids, then package one playable HTML for both entry points."""
import base64,hashlib,json,subprocess,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD,VERSION='1.26.92','1.26.94'
BANK_NAME=f'town-unlocks-{VERSION}.js'
def sha(b):return hashlib.sha256(b).hexdigest()
def build(repo,out):
 out.mkdir(exist_ok=True,parents=True)
 prior=repo/'releases'/OLD
 hashes=json.loads((prior/'checked.json').read_text())
 assert sha((repo/'game.html').read_bytes())==hashes['web_sha256']
 assert sha((prior/'launcher-game.html').read_bytes())==hashes['launcher_sha256']
 src=out/'inputs';src.mkdir(exist_ok=True)
 for d in ['regal','crown']:shutil.copytree(ROOT/d,src/d,dirs_exist_ok=True)
 first=src/'regal/source'
 shutil.copyfile(repo/'game.html',first/'base')
 subprocess.run([sys.executable,'build.py'],cwd=first,check=True)
 preview=src/'combined.html'
 subprocess.run([sys.executable,str(src/'crown/src/build.py'),str(first/'rebuilt.html'),str(preview)],check=True)
 candidate=preview.read_bytes()
 assert sha(candidate)=='6ebd208c8157c40f25b5ca318162a1edfdd27db83a76fa47e6889183307907a0'
 for before,after,count in [('1.26.94-crown.1',VERSION,3),('【本人用・レイド】','',1),('非公開確認版　樹冠の守護獣','伝説級レイドにレガルと樹冠の守護獣が登場',1),('biyori.private.crown94/','',9)]:
  assert candidate.count(before.encode())==count
  candidate=candidate.replace(before.encode(),after.encode())
 assert not any(x.encode() in candidate for x in ['biyori.private','非公開確認版','Crown-Evolution.json','window.Q=','window.checkRolls','window.sim','window.noHeal','data-scenario','1.26.94-crown.1'])
 assert all(x.encode() in candidate for x in ["GAME_APP_VERSION='"+VERSION+"'","SAVE_KEY='monster_biyori_guarded_save_v1'","function finishRegal","function finishYuguru","function finishCrown","updateRoadSpat19();","function drawLockedTown90","function copyCrownView","function evolveRegal","function evolveCrown"])
 web=out/'web.html';web.write_bytes(candidate)
 # One source of truth: no separately minified battle engine. Keep the launcher
 # bootstrap, offline JS sibling, versioned cache and verified Pages fallback.
 payload=base64.b64encode(subprocess.check_output(['zstd','-q','-3','--single-thread','-c',str(web)]))
 bank=b'globalThis.biyoriTownArt35="'+payload+b'";\n'
 (out/BANK_NAME).write_bytes(bank)
 vendor=repo/'tools/vendor'
 wrapper=(ROOT/'launcher.html').read_text()
 for a,b in [('__BANK_FILE__',BANK_NAME),('__APP_VERSION__',VERSION),('__BANK_HASH__',sha(payload)),('__GAME_HASH__',sha(candidate)),('__LICENSE__',(vendor/'fzstd-0.1.1.LICENSE').read_text()),('__FZSTD__',(vendor/'fzstd-0.1.1.js').read_text())]:
  assert a in wrapper;wrapper=wrapper.replace(a,b)
 launcher=wrapper.encode()
 assert len(launcher)<=4*1024*1024 and b"GAME_APP_VERSION='1.26.94'" in launcher
 (out/'game.html').write_bytes(launcher)
 report=dict(base=OLD,version=VERSION,web_sha256=sha(candidate),launcher_sha256=sha(launcher),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(candidate),launcher_bytes=len(launcher))
 (out/'tested.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report,flush=True)
 return report
if __name__=='__main__':build(*(Path(x).resolve() for x in sys.argv[1:]))
