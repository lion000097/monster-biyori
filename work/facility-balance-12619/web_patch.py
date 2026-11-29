from pathlib import Path
import sys

def change(s,a,b):
    n=s.count(a)
    if n!=1: raise ValueError(f'Patch anchor count {n}: {a[:140]}')
    return s.replace(a,b,1)

def patch(s):
    edits=[
    ('facilityCountCap193=function(type,lv=state.villageLv){','''facilityCountCap193=function(type,lv=state.villageLv){
 if(type==='tower'||type==='palace')return lv<B[type].unlock?0:type==='tower'?2:1;
 const reduced=type==='guild212'?1:type==='spring'?3:['expeditionOffice','treasureMuseum213','postOffice'].includes(type)?2:null;
 if(reduced!==null)return Math.min(reduced,countCap211(type,lv));'''),
    (''' return Math.round(standardUpgradeCost(building)*(1-ranchAid(state.villageLv).discount));''',
    ''' const premium=facilityConcentration(building.type,true);
 // Keep standardUpgradeCost at the historical rate for existing investments.
 // applyFacilityUpgradeStep1255 records the difference against actual spending.
 return Math.round(standardUpgradeCost(building)*premium*(1-ranchAid(state.villageLv).discount));'''),
    ('''function visitTick(silent){''','''// Keep the old contribution of already placed observatories. The upgrade
// bonus applies to the best two. A palace's benefit comes from the best one.
const concentratedLimits={tower:2,palace:1,guild212:1,expeditionOffice:2,treasureMuseum213:2,postOffice:2,spring:3};
function formerFacilityLimit(type){
 return state.villageLv>=20?facilityCapsAtTree20_12547[type]:countCap211(type,state.villageLv);
}
function facilityConcentration(type,price=false){
 const limit=concentratedLimits[type];
 if(!limit)return 1;
 const copies=price?countBuildings(type):0;
 const floor=copies>limit?1:type==='tower'?1.25:type==='palace'?1.35:1;
 return Math.max(floor,formerFacilityLimit(type)/Math.max(limit,copies));
}
function bestFacilityLevel(type,nextId=null){
 let best=0;
 for(const b of state.buildings)if(b.type===type)best=Math.max(best,b.level+Number(b.id===nextId));
 return best;
}
function expeditionOfficeBoost(nextId=null){
 return Math.min(.30,Math.max(0,bestFacilityLevel('expeditionOffice',nextId)-1)*.004*facilityConcentration('expeditionOffice'));
}
function postalCopies(level){
 return 1+Math.min(8,Math.floor(Math.max(0,level-1)*facilityConcentration('postOffice')/10));
}
function landmarkPower(type,nextId=null){
 let total=0, first=0, second=0;
 for(const b of state.buildings){
  if(b.type!==type)continue;
  const lv=b.level+Number(b.id===nextId);
  total+=lv;
  if(lv>first){second=first;first=lv;}
  else if(lv>second)second=lv;
 }
 const ratio=facilityConcentration(type);
 return type==='palace'?(Math.min(20,Math.max(0,first-1))+Math.max(0,first-21)*.5)*Math.sqrt(ratio):
  total+(Math.max(0,first-1)+Math.max(0,second-1))*(ratio-1);
}
function landmarkVisitSpend(tower=landmarkPower('tower'),palace=landmarkPower('palace')){
 return tower*3+palace*2;
}
function visitTick(silent){'''),
    ('''cafe=buildingLevel('cafe'),tower=buildingLevel('tower');
 let chanceVisit''','''cafe=buildingLevel('cafe'),tower=landmarkPower('tower');
 let chanceVisit'''),
    ('''(7+inn*4+cafe*8+tower*3)*season.guest''','''(7+inn*4+cafe*8+landmarkVisitSpend(tower))*season.guest'''),
    ('''let bonus=40+state.monsters.length*7+buildingLevel('tower')*35;const earned=gainCoins(bonus);gainFame1256(1+buildingLevel('tower')*.4);''',
    '''const tour=landmarkPower('tower'),bonus=40+state.monsters.length*7+Math.round(tour*35);const earned=gainCoins(bonus);gainFame1256(1+tour*.4);'''),
    ('''lab=buildingLevel('lab'),spring=buildingLevel('spring'),tower=buildingLevel('tower');
townHarvest''','''lab=buildingLevel('lab'),spring=buildingLevel('spring'),tower=landmarkPower('tower');
townHarvest'''),
    ('''gainFame1256(tower*.008+(state.monsters.length>0?.003:0));''','''gainFame1256(tower*.008+landmarkPower('palace')*.028+(state.monsters.length>0?.003:0));'''),
    ('''buildingLevel('park')*3+buildingLevel('tower')*4''','''buildingLevel('park')*3+landmarkPower('tower')*4'''),
    ('''    case 'tower':
      ranch('展望台の評判'+time,n => fameAward1256(n*.008),'pt');
      ranch('自動遠征への加算'+time,n => n*.056,'pt');
      ranch('4日ごとの旅人収入（展望台分）',n => n*35,'G');
      break;''','''    case 'tower': {
      const now=landmarkPower(type),after=landmarkPower(type,building.id);
      compare('展望台の評判'+time,fameAward1256(now*.008),fameAward1256(after*.008),'pt');
      compare('自動遠征への加算'+time,now*.056,after*.056,'pt');
      compare('4日ごとの旅人収入（展望台分）',Math.round(now*35),Math.round(after*35),'G');
      note='Lv.の高い2軒の強化効果が、減らした設置枠に応じて上がります。以前からある3軒目以降の従来の効果は残ります。';
      break;
    }
    case 'palace': {
      const now=landmarkPower(type),after=landmarkPower(type,building.id);
      compare('宮殿の評判'+time,fameAward1256(now*.028),fameAward1256(after*.028),'pt');
      compare('観光客の基本支出（宮殿分）',now*2,after*2,'G');
      note='いちばん高い宮殿1軒の効果が適用され、Lv.22以降は伸び幅が半分になります。旅人の支出は季節・天気・研究で変わります。';
      break;
    }'''),
    ('''const inn = buildingLevel('inn'), cafe = buildingLevel('cafe'), tower = buildingLevel('tower');
      const maxGuests''','''const inn = buildingLevel('inn'), cafe = buildingLevel('cafe'), landmarks = landmarkVisitSpend();
      const maxGuests'''),
    ('''const baseSpend=(i,c)=>7+i*4+c*8+tower*3;''','''const baseSpend=(i,c)=>7+i*4+c*8+landmarks;'''),
    ('''    // Palace, hut and stall award ranch progress when upgraded. Their level
    // has no separate recurring effect.''','''    // The hut and stall award ranch progress when upgraded.'''),
    ('''effect:'🏰 来客・評判・お宝発見率が大きく上昇' ''','''effect:'🏰 強化すると観光客の支出・評判アップ' '''),
    ]
    edits[-1]=tuple(x.rstrip() for x in edits[-1])
    edits.extend([
      ('function hatchEggs(){for(let i=state.eggs.length-1;i>=0;i--){let egg=state.eggs[i];egg.time+=(1+(buildingLevel('"'"'spring'"'"')?0.08*buildingLevel('"'"'spring'"'"'):0))*.80;',
       '''// Scale the late-game contribution of the capped springs without taking
// away incubation or discovery progress from towns with legacy springs.
function springPower(nextId=null){
 let total=0,first=0,second=0,third=0;
 for(const b of state.buildings){
  if(b.type!=='spring')continue;
  const lv=b.level+Number(b.id===nextId);total+=lv;
  if(lv>first){third=second;second=first;first=lv;}
  else if(lv>second){third=second;second=lv;}
  else if(lv>third)third=lv;
 }
 const oldCap=state.villageLv>=20?facilityCapsAtTree20_12547.spring:countCap211('spring',state.villageLv);
 return Math.max(total,(first+second+third)*oldCap/3);
}
function hatchEggs(){const spring=springPower();for(let i=state.eggs.length-1;i>=0;i--){let egg=state.eggs[i];egg.time+=(1+.08*spring)*.80;'''),
      ('spring=buildingLevel("spring"),tower=landmarkPower("tower");'.replace('"',"'"),
       "spring=springPower(),tower=landmarkPower('tower');"),
      ('''    case 'spring':
      ranch('たまご1個の孵化進行'+time,n => (1+.08*n)*.80);
      ranch('泉のたまご発見の進行'+time,n => n*(.45+state.monsters.length*.025)*.70);
      note = '今の放牧数で計算しています。泉の発見ゲージが85に達すると、空き枠にたまごが届きます。';
      break;''','''    case 'spring': {
      const a=springPower(),b=springPower(building.id),rate=(.45+state.monsters.length*.025)*.70;
      compare('たまご1個の孵化進行'+time,(1+.08*a)*.80,(1+.08*b)*.80);
      compare('泉のたまご発見の進行'+time,a*rate,b*rate);
      note = '世界樹が育つと最大3軒でも従来と同等のペースになるよう補正します。従来の泉の効果を下回ることはありません。';
      break;
    }'''),
      ('function museumSlots213(b){return 3+Math.floor(Math.max(0,b.level-1)/2)}',
       "function museumSlots213(b){return 3+Math.floor(Math.max(0,b.level-1)*Math.max(2,facilityConcentration('treasureMuseum213'))/2)}"),
      ('  const open=state.buildings.filter(b=>officeJobs[b.type]&&!claimed.has(b.id)&&homeHasRoom12545(worker,b));'.lstrip(),
       "const open=state.buildings.filter(b=>officeJobs[b.type]&&(!claimed.has(b.id)||worker.job==='explore'&&b.type==='expeditionOffice')&&homeHasRoom12545(worker,b));"),
      ("if (next%2===0 && next<99) note = '次に展示枠が増えるのはLv.'+(next+1)+'です。';",
       "note = '以前より1回の強化で展示枠が多く増えます。';"),
    ])
    edits.extend([
      ("function guildOrderBonus(level){return Math.min(20,Math.max(0,level-1)*2)}",
       "function guildOrderBonus(level){const r=facilityConcentration('guild212');return Math.min(20+Math.min(20,(r-1)*4),Math.max(0,level-1)*2*Math.min(2,r))}"),
      ("注文報酬はLv.ごとに2%ずつ、最大20%増えます。","注文報酬は設置上限の変更に合わせて伸び幅が上がり、最大40%増えます。"),
      ("*expeditionStaffBoost135()/(1-workingSupport('travelOutfitter')/100)",
       "*expeditionStaffBoost135()*(1+expeditionOfficeBoost())/(1-workingSupport('travelOutfitter')/100)"),
      ("()=>mailPostcard(g):undefined","()=>mailPostcard(g,site.level):undefined"),
      ("function mailPostcard(guest){","function mailPostcard(guest,level=1){"),
      ("count:(previous?.count||0)+1,day:state.day,sender:guest.name",
       "count:(previous?.count||0)+postalCopies(level),day:state.day,sender:guest.name"),
      ("    case 'treasureMuseum213':",'''    case 'expeditionOffice':
      compare('自動遠征の速度ボーナス',expeditionOfficeBoost()*100,expeditionOfficeBoost(building.id)*100,'%');
      note='一番Lv.の高い遠征所を適用します。探検担当の市民による加算は別です。';
      break;
    case 'postOffice':
      local('投函1回のはがき枚数',postalCopies,'通');
      break;
    case 'treasureMuseum213':'''),
    ])
    for a,b in edits: s=change(s,a,b)
    return s

if __name__=='__main__': Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
