const playRules={
  acornMeadow:{people:['monster'],min:1,max:2,wait:56,stay:8},
  leafBoatBank:{people:['monster'],min:1,max:2,wait:61,stay:8},
  starWalk:{people:['monster'],min:0,max:0,wait:0,stay:0}
};
Object.assign(townSceneRules,playRules);
let lastPlayState=null,nextPlayStart=0;
const playStepDirs=[[1,0],[-1,0],[0,1],[0,-1]];
const playCell=p=>p.map(Math.round);
const playDistance=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);
const playLerp=(a,b,t)=>a+(b-a)*t;
const playSmooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t);};
function playDry(p,site){
  const [x,y]=playCell(p);
  if(x<MIN_X||y<MIN_Y||x>=W||y>=H||!unlocked(x,y)||isPond(x,y)||sceneryAt(x,y))return false;
  const lot=getBuildingAt(x,y);
  return !lot||lot===site||(roadOrnament(lot.type)&&residentRoad(x,y));
}
// A reverse search lets both visitors approach over real, unoccupied land.
// 'prev' always points to an orthogonally adjacent tile, including on concave banks.
function playRoutes(goal,site,limit,allowed=playDry){
  const cell=playCell(goal),nodes=new Map(),queue=[];
  if(!allowed(cell,site))return nodes;
  const root={p:cell,door:cell,prev:null,d:0};
  nodes.set(keyXY(...cell),root);queue.push(root);
  for(let i=0;i<queue.length;i++){
    const n=queue[i];if(n.d>=limit)continue;
    for(const [dx,dy] of playStepDirs){
      const p=[n.p[0]+dx,n.p[1]+dy],key=keyXY(...p);
      if(nodes.has(key)||!allowed(p,site))continue;
      const next={p,prev:n,door:root.p,d:n.d+1};
      nodes.set(key,next);queue.push(next);
    }
  }
  return nodes;
}
function playLeg(actor,goal,nodes){
  const route=townRoute(actor,nodes);
  if(!route)return null;
  return [...route.points,goal.slice()];
}
function eligiblePlayActors(site,center=null){
  const m=buildingOf(site),x=center?center[0]:site.x,y=center?center[1]:site.y;
  return state.monsters.filter(a=>a.x>=x-8&&a.x<=x+m.w+8&&a.y>=y-8&&a.y<=y+m.h+8&&
    townMotionAsset(a)?.motion!=='fish'&&!a.jobTarget211&&!a.jobTask212&&townActorAvailable(a,'monster',site));
}
function playNearest(actors,goal,site,reach){
  if(!actors.some(a=>playDistance([a.x,a.y],goal)<=reach+1))return null;
  const nodes=playRoutes(goal,site,reach);
  let best=null;
  for(const actor of actors){
    const points=playLeg(actor,goal,nodes);
    if(points&&(!best||points.length<best.points.length))best={actor,points,goal};
  }
  return best;
}
function joinPlay(v,choice,role){
  const a=choice.actor,door=ranchTile124(a);
  const m=townJoin(v,a,{door,points:[]});
  if(!m)return null;
  const b=v.site;
  m.role=role;m.phase='approach';m.points=choice.points;m.home=door.slice();
  m.walk={site:b,x:b.x,y:b.y,facing:validFacing(b.facing),door:door.slice(),phase:'enter',depth:b.x+b.y,points:[],out:[]};
  a.facilityDoor=door.slice();plotWalks.set(a,m.walk);
  return m;
}
function departPlay(m){
  if(m.phase==='return')return;
  const a=m.actor,b=m.venue.site,nodes=playRoutes(m.home,b,16);
  const points=playLeg(a,m.home,nodes);
  if(!points){townRelease(m);return;}
  m.points=points;m.phase='return';m.walk.phase='exit';a.act='遊び終わっておさんぽに戻る';
}
function stepPlayLeg(m,dt){
  if(m.points.some(p=>!playDry(p,m.venue.site))){townRelease(m);return;}
  if(!walkPlotLeg(m.actor,m.points,dt*.84))return;
  if(m.phase==='return'){
    townRelease(m);
  }else{
    m.phase='ready';m.walk.phase='use';
    m.actor.act=m.role==='watch'?'向こう岸の葉っぱを見ている':m.role==='launch'?'葉っぱの舟を水に下ろしている':'木の実に鼻を寄せている';
  }
}
function startMeadow(v,actors){
  const s=v.site,start=v.nutU??.28,dir=start>.5?-1:1,end=dir>0?.72:.28;
  const primary=playNearest(actors,townLocalPoint(s,start-dir*.105,.55),s,6);
  if(!primary)return false;
  const mate=playNearest(actors.filter(a=>a!==primary.actor),townLocalPoint(s,start-dir*.08,.37),s,5);
  const first=joinPlay(v,primary,'push');
  if(!first)return false;
  if(mate)joinPlay(v,mate,'catch');
  v.roll={start,end,dir,angle:v.nutAngle||0,at:null};v.nutU=start;
  return true;
}
function setPlayPosition(m,p){
  m.actor.x=p[0];m.actor.y=p[1];
}
function facePlay(m,p,dip=0){
  const pose=townMotionPose(m.actor);
  return {facing:townTravelFacing(p[0]-m.actor.x,p[1]-m.actor.y,pose.facing),frame:0,heightScale:1-dip,dy:Math.round(2*dip),grounded:1};
}
function meadowPlay(v){
  const roll=v.roll,lead=v.members.find(m=>m.role==='push'),mate=v.members.find(m=>m.role==='catch'&&m.phase!=='return');
  if(!roll||!lead||lead.phase==='return'){for(const m of v.members.slice())departPlay(m);return;}
  if(lead.phase!=='ready'||(mate&&mate.phase!=='ready'))return;
  if(roll.at===null)roll.at=townSceneSeconds;
  const t=townSceneSeconds-roll.at,s=v.site,delta=roll.end-roll.start,dir=roll.dir;
  const push=playSmooth((t-.55)/3.05),back=mate?playSmooth((t-4.35)/3.05):0;
  const u=roll.start+delta*(push-back);
  v.nutU=u;v.nutAngle=roll.angle+dir*(push-back)*Math.PI*2.20;
  const giveWay=mate?playSmooth((t-3.63)/.7):0;
  setPlayPosition(lead,townLocalPoint(s,roll.start+delta*push-dir*.105,.55+.17*giveWay));
  lead.actor.act=giveWay>.4?'仲間が押し返すのを見ている':'大きな木の実を押している';
  if(mate){
    const chase=playSmooth((t-.76)/2.85),round=playSmooth((t-2.40)/1.22);
    setPlayPosition(mate,townLocalPoint(s,playLerp(roll.start-dir*.08,roll.end+dir*.105,chase)-delta*back,.37+.18*round));
    mate.actor.act=t<4.35?'転がる木の実を追いかけている':'反対側から木の実を押し返している';
  }
  if(t>=(mate?8.1:4.15)){
    v.roll=null;
    for(const m of v.members.slice())departPlay(m);
  }
}
function waterCourse(b){
  const lanes=bankEdge(b).filter(({w})=>isBoatWater(...w));
  if(!lanes.length)return null;
  // Favor the lane next to the real pile of folded leaves.
  const anchor=townLocalPoint(b,.60,.86);
  lanes.sort((a,c)=>playDistance(a.w,anchor)-playDistance(c.w,anchor));
  const {w,d}=lanes[0],side=[d[1],-d[0]];
  const add=(p,v,n)=>[p[0]+v[0]*n,p[1]+v[1]*n];
  const cast=add(w,d,-.78),launch=add(w,d,-.24);
  let last=w.slice(),cross=0;
  while(isBoatWater(...add(last,d,1))){last=add(last,d,1);cross++;}
  const far=add(last,d,1),opposite=playDry(far,b)&&getBuildingAt(...far)!==b;
  // First cross the pond; then turn parallel to a real, contiguous opposite bank.
  const water=[launch,w.slice()],bank=opposite?[far]:[];
  for(let i=1;i<=cross;i++)water.push(add(w,d,i));
  let longest=[];
  if(opposite)for(const sign of [1,-1]){
    const strip=[];
    for(let i=1;i<=3;i++){
      const wet=add(last,side,sign*i),dry=add(wet,d,1);
      if(!isBoatWater(...wet)||!playDry(dry,b)||getBuildingAt(...dry)===b)break;
      strip.push([wet,dry]);
    }
    if(strip.length>longest.length)longest=strip;
  }
  const bendIndex=water.length-1;
  for(const [wet,dry] of longest){water.push(wet);bank.push(dry);}
  if(!longest.length){
    if(opposite){water.push(add(last,side,.29));bank.push(add(far,side,.29));}
    else water.push(add(last,d,.23));
  }
  return {cast,launch,water,bank,bendIndex,length:water.slice(1).reduce((n,p,i)=>n+Math.hypot(p[0]-water[i][0],p[1]-water[i][1]),0)};
}
function sampleWater(c,distance){
  for(let i=1;i<c.water.length;i++){
    const a=c.water[i-1],b=c.water[i],dx=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(dx,dy);
    if(distance<=length||i===c.water.length-1){
      const t=length?clamp(distance/length,0,1):1;
      return {point:[a[0]+dx*t,a[1]+dy*t],right:dx-dy>=0};
    }
    distance-=length;
  }
}
function startBank(v,actors){
  const course=waterCourse(v.site);
  if(!course)return false;
  const primary=playNearest(actors,course.cast,v.site,6);
  if(!primary)return false;
  const mate=course.bank.length>1?playNearest(eligiblePlayActors(v.site,course.bank[0]).filter(a=>a!==primary.actor&&playDistance([a.x,a.y],course.bank[0])<=3.5),course.bank[0],v.site,4):null;
  if(!joinPlay(v,primary,'launch'))return false;
  if(mate)joinPlay(v,mate,'watch');
  v.course=course;v.launchAt=null;v.boat=null;return true;
}
function bankPlay(v,dt){
  const course=v.course,lead=v.members.find(m=>m.role==='launch'),mate=v.members.find(m=>m.role==='watch');
  if(!course||!lead||lead.phase==='return'||course.water.some(p=>!isBoatWater(...playCell(p)))){
    v.boat=null;v.course=null;for(const m of v.members.slice())departPlay(m);return;
  }
  if(lead.phase!=='ready')return;
  if(v.launchAt===null)v.launchAt=townSceneSeconds+.86;
  const t=townSceneSeconds-v.launchAt;if(t<0)return;
  const distance=Math.max(0,t*.78),duration=course.length/.78,travel=sampleWater(course,distance);
  v.boat={...travel,launch:course.launch,rock:Math.sin(t*3.2)*.055,ripple:Math.min(1,t/1.06),alpha:clamp((duration+1.1-t)/.9,0,1)};
  lead.actor.act='葉っぱ舟の行方を見ている';
  if(mate?.phase==='ready'){
    const edge=course.bank;
    if(edge.some(p=>!playDry(p,v.site))){departPlay(mate);}
    else if(t>.55){
      const lastLeg=playDistance(edge.at(-1),edge[0]);
      const startAlong=Math.max(0,course.length-lastLeg);
      const track=clamp((distance-startAlong+.12)*(edge.length-1)/lastLeg,0,edge.length-1);
      if(edge.length>=2){
        // Walk every intervening bank tile, even if the watcher arrived late.
        const target=Math.min(edge.length-1,(mate.bankIndex??0)+1);
        const next=Math.min(target,track),k=Math.min(edge.length-2,Math.floor(next));
        const waypoint=[playLerp(edge[k][0],edge[k+1][0],next-k),playLerp(edge[k][1],edge[k+1][1],next-k)];
        if(walkPlotLeg(mate.actor,[waypoint],dt*.83)&&next===target)mate.bankIndex=target;
        mate.actor.act=track>.1?'葉っぱ舟について岸沿いを歩いている':'流れてきた葉っぱ舟に気づいた';
      }
    }
  }
  if(t>duration+1.12){v.boat=null;v.course=null;for(const m of v.members.slice())departPlay(m);}
}
function playPose(m){
  if(companionScenes[m.venue.site.type])return companionPose(m);
  if(m.phase!=='ready')return null;
  const v=m.venue,pose=townMotionPose(m.actor);
  if(Math.hypot(m.actor.x-pose.x,m.actor.y-pose.y)>.002)return null;
  if(v.site.type==='acornMeadow')return facePlay(m,townLocalPoint(v.site,v.nutU??.28,.55),.025);
  const p=v.boat?.point||v.course?.launch;
  return p?facePlay(m,p,m.role==='launch'&&v.launchAt?Math.sin(Math.PI*clamp(1+(townSceneSeconds-v.launchAt)/.86,0,1))*.12:0):null;
}
function playLampStrength(site,index){
  const v=townSceneState(site);
  if(!gardenNight()||!v?.wave)return 0;
  const i=v.wave.forward?index:2-index,t=townSceneSeconds-v.wave.at-.53*i;
  return playSmooth(t/.68)*(1-playSmooth((t-1.65)/1.70));
}
function stepStarWalk(v){
  if(!gardenNight()){v.wave=null;v.passers=null;return;}
  if(townSceneSeconds<(v.scanAt||0))return;
  v.scanAt=townSceneSeconds+.14;const seen=v.passers||(v.passers=new WeakMap());
  const b=v.site,f=validFacing(b.facing),d=boatNormals[f],mid=townLocalPoint(b,.5,.5);
  for(const a of state.monsters){
    if(Math.abs(a.x-mid[0])>3.8||Math.abs(a.y-mid[1])>3.8||a.indoorRest||a.expeditionVisit||townMotionAsset(a)?.motion==='fish')continue;
    const u=a.x-mid[0],w=a.y-mid[1],along=u*d[0]+w*d[1],across=Math.abs(u*d[1]-w*d[0]);
    const before=seen.get(a),inside=Math.abs(along)<=1.8&&across<=1.18;
    let fired=!!(before?.fired&&inside);
    if(inside&&before&&!fired&&townSceneSeconds>=(v.nextWave||0)){
      const delta=along-before.along;
      if(Math.abs(delta)>.015&&Math.abs(delta)<.8&&Math.abs(delta)>=Math.abs(across-before.across)*.7){
        v.wave={at:townSceneSeconds,forward:delta>0};v.nextWave=townSceneSeconds+4.7;fired=true;
      }
    }
    seen.set(a,{along,across,fired});
  }
}
function stepPlaySite(v,dt,poll){
  if(companionScenes[v.site.type]){stepCompanionSite(v,dt,poll);return;}
  if(v.site.type==='starWalk'){stepStarWalk(v);return;}
  if(lastPlayState!==state){lastPlayState=state;nextPlayStart=0;}
  for(const m of v.members.slice()){
    if(!state.monsters.includes(m.actor)||plotWalks.get(m.actor)!==m.walk||!plotUsable(m.walk)){
      townRelease(m,false);continue;
    }
    if(m.phase==='approach'||m.phase==='return')stepPlayLeg(m,dt);
  }
  if(v.members.length){
    if(v.site.type==='acornMeadow')meadowPlay(v);else bankPlay(v,dt);
    return;
  }
  v.boat=null;v.roll=null;v.course=null;
  if(!poll||townSceneSeconds<v.next||townSceneSeconds<nextPlayStart||phase213(state.hour)==='sleep')return;
  v.next=townSceneSeconds+4.5+Math.random()*3.5;
  const actors=eligiblePlayActors(v.site);
  if(!actors.length)return;
  const started=v.site.type==='acornMeadow'?startMeadow(v,actors):startBank(v,actors);
  if(started){v.next=townSceneSeconds+playRules[v.site.type].wait*(.85+Math.random()*.3);nextPlayStart=townSceneSeconds+5+Math.random()*5;}
}
