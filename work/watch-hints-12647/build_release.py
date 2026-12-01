"""Build the approved observation and placement hints patch on both delivery paths."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,os,runpy,shutil,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.46','1.26.47'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.47\n\n- 仲間の詳細を開くと、いまの行き先や過ごし方が分かるようになりました。そのままおさんぽカメラで見守れます。\n- 施設を置くとき、石や木などが邪魔なマスや、道をつなぐ入口の前を地図で示します。\n- 進行、設置条件、既存セーブ形式は変えていません。\n',
 'TESTING.md':'# 1.26.47 動作確認\n\n仲間の行き先・利用中・帰り・休憩の表示とおさんぽカメラ。建築の石、道、キャンセル。公式ZIPのオフライン起動、旧セーブ、反り橋と板橋、スマホの配置を確認。ZIPの全体CRCは1回。\n',
 'PROGRESS.md':'# 1.26.47 作業記録\n\n1.26.46 を基準に行き先表示と建築の目印を追加。再現ソースは work/watch-hints-12647。公開物の照合は SHA256SUMS と checked.json。\n'
}
BASE_SHA={'browser':'09cdac0f847dc9346c48cb83d73341bb973578704c19fe6ad6e3d441c10544bc',
'launcher':'fc2fc5d0787ccae17ed51e653e16b2782928e8a297232e92370d9281868bffde',
'inner':'b2f5e7b1bd290e93f70a6b72b687a90b759ca5ee8304ac85966ccfd1b9f03761',
'zip':'bcd5aa3bf176dc3956c56c6aca347cb755d7b29928732bf516eff60dca9ae13e'}
WEB='8ca4f6b7bd4e8190ad1d7ca5091d9957a0fd8e04dd89291df26ff53c2c053df6'
INNER='4b4cc751dd4643a24769b950392637d7c91bdf3941bd80b322070a794ca0346e'

def build(repo,out,zip_path):
 parent=runpy.run_path(str(repo/'work/bridge-controls-12644/build.py'))
 sha,write_json=parent['sha'],parent['write_json']
 legacy=json.loads((repo/'releases'/OLD/'checked.json').read_text())
 assert all(legacy[k]==BASE_SHA[t] for k,t in [('web_sha256','browser'),('launcher_sha256','launcher'),('launcher_expected_game_sha256','inner'),('zip_sha256','zip')])
 assert sha(zip_path.read_bytes())==BASE_SHA['zip']
 assert sha((repo/'game.html').read_bytes())==BASE_SHA['browser']
 out.mkdir(parents=True,exist_ok=True)
 dest=out/'releases'/VERSION;dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='watch-hints-12647-') as temp:
  temp=Path(temp)
  for name in ('tools','work','game.html'):(temp/name).symlink_to(repo/name)
  (temp/'public46.zip').symlink_to(zip_path)
  for name in ('watch.js','placement.js','extra.css','edit_obs.py','unpack.py','pack_obs.py'):
   shutil.copy(HERE/name,temp/name)
  def script(name,*args):subprocess.run([sys.executable,name,*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher46.html').read_bytes())==BASE_SHA['launcher']
  assert sha((temp/'inner46.html').read_bytes())==BASE_SHA['inner']
  script('edit_obs.py','game.html','web');script('edit_obs.py','inner46.html','launcher')
  assert (temp/'inner-edits.json').read_bytes()==(HERE/'inner-edits.json').read_bytes()
  assert sha((temp/'inner47.html').read_bytes())==INNER
  script('pack_obs.py')
  web=(temp/'web47.html').read_bytes()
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
 source=inspect.getsource(old_archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.45','1.26.44','1.26.43','1.26.39','1.26.38']")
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
