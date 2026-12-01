"""Generate the verified web and launcher update from the published 1.26.47 editions."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,runpy,shutil,subprocess,sys,tempfile,inspect,hashlib
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.47','1.26.49'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.49\n\n- 商隊からの注文も、納品ボタンに獲得する評判を表示。\n- 特別注文では長いお宝名でも、続けて納品する時にボタンの位置が変わらないよう修正。\n- 報酬・消費素材・既存セーブ形式は変更なし。\n',
 'TESTING.md':'# 1.26.49 動作確認\n\n注文報酬の評判、実際の納品、特別注文の全12品の連続納品とボタン位置をPC・スマホ表示で確認。配布ZIPは最終CRCを1回確認。\n',
 'PROGRESS.md':'# 1.26.49 作業記録\n\n公開済み1.26.47を基準に注文表示のみ変更。再現ソースは work/order-panels-12649。公開物の照合値は checked.json と SHA256SUMS。装飾上限の確認版は含みません。\n'
}
INPUT={
 'web_sha256':'8ca4f6b7bd4e8190ad1d7ca5091d9957a0fd8e04dd89291df26ff53c2c053df6',
 'launcher_sha256':'c1f4b56905a69f8259a441840ded08113d8e2eb757446fedc16eff713080e11b',
 'launcher_expected_game_sha256':'4b4cc751dd4643a24769b950392637d7c91bdf3941bd80b322070a794ca0346e',
 'zip_sha256':'b2199c1c5b846ae1c64780f56e2ffe286d3d8c428a6d561d2fbb0e0414874597',
}
WEB='dd83ffa3bccc6464d1ebe93f9c73c368d2046e4f591b78a8cffc6ec77fa0a7c6'
INNER='70b60c85f9c132f107e05b1b896459f60bdb8f48fbf8034810a38698dc0a8f5a'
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
  (temp/'public47.zip').symlink_to(previous)
  def script(name,*args):subprocess.run([sys.executable,str(HERE/name),*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher47.html').read_bytes())==INPUT['launcher_sha256']
  assert sha((temp/'inner47.html').read_bytes())==INPUT['launcher_expected_game_sha256']
  script('edit.py','game.html','web')
  script('edit.py','inner47.html','launcher')
  script('pack.py')
  web=(temp/'web49.html').read_bytes()
  assert sha(web)==WEB and sha((temp/'inner49.html').read_bytes())==INNER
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
 source=inspect.getsource(archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.46','1.26.45','1.26.44','1.26.43','1.26.39']")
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
