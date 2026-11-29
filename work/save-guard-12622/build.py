import json,re,runpy,sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))

HERE=Path(__file__).resolve().parent
OLD='1.26.21'
VERSION='1.26.22'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='e0102eb0f655af8aa7efdaa9dcf5c5926e8ed1a10564ef6db61a8eefb15ec797'
BASE_LAUNCHER='ea9f290cadb4cf90d655805ea75b6752e07fbd26999187d7af44db20027a84b9'
BASE_ZIP='333921d4b34a1d19c71af80db5653f5915f82329a83bb25aa1b6fba56f6edf16'

def digest(data):return sha256(data).hexdigest()

from patch import patch, once as change

def version_text(s):
 for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),('Ver.'+OLD+' |','Ver.'+VERSION+' |'),
             ('Ver.'+OLD+' — 世界樹の成長と強化費の調整','Ver.'+VERSION+' — 強化・成長の保存エラー修正')]:
  s=change(s,a,b)
 return s

def build(repo,oldzip,out):
 rel=out/'releases'/VERSION
 rel.mkdir(parents=True,exist_ok=True)
 web=(repo/'game.html').read_bytes()
 old=(repo/'releases'/OLD/'launcher-game.html').read_bytes()
 assert digest(web)==BASE_WEB and digest(old)==BASE_LAUNCHER and digest(oldzip.read_bytes())==BASE_ZIP
 meta=json.loads((repo/'latest.json').read_text())
 assert meta['version']==OLD and meta['sha256']==BASE_LAUNCHER
 public=version_text(patch(web.decode()))
 codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
 source=version_text(patch(codec['unpack_launcher'](old.decode())))
 packed=codec['pack'](source,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
 assert codec['unpack_launcher'](packed)==source
 compact=packed.encode()
 assert len(compact)<=4*1024**2,len(compact)
 print('HTML',len(public.encode()),len(compact),flush=True)
 for target in (out/'game.html',rel/'game.html'):target.write_text(public)
 (rel/'launcher-game.html').write_bytes(compact)
 notes={n:(HERE/n).read_bytes() for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md')}
 for n,data in notes.items():(rel/n).write_bytes(data)
 with ZipFile(oldzip) as before,ZipFile(rel/ZIP,'w',ZIP_DEFLATED,compresslevel=9) as after:
  assert before.read('game.html')==old
  for info in before.infolist():
   after.writestr(info,compact if info.filename=='game.html' else notes.get(info.filename,before.read(info)))
  for n,data in notes.items():after.writestr(f'releases/{VERSION}/{n}',data)
 with ZipFile(oldzip) as before,ZipFile(rel/ZIP) as after:
  assert all(before.getinfo(n).CRC==after.getinfo(n).CRC for n in before.namelist() if n!='game.html' and n not in notes)
 meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=digest(compact))
 (out/'latest.json').write_text(json.dumps(meta,indent=2)+'\n')
 archive=(repo/'archive.html').read_text()
 row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
 added=re.sub(r'\d+\.\d+ MB',f'{(rel/ZIP).stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
 (out/'archive.html').write_text(change(archive,row,added+'\n'+row.replace(' ・ 現行配布','')))
 print('SHA-256',digest(public.encode()),digest(compact),digest((rel/ZIP).read_bytes()),flush=True)

if __name__=='__main__':build(*(Path(v).resolve() for v in sys.argv[1:]))
