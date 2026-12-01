"""Generate the indoor visits and open-tab play time on the published 1.26.52 editions."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,runpy,shutil,subprocess,sys,tempfile,inspect,hashlib
HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.51','1.26.52'
BANK=f'town-unlocks-{VERSION}.js'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.52\n\n- 屋根のある施設に入ったキャラクターは、屋内にいる間は姿を隠し、代わりに吹き出しを表示。指定の屋台・小屋8種と屋外施設では今までどおり姿が見えます。\n- 別のタブを表示している間も、ゲームを開いていた実時間を累計プレイ時間に加算します。\n',
 'TESTING.md':'# 1.26.52 動作確認\n\n4方向の入口、キャラクターの出入りと吹き出し、例外8種、別タブ・凍結復帰の累計プレイ時間、停止・閉じた後・複数タブのセーブ保護を確認。\n',
 'PROGRESS.md':'# 1.26.52 作業記録\n\n公開済み1.26.51を基準に、屋内表示とプレイ時間だけ変更。再現ソースは work/indoor-visits-12652。\n'
}
INPUT={
 'web_sha256':'65a17c279b812ffd7c327f30ef9d9beea583a6ed3a97d4b1be8113ea43d7cb01',
 'launcher_sha256':'aa407737a4d1fa5994a7c23fd20fe9b872c7d2774f18f7f07f63c38c7672f629',
 'launcher_expected_game_sha256':'0a9bf64051ff68356998cbfff4f3f8b230598ba9a5414491bccf6df19dbb68f9',
 'zip_sha256':'2646592d08c67fe7ca3298d9d8c4d56c48b83c8c917f5f7580c4d8dc3373c741',
}
WEB='1230067fb2e9851194aed230a2bff1574a2dc3832eb1fb3d8a90c7c873c7cfba'
INNER='3b3ef9f756d677d13e0b17c60f2530eda3270fa125ce7fea48b384560816da09'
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
  (temp/'public51.zip').symlink_to(previous)
  def script(name,*args):subprocess.run([sys.executable,str(HERE/name),*args],cwd=temp,check=True)
  script('unpack.py')
  assert sha((temp/'launcher51.html').read_bytes())==INPUT['launcher_sha256']
  assert sha((temp/'inner51.html').read_bytes())==INPUT['launcher_expected_game_sha256']
  script('edit.py','game.html','web')
  script('edit.py','inner51.html','launcher')
  script('pack.py')
  web=(temp/'web52.html').read_bytes()
  assert sha(web)==WEB and sha((temp/'inner52.html').read_bytes())==INNER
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
 source=inspect.getsource(archive).replace("[VERSION,OLD,'1.26.39','1.26.38','1.26.37','1.26.36','1.26.35']","[VERSION,OLD,'1.26.50','1.26.49','1.26.47','1.26.46','1.26.45']")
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


