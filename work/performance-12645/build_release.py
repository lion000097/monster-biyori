"""Build the approved performance patch on both delivery paths."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,os,runpy,shutil,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.44','1.26.45'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.45\n\n- 起動時は画面外の施設画像を後回しにし、素材の読み込みも並行化しました。\n- 4倍速でも移動や来訪の処理が引っかかりにくくなるよう、同じ地図情報を再利用します。\n- ゲーム内の進行速度、報酬、セーブ形式は変えていません。\n',
 'TESTING.md':'# 1.26.45 確認項目\n\n新規チュートリアルと施設・装飾547個の旧セーブをブラウザで確認。画面をスクロールしても画像が表示される。ランチャーZIPはオフライン起動、既存の道・橋と反り橋の向き変更を確認。最終ZIPは1回だけ全体CRC、同一物の再取得はハッシュ照合。\n',
 'PROGRESS.md':'# 1.26.45 作業記録\n\n1.26.44からの起動・4倍速最適化。再現ソースは work/performance-12645。公開ファイルの照合には SHA256SUMS と checked.json を使用。\n'
}
BASE_SHA={'browser':'40a398b5e7e3047d7b0dd6b323935e8036e0055efd0427cef801ee9ba7411b84',
'launcher':'f8730e1dc86a9ba6467041a29c4a0c895b758c9be84cd7af8ee601e20e833906',
'inner':'48c5c17c090b2f15dc790dfad737bfaeb93ebd1c17956005551197730baef103',
'zip':'995969d6c0ac714628649c7bea1174adf05e80cdab38a9181099357bcce2f279'}
WEB='54d5ac6c7b6f902019b3e53e4b4e028ae10b6fd7b3dc5671a6b88291c2e42def'
INNER='41a579f8a1877796d5ea09f8c29089d14d81ff31d282a5134081591152cbe532'

def build(repo,out,zip_path):
 parent=runpy.run_path(str(repo/'work/bridge-controls-12644/build.py'))
 sha,write_json=parent['sha'],parent['write_json']
 legacy=json.loads((repo/'releases'/OLD/'checked.json').read_text())
 assert all(legacy[k]==BASE_SHA[t] for k,t in [('web_sha256','browser'),('launcher_sha256','launcher'),('launcher_expected_game_sha256','inner'),('zip_sha256','zip')])
 assert sha(zip_path.read_bytes())==BASE_SHA['zip']
 assert sha((repo/'game.html').read_bytes())==BASE_SHA['browser']
 out.mkdir(parents=True,exist_ok=True)
 dest=out/'releases'/VERSION;dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='performance-12645-') as temp:
  temp=Path(temp)
  for name in ('tools','work','game.html'):(temp/name).symlink_to(repo/name)
  (temp/'public44.zip').symlink_to(zip_path)
  for name in ('edit.py','edit_launcher.py','thumbnails.js','build_web45.py','unpack.py','pack_preview.py'):
   shutil.copy(HERE/name,temp/name)
  def script(name):subprocess.run([sys.executable,name],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher44.html').read_bytes())==BASE_SHA['launcher']
  assert sha((temp/'inner44.html').read_bytes())==BASE_SHA['inner']
  script('build_web45.py');script('edit_launcher.py')
  assert (temp/'inner-edits.json').read_bytes()==(HERE/'inner-edits.json').read_bytes()
  assert sha((temp/'inner45.html').read_bytes())==INNER
  script('pack_preview.py')
  web=(temp/'web45.html').read_bytes()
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
 source=inspect.getsource(old_archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.43','1.26.39','1.26.38','1.26.37','1.26.36']")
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
