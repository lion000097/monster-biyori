"""Generate the background ranch update on the published 1.26.51 editions."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,runpy,shutil,subprocess,sys,tempfile,inspect,hashlib
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.50','1.26.51'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.51\n\n- ゲームのタブを開いたまま別のタブを見ていても、進行するようになりました。端末によっては、ゲームに戻ったときに進行が反映されます。タブを閉じている間や一時停止中は進みません。\n',
 'TESTING.md':'# 1.26.51 動作確認\n\nPCとスマホ幅でバックグラウンド、停止したタブの復帰、1倍・4倍・一時停止、タブを閉じた後、同じゲーム二重起動のセーブ保護を検査。\n',
 'PROGRESS.md':'# 1.26.51 作業記録\n\n公開済み1.26.50を基準にバックグラウンド進行を追加。再現ソースは work/background-ranch-12651。セーブ形式と通常の進行倍率は変更なし。\n'
}
INPUT={
 'web_sha256':'2b2dd9f58fbb0e08c79ef810a0b506f2d70ea2ca0f6388f1bc2474f6f7766c72',
 'launcher_sha256':'b9f7ce4c5c0c67d1151ca6224cbc3a897b75767a9ab36e844faabe03a039d8c8',
 'launcher_expected_game_sha256':'49c13fc0f5e9bf6252502ea75643fe505dc2caff02679b43594c03a14730b43c',
 'zip_sha256':'31856dc85f1b026a6f802874bdf336d896dad944ca63ee9400abd9d8d1a2e046',
}
WEB='65a17c279b812ffd7c327f30ef9d9beea583a6ed3a97d4b1be8113ea43d7cb01'
INNER='0a9bf64051ff68356998cbfff4f3f8b230598ba9a5414491bccf6df19dbb68f9'
sha=lambda data:hashlib.sha256(data).hexdigest()

def build(repo,out,previous):
 parent=runpy.run_path(str(repo/'work/bridge-controls-12644/build.py'))
 write_json=parent['write_json']
 prior=json.loads((repo/'releases'/OLD/'checked.json').read_text())
 assert all(prior[k]==v for k,v in INPUT.items())
 assert sha(previous.read_bytes())==INPUT['zip_sha256']
 assert sha((repo/'game.html').read_bytes())==INPUT['web_sha256']
 dest=out/'releases'/VERSION
 dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='guild-orders-') as d:
  temp=Path(d)
  for n in ('tools','work','game.html'):(temp/n).symlink_to(repo/n)
  (temp/'public50.zip').symlink_to(previous)
  def script(name,*args):subprocess.run([sys.executable,str(HERE/name),*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher50.html').read_bytes())==INPUT['launcher_sha256']
  assert sha((temp/'inner50.html').read_bytes())==INPUT['launcher_expected_game_sha256']
  script('edit.py','game.html','web')
  script('edit.py','inner50.html','launcher')
  script('pack.py')
  web=(temp/'web51.html').read_bytes()
  assert sha(web)==WEB and sha((temp/'inner51.html').read_bytes())==INNER
  boot=(temp/'preview/game.html').read_bytes()
  bank=(temp/'preview'/BANK).read_bytes()
 for file,data in [(out/'game.html',web),(dest/'game.html',web),(dest/'launcher-game.html',boot),(dest/BANK,bank)]:
  file.write_bytes(data)
 meta=json.loads((repo/'latest.json').read_text())
 assert meta['version']==OLD and meta['sha256']==INPUT['launcher_sha256']
 meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=sha(boot))
 write_json(out/'latest.json',meta)
 for name,content in NOTES.items():(dest/name).write_text(content,encoding='utf-8')
 fn=parent['package']
 fn.__globals__.update(OLD=OLD,VERSION=VERSION,OLD_BANK=f'town-unlocks-{OLD}.js',BANK=BANK,NOTES=NOTES)
 filename=f'monster-biyori-{VERSION}.zip'
 path=dest/filename
 entries=fn(previous,path,boot,bank,prior)
 archive=parent['archive']
 source=inspect.getsource(archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.49','1.26.47','1.26.46','1.26.45','1.26.44']")
 assert source!=inspect.getsource(archive)
 exec(compile(source,'<archive rotation>','exec'),fn.__globals__)
 fn.__globals__['archive'](repo,out,path.stat().st_size)
 subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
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

