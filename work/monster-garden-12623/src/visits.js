const gardenOptions = [
  {key:'flowers',name:'花の植え替え',cost:1000000,bit:1,detail:'白い野花に、桃色・藤色の花房が加わる'},
  {key:'lights',name:'夜の足元灯',cost:3000000,bit:2,detail:'日が暮れると石縁の二灯がともる'},
  {key:'play',name:'芝生の遊び場',cost:8000000,bit:4,detail:'二匹の追いかけっこが、輪から八の字に変わる'}
];
function gardenOwned() { return (state?.gardenImprovements||0)&7; }
function gardenPanel() {
  return '<div class="garden-purchases"><p>整備は牧場ごとに各一回。好きな順で選べます。</p>'+gardenOptions.map(o=>{
    const owned=!!(gardenOwned()&o.bit);
    return '<div><button type="button" data-garden-buy="'+o.key+'" '+(owned||state.coins<o.cost?'disabled':'')+'>'+o.name+'　'+(owned?'整備済み':o.cost/10000+'万G')+'</button><small>'+o.detail+'</small></div>';
  }).join('')+'</div>';
}
function buyGardenOption(site,key) {
  const o=gardenOptions.find(v=>v.key===key);
  if(!o||site?.type!=='monsterGarden'||!state.buildings.includes(site)||!maySave12556()||!Number.isFinite(state.coins)||state.coins<o.cost||(gardenOwned()&o.bit))return false;
  ensureEconomy();
  const old=state.gardenImprovements,expense=state.economy.expense,balance=state.coins;
  state.gardenImprovements=gardenOwned()|o.bit;state.coins-=o.cost;bookExpense(o.cost);
  if(!save(true)){
    if(old===undefined)delete state.gardenImprovements;else state.gardenImprovements=old;
    state.coins=balance;state.economy.expense=expense;return false;
  }
  renderUI(true);toast(o.name+'を整備しました','success');return true;
}
document.addEventListener('click',e=>{
  const button=e.target.closest('[data-garden-buy]');
  if(button&&!button.disabled)buyGardenOption(menuBuilding,button.dataset.gardenBuy);
});
specialNames.monsterGarden='庭園の整備';
const gardenVisitRules={};
for (const [type,wait,stay,max] of [
  ['dewLeaf',44,3.1,1],['nutRun',43,3.6,1],['sunTiles',48,3.3,1],['palaceFootlight',64,2.4,1],
  ['shiroMosaic',55,3.0,1],['silhouetteBox',50,4.4,2],['monsterGarden',56,6.3,2]
])gardenVisitRules[type]={people:['monster'],min:1,max,wait,stay};
Object.assign(townSceneRules,gardenVisitRules);
Object.assign(townSceneActs,{dewLeaf:'葉先の雫をのぞいている',nutRun:'木の実をちょんと押している',sunTiles:'木の札を一枚めくっている',palaceFootlight:'足元の灯りを眺めている',shiroMosaic:'しろガオのモザイクをのぞいている',silhouetteBox:'小窓の切り絵を眺めている',monsterGarden:'庭園の芝生でひと休み'});
// Only one new scenic encounter can start in a town at a time. Individual sites also keep the normal venue cooldown.
let gardenRoundState=null, gardenNextRound=0, gardenActive=null;
function gardenCell(b,depth,face=b.facing) {
  const i=validFacing(face),x=b.x,y=b.y;
  return [[x+1,y+3-depth],[x+depth,y+1],[x+2,y+depth],[x+3-depth,y+2]][i];
}
function gardenAlong(face){return validFacing(face)<2?.375:.625;}
function gardenRoadKind(b){const p=gardenCell(b,-1);return isPath(...p)?roadSurface(...p):'white';}
function gardenRoadAt(b,x,y){return [0,1].some(d=>{const p=gardenCell(b,d);return p[0]===x&&p[1]===y;});}
function gardenStreetPoints(site){
  return site.type==='monsterGarden'?entranceRoads(site):ranchSiteRoads124(site);
}
function startGardenVisit(v){
  if(gardenRoundState!==state){gardenRoundState=state;gardenNextRound=0;gardenActive=null;}
  if(townSceneSeconds<gardenNextRound||gardenActive?.members.length)return;
  const s=v.site,type=s.type,rule=gardenVisitRules[type];
  if(type==='palaceFootlight'&&!gardenNight())return;
  let doors=gardenStreetPoints(s);if(!doors.length)return;
  if(type==='silhouetteBox'){
    const d=validFacing(s.facing),sides=[doors.filter(p=>p[d%2?0:1]===(d%2?s.x:s.y)-1),doors.filter(p=>p[d%2?0:1]===(d%2?s.x+s.w:s.y+s.h))].filter(a=>a.length);
    if(sides.length)doors=rnd(sides);
  }
  const max=rule.max===2&&Math.random()<(type==='monsterGarden'?.34:.42)?2:1;
  const chosen=townScenePeople(v,townStreetRoutes(doors,type==='monsterGarden'?5:3),rule,1,max);
  if(!chosen.length)return;
  const chase=type==='monsterGarden'&&chosen.length===2&&Math.random()<.47;
  gardenActive=v;gardenNextRound=townSceneSeconds+12+Math.random()*12;
  v.mode='visit';v.running=false;v.elapsed=0;v.gardenChase=chase;v.gardenPlaying=false;
  for(const item of chosen){
    const m=townJoin(v,item.actor,item.route);
    if(!m)continue;
    m.gardenAction=type==='monsterGarden'?(chase?'chase':Math.random()<.55?'sniff':'nap'):type;
    if(type==='sunTiles')m.card=Math.floor(Math.random()*3);
  }
}
function gardenTrack(site,slot,t,play){
  const a=t*Math.PI*2-slot*.85;
  return townLocalPoint(site,.51+.245*Math.sin(a),.48+(play?.18*Math.sin(2*a):.17*Math.cos(a)));
}
function enterGarden(m,walk){
  const b=m.venue.site,door=m.door,slot=m.slot;
  let via=[],seat;
  if(b.type==='monsterGarden'){
    via=[townLocalPoint(b,.375,.94),townLocalPoint(b,.375,.685),townLocalPoint(b,.375,.495)];
    seat=m.gardenAction==='chase'?gardenTrack(b,slot,0,!!(gardenOwned()&4)):
      m.gardenAction==='sniff'?townLocalPoint(b,slot?.76:.25,.33):townLocalPoint(b,slot?.62:.53,.56);
  }else{
    const mx=b.x+(b.w-1)/2,my=b.y+(b.h-1)/2;
    const normal=door[0]<b.x?[1,0]:door[0]>=b.x+b.w?[-1,0]:door[1]<b.y?[0,1]:[0,-1];
    const center=[Math.max(b.x-.49,Math.min(b.x+b.w-.51,door[0])),Math.max(b.y-.49,Math.min(b.y+b.h-.51,door[1]))];
    const pair=b.type==='silhouetteBox'&&m.venue.members.length===2;
    if(pair){
      const same=m.venue.members.every(other=>other.door[0]===door[0]&&other.door[1]===door[1]);
      if(same){center[0]+=(slot?.32:-.32)*normal[1];center[1]+=(slot?.32:-.32)*normal[0];}
    }
    seat=[center[0]-.12*normal[0],center[1]-.12*normal[1]];
    m.look=[mx,my];
  }
  walk.points=via.concat([seat]);walk.out=via.slice().reverse().concat([[...door]]);
  m.seat=seat;m.walk=walk;m.phase='enter';
}
function gardenUse(m,dt){
  const v=m.venue,b=v.site,action=m.gardenAction;
  if(b.type==='sunTiles'&&!m.turned&&m.stay>=1.24){
    const cards=gardenCards(b);cards[m.card]=(cards[m.card]+1)%3;m.turned=true;
  }
  if(b.type!=='monsterGarden')return false;
  if(action==='sniff')m.actor.act='花に鼻を近づけている';
  if(action==='nap')m.actor.act='芝生に寝そべっている';
  if(action!=='chase')return false;
  if(v.members.length<2||v.members.some(o=>o.phase==='exit')||m.age>25){townLeave(m);return true;}
  if(!v.members.every(o=>o.phase==='use'))return true;
  if(!v.gardenPlaying){v.gardenPlaying=true;v.gardenAt=townSceneSeconds;v.playPattern=!!(gardenOwned()&4);}
  const elapsed=townSceneSeconds-v.gardenAt,duration=4.8;
  const p=gardenTrack(b,m.slot,Math.min(1,elapsed/duration),v.playPattern);
  m.actor.x=p[0];m.actor.y=p[1];m.actor.act=v.playPattern?'芝生で八の字の追いかけっこ':'芝生で仲間と追いかけっこ';
  if(elapsed>=duration){for(const o of v.members.slice())if(o.phase==='use')townLeave(o);}
  return true;
}
function gardenPose(m){
  const b=m.venue.site,t=m.stay,action=m.gardenAction;
  if(action==='chase')return m.venue.gardenPlaying?null:{frame:0,facing:townMotionPose(m.actor).facing};
  if(action==='nap')return {facing:townMotionPose(m.actor).facing,frame:0,grounded:1,heightScale:1-.27*Math.min(1,t/.8),dy:2,icon:t>1.4&&t<4.9?'Zz':''};
  let target=m.look||townLocalPoint(b,m.slot?.83:.21,.24);
  if(action==='nutRun'){
    const p=gardenNutPosition(b,t);target=quietGround(b,[p[0],p[1]+8]);
  }
  const dip=action==='sniff'?Math.max(0,Math.sin(t*3.1)):Math.sin(Math.PI*clamp((t-.28)/1.15,0,1));
  return {facing:quietTurn(m,target),frame:0,heightScale:1-(action==='silhouetteBox'?.02:.095)*dip,dy:Math.round(2*dip),grounded:1};
}
