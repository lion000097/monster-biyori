import json,re,runpy,sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from web_patch import patch,change

HERE=Path(__file__).resolve().parent
OLD='1.26.18'
VERSION='1.26.19'
ZIP=f'monster-biyori-{VERSION}.zip'
BASE_WEB='c360398e26407c7262315e7d445d734537d146cf4c625b879384a8893bb92eab'
BASE_LAUNCHER='9865c3637ba06851cf313463d12041936731135f1f068c25c291220cc36588f8'
BASE_ZIP='a2694c830680e37e7507531b719259a8b668858701e72f098d752caf1c050dd9'

def digest(data):return sha256(data).hexdigest()

def translate_code(code,replacements):
 return re.sub(r'\b(?:'+ '|'.join(map(re.escape,replacements)) +r')\b',lambda m:replacements[m[0]],code)

def version_text(s):
 for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),('Ver.'+OLD+' |','Ver.'+VERSION+' |'),
             ('Ver.'+OLD+' — 施設・装飾9種の更新と3種の廃止','Ver.'+VERSION+' — 施設7種の設置数と強化の調整')]:
  s=change(s,a,b)
 return s

def launcher_patch(s,w):
 helpers=w[w.index('const concentratedLimits='):w.index('function visitTick(silent){')]
 springs=w[w.index('function springPower('):w.index('function hatchEggs(){const spring')]
 codes=translate_code(helpers+springs,{'state':'Se','facilityCapsAtTree20_12547':'Gi','countCap211':'Pi'})
 edits=[
 ('function visitTick(e){',codes+'function visitTick(e){'),
 ('facilityCountCap193=function(e,t=Se.villageLv){',"""facilityCountCap193=function(e,t=Se.villageLv){
 if(e==='tower'||e==='palace')return t<Q[e].unlock?0:concentratedLimits[e];
 if(Object.hasOwn(concentratedLimits,e))return Math.min(concentratedLimits[e],Pi(e,t));"""),
 ('Math.round(standardUpgradeCost(e)*(1-ranchAid(Se.villageLv).discount))','Math.round(standardUpgradeCost(e)*facilityConcentration(e.type,true)*(1-ranchAid(Se.villageLv).discount))'),
 ("l=buildingLevel('tower');let d=Math.min(.86", "l=landmarkPower('tower');let d=Math.min(.86"),
 ("Math.round((7+i*4+s*8+l*3)*n.guest","Math.round((7+i*4+s*8+landmarkVisitSpend(l))*n.guest"),
 ("let t=40+Se.monsters.length*7+buildingLevel('tower')*35;const n=gainCoins(t);gainFame1256(1+buildingLevel('tower')*.4);",
  "const tour=landmarkPower('tower'),t=40+Se.monsters.length*7+Math.round(tour*35);const n=gainCoins(t);gainFame1256(1+tour*.4);"),
 ("l=buildingLevel('spring'),d=buildingLevel('tower');townHarvest(t)","l=springPower(),d=landmarkPower('tower');townHarvest(t)"),
 ("gainFame1256(d*.008+(Se.monsters.length>0?.003:0))","gainFame1256(d*.008+landmarkPower('palace')*.028+(Se.monsters.length>0?.003:0))"),
 ("buildingLevel('park')*3+buildingLevel('tower')*4","buildingLevel('park')*3+landmarkPower('tower')*4"),
 ("function hatchEggs(){for(let e=Se.eggs.length-1;e>=0;e--){let t=Se.eggs[e];t.time+=(1+(buildingLevel('spring')?0.08*buildingLevel('spring'):0))*.80;",
  "function hatchEggs(){const spring=springPower();for(let e=Se.eggs.length-1;e>=0;e--){let t=Se.eggs[e];t.time+=(1+.08*spring)*.80;"),
 ("const n=Se.buildings.filter(n=>$d[n.type]&&!t.has(n.id)&&homeHasRoom12545(e,n));",
  "const n=Se.buildings.filter(n=>$d[n.type]&&(!t.has(n.id)||e.job==='explore'&&n.type==='expeditionOffice')&&homeHasRoom12545(e,n));"),
 ("function museumSlots213(e){return 3+Math.floor(Math.max(0,e.level-1)/2)}",
  re.search(r'function museumSlots213\(b\)\{[^}]+\}',w)[0]),
 ("function guildOrderBonus(e){return Math.min(20,Math.max(0,e-1)*2)}",
  re.search(r'function guildOrderBonus\(level\)\{[^}]+\}',w)[0]),
 ("*expeditionStaffBoost135()/(1-workingSupport('travelOutfitter')/100)", "*expeditionStaffBoost135()*(1+expeditionOfficeBoost())/(1-workingSupport('travelOutfitter')/100)"),
 ("()=>mailPostcard(e):undefined","()=>mailPostcard(e,o.level):undefined"),
 ("function mailPostcard(e){","function mailPostcard(e,level=1){"),
 ("count:(n?.count||0)+1,day:Se.day,sender:e.name","count:(n?.count||0)+postalCopies(level),day:Se.day,sender:e.name"),
 ("注文報酬はLv.ごとに2%ずつ、最大20%増えます。","注文報酬は設置上限の変更に合わせて伸び幅が上がり、最大40%増えます。"),
 ("🏰 来客・評判・お宝発見率が大きく上昇","🏰 強化すると観光客の支出・評判アップ"),
 (",n=buildingLevel('tower');const maxGuests=",",n=landmarkVisitSpend();const maxGuests="),
 ("const baseSpend=(e,t)=>7+e*4+t*8+n*3;","const baseSpend=(e,t)=>7+e*4+t*8+n;"),
 ]
 for a,b in edits:s=change(s,a,b)
 # Reuse the reviewed browser calculations in the launcher menu, using its existing bindings.
 w=w[w.index('function buildingUpgradePreview('):]
 def preview(begin,end):
  p=w[w.index(begin):w.index(end)]
  p=p.replace('building.id','e.id')
  if begin=="    case 'spring':": p=p.replace('const a=springPower(),b=springPower(e.id)','const a=springPower(),afterSpring=springPower(e.id)').replace('+.08*b','+.08*afterSpring').replace(',b*rate',',afterSpring*rate')
  return translate_code(p,{'state':'Se','type':'o','time':'f','note':'d'})
 a=re.search(r"case'spring':ranch\('たまご1個の孵化進行'.*?(?=case'cafe':case'inn':)",s)
 assert a
 s=change(s,a[0],preview("    case 'spring':","    case 'cafe':"))
 a=re.search(r"case'treasureMuseum213':local\('この展示館のお宝展示枠'.*?(?=\}const u='強化時の報酬)",s)
 assert a
 s=change(s,a[0],preview("    case 'expeditionOffice':","    // The hut and stall"))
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
