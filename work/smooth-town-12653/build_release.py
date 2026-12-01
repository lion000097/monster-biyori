"""Generate the indoor visits and open-tab play time on the published 1.26.53 editions."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,runpy,shutil,subprocess,sys,tempfile,inspect,hashlib
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.52','1.26.53'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.53\n\n- 大きな街で4倍速のときに、配送ルートの確認で一瞬引っかかることがある問題を軽減。\n- 夜の窓明かりを描く処理を軽くしました。見た目や4倍速の進行ペースは変更していません。\n',
 'TESTING.md':'# 1.26.53 動作確認\n\n配送ルートの経路判定、夜の明かりのピクセル一致、旧セーブ・オフラインランチャーの起動と既存仕様を確認。\n',
 'PROGRESS.md':'# 1.26.53 作業記録\n\n公開済み1.26.52を基準に経路探索と夜の描画のみ最適化。再現ソースは work/smooth-town-12653。\n'
}
INPUT={
 'web_sha256':'35b858db412c67a3a51fd15eee8830cf74be6a5ba86fa56342a7de33d160b0a3',
 'launcher_sha256':'3d82e51560b14a196169ff5ca16e5b4f072cab62192dbf6c10cd80696418c8b8',
 'launcher_expected_game_sha256':'16766abd036747f740072b35a09608a079cca3adc09a25d476481e2501a97bf0',
 'zip_sha256':'f6fe992a9ca7e0746f759d0c8b445e07d8a1985657532aaf3b4a151bcc440133',
}
WEB='8cffcd8f83ae35f470a0fb705d881a69e4e831714e06de715aec99a8824cbbec'
INNER='91fdf3ebac9737a5c37812b11749d54f673920824eca31e463a6e7dfe621772d'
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
  (temp/'public52.zip').symlink_to(previous)
  def script(name,*args):subprocess.run([sys.executable,str(HERE/name),*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher52.html').read_bytes())==INPUT['launcher_sha256']
  assert sha((temp/'inner52.html').read_bytes())==INPUT['launcher_expected_game_sha256']
  script('edit.py','game.html','web')
  script('edit.py','inner52.html','launcher')
  script('pack.py')
  web=(temp/'web53.html').read_bytes()
  assert sha(web)==WEB and sha((temp/'inner53.html').read_bytes())==INNER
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
 source=inspect.getsource(archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.51','1.26.50','1.26.49','1.26.47','1.26.46']")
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



