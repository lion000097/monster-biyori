import json,re,runpy,sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from patch import patch,once as change

HERE=Path(__file__).resolve().parent
OLD='1.26.19'
VERSION='1.26.20'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='0f1037783d1d1b3a0be1f35549a3a30231693bf86d03854c5b649885f5c2aa3b'
BASE_LAUNCHER='87306767013d2b6aed6a75f6fef0b69da950e0b94c0657398979c0516e93ecc4'
BASE_ZIP='29a503ffa0283d03996d9d8e20d0fc7c6d2ec5c3d7c54043c54b7d76d7af7d87'

def digest(data):return sha256(data).hexdigest()

def translate_code(code,replacements):
 return re.sub(r'\b(?:'+ '|'.join(map(re.escape,replacements)) +r')\b',lambda m:replacements[m[0]],code)

def version_text(s):
 for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),('Ver.'+OLD+' |','Ver.'+VERSION+' |'),
             ('Ver.'+OLD+' — 施設7種の設置数と強化の調整','Ver.'+VERSION+' — カフェ・お店・診療所・素材博物館の調整')]:
  s=change(s,a,b)
 return s

def launcher_patch(s,w):
 helpers=w[w.index('function townServicePower('):w.index('function visitTick(silent){')]
 edits=[
 ('postOffice:2,spring:3};','postOffice:2,spring:3,cafe:3,shop:5,clinic:2,gallery212:2};'),
 ('function visitTick(e){',translate_code(helpers,{'state':'Se'})+'function visitTick(e){'),
 ("3+buildingLevel('inn')*2+buildingLevel('cafe')","3+buildingLevel('inn')*2+Math.floor(townServicePower('cafe'))"),
 ("s=buildingLevel('cafe'),l=landmarkPower","s=townServicePower('cafe'),l=landmarkPower"),
 ("Math.random()>.22)?rnd(d):null","Math.random()>.22)?destinationShop(d):null"),
 ("for(const e of Se.monsters){e.energy=clamp","const clinic=townServicePower('clinic');for(const e of Se.monsters){e.energy=clamp"),
 ("buildingLevel('clinic')*.32","clinic*.32"),
 ("buildingLevel('clinic')*.35","clinic*.35"),
 ("buildingLevel('clinic')*.08","clinic*.08"),
 ("if(buildingLevel('cafe')&&Se.food>=1){Se.food-=1;gainCoins(buildingLevel('cafe')*4)}",
  "const cafe=townServicePower('cafe');if(cafe&&Se.food>=1){Se.food-=1;gainCoins(Math.round(cafe*4))}"),
 ("t=buildingLevel('gallery212'),n=buildingLevel('sanctuary212')","t=townServicePower('gallery212'),n=buildingLevel('sanctuary212')"),
 ("t=buildingLevel('cafe'),n=landmarkVisitSpend()","t=townServicePower('cafe'),n=landmarkVisitSpend()"),
 ("const maxGuests=(e,t)=>Math.min(lt,3+2*e+t);","const maxGuests=(e,t)=>Math.min(lt,3+2*e+Math.floor(t));"),
 ("s=t+(o==='cafe'?1:0);compare('牧場","s=o==='cafe'?townServicePower('cafe',e.id):t;compare('牧場"),
 ("if(o==='cafe')ranch('観光時のカフェ追加収入',e=>e*4,'G');","if(o==='cafe')compare('観光時のカフェ追加収入',Math.round(t*4),Math.round(s*4),'G');"),
 ("case'clinic':ranch('仲間の体力回復'+f,e=>e*.32);ranch('職員の疲労軽減'+f,e=>e*.35);ranch('職員の士気回復'+f,e=>e*.08);break;",
  "case'clinic':{const a=townServicePower(o),b=townServicePower(o,e.id);compare('仲間の体力回復'+f,a*.32,b*.32);compare('職員の疲労軽減'+f,a*.35,b*.35);compare('職員の士気回復'+f,a*.08,b*.08);break;}"),
 ("ranch('素材博物館の評判'+f,e=>fameAward1256(e*.010),'pt');","compare('素材博物館の評判'+f,fameAward1256(townServicePower(o)*.010),fameAward1256(townServicePower(o,e.id)*.010),'pt');"),
 ]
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
