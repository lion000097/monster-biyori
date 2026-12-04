// Reserve the participants with the same transient lock as street greetings.
let roadSpat19=null,spatCheck19=0,spatOwner19=null;
function spatFree19(m){
 return !m.indoorRest&&!m.expeditionVisit&&!m.expedition&&!morningPoses.has(m)&&leafStop?.monster!==m&&
 !townSceneActors.has(m)&&!welcomeByActor125.has(m)&&!hatSceneVisual126(m)&&!activePostRainHop(m)&&
 !rareDiscovery.covered(m.id)&&!bridgeRise(m.x,m.y)&&freeForPlay(m);
}
function spatClear19(m){
 const p=projectGround(m.x+.5,m.y+.5);
 for(const b of state.buildings){
  const size=buildingOf(b);
  if(b.x+b.y+(size.w+size.h)/2<=m.x+m.y+1)continue;
  const r=plotImageRect(b,size);
  if(r&&p.x>r.x+r.w*.13&&p.x<r.x+r.w*.87&&p.y-6>r.y+r.h*.12&&p.y-24<r.y+r.h*.8)return false;
 }
 return true;
}
function releaseSpat19(){
 if(!roadSpat19)return;
 for(const m of roadSpat19.pair)if(greetings.get(m)?.spat19===roadSpat19)greetings.delete(m);
 roadSpat19=null;
}
function updateRoadSpat19(){
 if(spatOwner19!==state){releaseSpat19();spatOwner19=state;spatCheck19=townSpeechMs+18000}
 const asleep=phase213(state.hour)==='sleep';
 if(roadSpat19){
  if(asleep||townSpeechMs-roadSpat19.at>=spatLength19||roadSpat19.pair.some((m,i)=>!state.monsters.includes(m)||!spatFree19(m)||greetings.get(m)?.spat19!==roadSpat19||Math.hypot(m.x-roadSpat19.xy[i][0],m.y-roadSpat19.xy[i][1])>.1))releaseSpat19();
  return;
 }
 if(asleep||townSpeechMs<spatCheck19||document.hidden||backgroundStepping12651||(state.starterGuide&&state.starterGuide!=='done')||state.battle||buildMode||moveMode!=null||terrainMode||clearMode||document.querySelector('dialog[open]'))return;
 spatCheck19=townSpeechMs+1600;
 const candidates=state.monsters.filter(m=>!greetings.has(m)&&spatFree19(m));
 for(let i=0;i<candidates.length;i++)for(let j=i+1;j<candidates.length;j++){
  const a=candidates[i],b=candidates[j],dx=b.x-a.x,dy=b.y-a.y;
  if(!a.path?.length&&!b.path?.length)continue;
  const gap=Math.abs(dx-dy)*T;
  if(gap<((SPECIES[a.kind]?.large||SPECIES[b.kind]?.large)?58:44)||gap>83||Math.abs(dx+dy)>2.45||Math.hypot(dx,dy)>2.55)continue;
  if(!residentRoad(Math.round((a.x+b.x)/2),Math.round((a.y+b.y)/2)))continue;
  const other=state.monsters.some(m=>m!==a&&m!==b&&!m.indoorRest&&Math.hypot(m.x-(a.x+b.x)/2,m.y-(a.y+b.y)/2)<1.35);
  if(other||!spatClear19(a)||!spatClear19(b))continue;
  const pair=[a,b];
  roadSpat19={pair,at:townSpeechMs,xy:pair.map(m=>[m.x,m.y])};
  pair.forEach((m,index)=>greetings.set(m,{spat19:roadSpat19,index}));
  spatCheck19=townSpeechMs+105000+Math.random()*60000;
  return;
 }
}
function streetPose19(o){
 const g=greetings.get(o);
 if(!g?.spat19)return null;
 const other=g.spat19.pair[1-g.index],dx=other.x-o.x,dy=other.y-o.y;
 return spatPose19(townSpeechMs-g.spat19.at,g.index,townTravelFacing(dx,dy,-1),Math.sign(dx-dy));
}
