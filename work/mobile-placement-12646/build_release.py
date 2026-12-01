"""Build the approved mobile placement and camera patch on both delivery paths."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,os,runpy,shutil,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.45','1.26.46'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.46\n\n- スマホでは施設を選ぶと一覧が閉じ、地図に向き・設置・キャンセルだけを表示します。キャンセルで一覧の同じ位置に戻ります。\n- スマホで拡大縮小中の画面更新をまとめ、見えない戦闘画面は描きません。ゲーム速度・建築ルール・セーブはそのままです。\n',
 'TESTING.md':'# 1.26.46 動作確認\n\nスマホ相当で起動直後のピンチと施設一覧、向き・実際の配置・キャンセルから元の位置に復帰。公式ZIPのオフライン起動、旧セーブ、反り橋と板橋を確認。ZIPの全体CRCは1回、再取得はハッシュ照合。iPhone実機は未検証。\n',
 'PROGRESS.md':'# 1.26.46 作業記録\n\n1.26.45を基準にスマホの建築UIとピンチ時の不要な再描画を調整。再現ソースは work/mobile-placement-12646。公開物の照合は SHA256SUMS と checked.json。\n'
}
BASE_SHA={'browser':'54d5ac6c7b6f902019b3e53e4b4e028ae10b6fd7b3dc5671a6b88291c2e42def',
'launcher':'7463ae0f5ee6ef679bb1ff96a27b1b50c3967893aaa783b45096687b96945e6c',
'inner':'41a579f8a1877796d5ea09f8c29089d14d81ff31d282a5134081591152cbe532',
'zip':'5317d75ea904e289dd4c73b35eece9908910006fc16e6f4ff8989610b72a7dcd'}
WEB='09cdac0f847dc9346c48cb83d73341bb973578704c19fe6ad6e3d441c10544bc'
INNER='b2f5e7b1bd290e93f70a6b72b687a90b759ca5ee8304ac85966ccfd1b9f03761'

def build(repo,out,zip_path):
 parent=runpy.run_path(str(repo/'work/bridge-controls-12644/build.py'))
 sha,write_json=parent['sha'],parent['write_json']
 legacy=json.loads((repo/'releases'/OLD/'checked.json').read_text())
 assert all(legacy[k]==BASE_SHA[t] for k,t in [('web_sha256','browser'),('launcher_sha256','launcher'),('launcher_expected_game_sha256','inner'),('zip_sha256','zip')])
 assert sha(zip_path.read_bytes())==BASE_SHA['zip']
 assert sha((repo/'game.html').read_bytes())==BASE_SHA['browser']
 out.mkdir(parents=True,exist_ok=True)
 dest=out/'releases'/VERSION;dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='mobile-placement-12646-') as temp:
  temp=Path(temp)
  for name in ('tools','work','game.html'):(temp/name).symlink_to(repo/name)
  (temp/'public45.zip').symlink_to(zip_path)
  for name in ('mobile.js','mobile.css','bar.html','edit_mobile.py','unpack.py','pack_mobile.py'):
   shutil.copy(HERE/name,temp/name)
  def script(name,*args):subprocess.run([sys.executable,name,*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher45.html').read_bytes())==BASE_SHA['launcher']
  assert sha((temp/'inner45.html').read_bytes())==BASE_SHA['inner']
  script('edit_mobile.py','game.html','web');script('edit_mobile.py','inner45.html','launcher')
  assert (temp/'inner-edits.json').read_bytes()==(HERE/'inner-edits.json').read_bytes()
  assert sha((temp/'inner46.html').read_bytes())==INNER
  script('pack_mobile.py')
  web=(temp/'web46.html').read_bytes()
  assert sha(web)==WEB
  boot=(temp/'preview/game.html').read_bytes()
  bank=(temp/'preview'/BANK).read_bytes()
 assert len(boot)<=4*1024**2
 for file,data in [(out/'game.html',web),(dest/'game.html',web),(dest/'launcher-game.html',boot),(dest/BANK,bank)]:
  file.write_bytes(data)
 meta=json.loads((repo/'latest.json').read_text())
 assert meta['version']==OLD and meta['sha256']==BASE_SHA['launcher']
 meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=sha(boot))
 write_json(out/'latest.json',meta)
 for name,content in NOTES.items():(dest/name).write_text(content,encoding='utf-8')
 # Reuse official ZIP entry handling and the six-current-editions archive rotation.
 old_fn=parent['package']
 old_fn.__globals__.update(OLD=OLD,VERSION=VERSION,OLD_BANK=f'town-unlocks-{OLD}.js',BANK=BANK,NOTES=NOTES)
 filename=f'monster-biyori-{VERSION}.zip'; path=dest/filename
 entries=old_fn(zip_path,path,boot,bank,legacy)
 old_archive=parent['archive']
 import inspect
 source=inspect.getsource(old_archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.44','1.26.43','1.26.39','1.26.38','1.26.37']")
 assert source!=inspect.getsource(old_archive)
 exec(compile(source,'<archive rotation>','exec'),old_fn.__globals__)
 old_fn.__globals__['archive'](repo,out,path.stat().st_size)
 subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
 with ZipFile(path) as z:
  assert z.read(BANK)==bank
 report=dict(version=VERSION,web_sha256=WEB,launcher_sha256=sha(boot),launcher_bytes=len(boot),
  bank_sha256=sha(bank),launcher_expected_game_sha256=INNER,zip_name=filename,zip_sha256=sha(path.read_bytes()),
  zip_bytes=path.stat().st_size,zip_entries=entries,full_zip_crc_passes=1)
 write_json(dest/'checked.json',report)
 (dest/'SHA256SUMS').write_text(''.join(f'{sha((dest/n).read_bytes())}  {n}\n' for n in (filename,'game.html','launcher-game.html',BANK)))
 print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('repo',type=Path);p.add_argument('out',type=Path);p.add_argument('--zip',type=Path,required=True)
 a=p.parse_args();build(a.repo.resolve(),a.out.resolve(),a.zip.resolve())
