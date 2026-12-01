// Read only live scene records. A stale saved speech line must not invent
// a destination and merely looking at a monster must not create an AI timer.
function watchActivity12647(monster){
  const live=site=>site&&STATE.buildings.includes(site)&&CAT[site.type]?.name;
  const indoors=monster.indoorRest&&STATE.buildings.find(b=>b.id===monster.indoorRest.buildingId);
  if(live(indoors))return live(indoors)+'で寝てる';
  const moving=name=>name+'に向かってる';
  const leaving=name=>name+'から出るところ';
  const doing=(name,b,useAct)=>{
    if(useAct&&typeof monster.act==='string'&&monster.act&&!/(へ向かう|へ向かって|へ$|おさんぽ)/u.test(monster.act))return monster.act;
    return ACTIVITIES[b.type]?.[1]??name+'で過ごしてる';
  };
  const member=TOWNACT.get(monster);
  const venue=member?.venue?.site;
  const townName=live(venue);
  if(townName){
    const phase=member.phase;
    if(['exit','back','leave','leaving','depart','return'].includes(phase))return leaving(townName);
    if(['road','enter','approach','walk','gather','queue'].includes(phase))return moving(townName);
    if(phase==='stroll')return '仲間とおさんぽ中';
    return doing(townName,venue,true);
  }
  const scene=ranchSceneVisual124(monster),sceneName=live(scene?.site);
  if(sceneName)return scene.phase==='approach'?moving(sceneName):doing(sceneName,scene.site,scene.phase==='use');
  const timer=TIMERS.get(monster),walk=PLOTS.get(monster),site=walk?.site||timer?.visit?.site||
    (monster.ranchTarget200?STATE.buildings.find(b=>b.id===monster.ranchTarget200):null);
  const name=live(site);
  if(name){
    if(walk?.phase==='exit')return leaving(name);
    if(walk?.phase==='use')return doing(name,site,false);
    return moving(name);
  }
  const pastime=timer?.pastime, shelter=live(pastime?.site);
  if(shelter)return pastime.phase==='approach'?moving(shelter):'軒先で雨宿り中';
  if(pastime?.kind==='chase')return '仲間と追いかけっこ中';
  if(pastime?.kind==='nap')return 'ひと休み中';
  return monster.path?.length?'街をおさんぽ中':'のんびりしてる';
}
const drawWatchBase12647=drawMonsterDetails;
drawMonsterDetails=function(...args){
  const result=drawWatchBase12647(...args);
  const header=$('monsterDetailTitle')?.parentElement;
  const m=DETAIL&&STATE.monsters.find(m=>m.id===DETAIL.id);
  if(!m||!header)return result;
  let line=$('monsterWatch12647');
  if(!line){
    line=document.createElement('p');line.id='monsterWatch12647';
    header.append(line);
  }
  const text='今のようす：'+watchActivity12647(m);
  if(line.textContent!==text)line.textContent=text;
  return result;
};
const followStop12647=$('stopWatch12647');
followStop12647.addEventListener('click',()=>{stopWalkCamera();CANVAS.focus({preventScroll:true});});
const watchStopBase12647=stopWalkCamera;
stopWalkCamera=function(...args){const result=watchStopBase12647(...args);followStop12647.hidden=true;return result;};
const watchStartBase12647=startWalkCamera;
startWalkCamera=function(...args){
  const result=watchStartBase12647(...args);
  if(FOLLOW&&MEDIA?.matches){
    mobileSetPane12521('map');
    CANVAS.focus({preventScroll:true});
  }
  followStop12647.hidden=!FOLLOW;
  return result;
};
