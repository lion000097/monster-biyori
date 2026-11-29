import json,re,runpy,sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))

HERE=Path(__file__).resolve().parent
OLD='1.26.20'
VERSION='1.26.21'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='9d4377800c93f5e95ca6d70b4c558c5c6fa5ae16104f1ed22f85c1d18d1c49dc'
BASE_LAUNCHER='ca4f5a20213e7f6ed187e1b43ed3b218ade3088eba79a87fd6e9d5da3299a5be'
BASE_ZIP='93dcb2f02944eebbde2b4ea96f8b0a2af5b1d07a7064384b2b18416dd02c6c98'

def digest(data):return sha256(data).hexdigest()

from facility import patch as facility
from progression import patch as progression, once as change

def version_text(s):
 for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),('Ver.'+OLD+' |','Ver.'+VERSION+' |'),
             ('Ver.'+OLD+' — カフェ・お店・診療所・素材博物館の調整','Ver.'+VERSION+' — 世界樹の成長と強化費の調整')]:
  s=change(s,a,b)
 return s

def patch(s):
 s=progression(facility(s))
 # Older 1.25.5 migration must use its own curve, once, before this release's migration.
 return change(s,'next=villageThreshold(level);','next=beforeTreePace60h(level);')

def launcher_patch(s,w):
 new=w[w.index('// Standard 4x campaign target:'):w.index('function monsterLevelNeed135(level)')]
 edits=[
 ("costUpgrade=function(e){return Math.round(standardUpgradeCost(e)*facilityConcentration(e.type,true)*(1-ranchAid(Se.villageLv).discount))};",
 """costUpgrade=function(e){
 const premium=facilityConcentration(e.type,true);
 const slope=e.type==='clinic'?1/3:e.type==='gallery212'?1/5:1;
 const effectiveLevel=10+(e.level-10)*slope;
 const quote=slope<1&&e.level>10?{...e,level:effectiveLevel}:e;
 return Math.round(standardUpgradeCost(quote)*premium*(1-ranchAid(Se.villageLv).discount));
 };"""),
 ('function monsterLevelNeed135(e){',new+'function monsterLevelNeed135(e){'),
 ('migrateTreePace1255(Se);loadBarn(Se);','migrateTreePace1255(Se);migrateTreePace60h(Se);loadBarn(Se);'),
 ('worldTreePace1255:true,guildPricesUpdated:true,','worldTreePace1255:true,worldTreePace60h:true,guildPricesUpdated:true,'),
 ('const o=wc(t),i=villageThreshold(t);','const o=wc(t),i=beforeTreePace60h(t);')]
 for a,b in edits:s=change(s,a,b)
 return version_text(s)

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
 source=launcher_patch(codec['unpack_launcher'](old.decode()),public)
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
