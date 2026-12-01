"""Generate the facility-list and ambient sound fix on the published 1.26.50 editions."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,runpy,shutil,subprocess,sys,tempfile,inspect,hashlib
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.49','1.26.50'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.50\n\n- 施設一覧の絵が定期更新のたびに一瞬消える問題を修正。\n- 街を眺めているときに自動で鳴っていた水琴窟・太鼓・小鐘の音を停止。手動のオルガンや施設解放の音はそのまま。\n',
 'TESTING.md':'# 1.26.50 動作確認\n\nブラウザのPC・スマホ幅とオフラインランチャーで通常の一覧更新を再現。周囲の効果音を単独で起こし、手動の音との違いを確認。\n',
 'PROGRESS.md':'# 1.26.50 作業記録\n\n公開済み1.26.49を基準に表示と自動音だけ変更。再現ソースは work/facility-flicker-12650。装飾上限調整は含みません。\n'
}
INPUT={
 'web_sha256':'dd83ffa3bccc6464d1ebe93f9c73c368d2046e4f591b78a8cffc6ec77fa0a7c6',
 'launcher_sha256':'161c0da61fcda954e94d58f305ec0c7687344eb27da1add9a0c187dddd154dc8',
 'launcher_expected_game_sha256':'70b60c85f9c132f107e05b1b896459f60bdb8f48fbf8034810a38698dc0a8f5a',
 'zip_sha256':'8a83f85b26816a38ce0e83a4531f059fc47b4749ab09c6a239dede16c50b597a',
}
WEB='2b2dd9f58fbb0e08c79ef810a0b506f2d70ea2ca0f6388f1bc2474f6f7766c72'
INNER='49c13fc0f5e9bf6252502ea75643fe505dc2caff02679b43594c03a14730b43c'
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
  (temp/'public49.zip').symlink_to(previous)
  def script(name,*args):subprocess.run([sys.executable,str(HERE/name),*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher49.html').read_bytes())==INPUT['launcher_sha256']
  assert sha((temp/'inner49.html').read_bytes())==INPUT['launcher_expected_game_sha256']
  script('edit.py','game.html','web')
  script('edit.py','inner49.html','launcher')
  script('pack.py')
  web=(temp/'web50.html').read_bytes()
  assert sha(web)==WEB and sha((temp/'inner50.html').read_bytes())==INNER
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
 source=inspect.getsource(archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.47','1.26.46','1.26.45','1.26.44','1.26.43']")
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

