// Visitors borrow the original town's actor reservation and return to its entry tile.
const companionScenes={
  hideStump:{art:'stump',lead:'hide',mate:'seek',wait:51},
  puffStand:{art:'puff',lead:'blow',mate:'chase',wait:58},
  pebbleShore:{art:'pebble',lead:'drop',mate:'swim',wait:55},
  nutTable:{art:'handoff',lead:'give',wait:49},
  echoStage:{art:'stage',lead:'bow',mate:'copy',wait:65},
  shadowScreen:{art:'screen',lead:'shadow',mate:'shadowMate',centerV:.16,wait:56}
};
const companionActs={
  hide:'切り株の裏にそっと隠れている',seek:'切り株の前を探している',peek:'反対側から顔を出した',
  blow:'綿毛に息を吹きかけている',chase:'ふわふわ飛ぶ綿毛を追いかけている',watchPuff:'綿毛が風に乗るのを見ている',
  drop:'小石を水に落としている',swim:'水の中で波紋の方を見ている',surface:'水面から顔をのぞかせた',
  give:'台に木の実をそっと置いている',take:'見つけた木の実を持ち上げている',happy:'振り返って喜んでいる',
  bow:'お辞儀して、くるり',copy:'仲間のお辞儀をまねしている',oops:'あれ？　仲間と顔を見合わせた',
  shadow:'灯りの前で影を揺らしている',shadowMate:'仲間の隣に影を並べている'
};
for(const [type,spec] of Object.entries(companionScenes)){
  const rule={people:['monster'],min:1,max:2,stay:6,wait:spec.wait};
  playRules[type]=rule;townSceneRules[type]=rule;
}
const giftCheers=new WeakMap(),wetResidents=new WeakMap();
const landVisits=new Set(['four','pair','legs','crawl']);
const swimmingGaits=new Set(['fish','bell','undulate','flukes','paddle']);
function companionCandidates(b){return eligiblePlayActors(b).filter(a=>!swimmingGaits.has(townMotionAsset(a)?.motion));}
const beside=(p,x,y)=>[p[0]+x,p[1]+y];
const worldOffset=(p,right,front)=>beside(p,right+front,front-right);
const pointOf=a=>[a.x,a.y];
const mixPoint=(a,b,t)=>[playLerp(a[0],b[0],t),playLerp(a[1],b[1],t)];
const wetTile=p=>isBoatWater(...playCell(p));
function companionLayout(b){
  const c=townLocalPoint(b,.5,.5),local=(u,v)=>townLocalPoint(b,u,v);
  if(b.type==='hideStump')return {lead:worldOffset(c,-.69,-.08),hidden:worldOffset(c,-.38,-.13),peek:worldOffset(c,.67,-.11),mate:worldOffset(c,-.49,.35),pass:worldOffset(c,.63,.38)};
  if(b.type==='puffStand'){
    const lead=worldOffset(c,-.37,.20);
    let end=c,score=0;
    for(const [dx,dy] of [boatNormals[(b.facing+3)%4],...playStepDirs]){
      let dist=0;
      for(const n of [.45,.85,1.25,1.7])if(playDry(beside(c,dx*n,dy*n),b))dist=n;else break;
      if(dist>score){score=dist;end=beside(c,dx*dist,dy*dist);}
    }
    return {lead,mate:mixPoint(c,end,.30),gust:end,source:c};
  }
  if(b.type==='pebbleShore'){
    const e=bankEdge(b).filter(e=>wetTile(e.w)).sort((a,z)=>playDistance(a.w,local(.48,.9))-playDistance(z.w,local(.48,.9)))[0];
    if(!e)return null;
    return {lead:beside(e.w,-e.d[0]*.82,-e.d[1]*.82),splash:beside(e.w,-e.d[0]*.08,-e.d[1]*.08),wet:e.w};
  }
  if(b.type==='nutTable')return {lead:worldOffset(c,-.38,.11),mate:worldOffset(c,.42,.14),dish:c};
  if(b.type==='echoStage')return {lead:local(.30,.54),mate:local(.71,.55),center:c};
  return {lead:local(.27,.50),mate:local(.73,.50),screen:local(.5,.16),lamp:local(.49,.86)};
}
function safeStepTo(m,p,dt){
  if(!playDry(p,m.venue.site))return false;
  return walkPlotLeg(m.actor,[p],dt);
}
function inPondRange(a,b){
  return a.x>=b.x-5&&a.y>=b.y-5&&a.x<=b.x+7&&a.y<=b.y+7;
}
function keepFishInPond(a){
  if(!a||a.kind===undefined||townMotionAsset(a)?.motion!=='fish'||!wetTile(pointOf(a)))return false;
  const known=wetResidents.get(a);
  if(known?.ranch===state&&state.buildings.includes(known.bank)&&inPondRange(a,known.bank))return true;
  // Only an existing fish, on actual water connected to this shore, can take a pond visit.
  for(const b of state.buildings){
    if(b.type!=='pebbleShore'||!inPondRange(a,b))continue;
    for(const edge of bankEdge(b)){
      if(playRoutes(edge.w,b,6,wetTile).has(keyXY(...ranchTile124(a)))){
        wetResidents.set(a,{ranch:state,bank:b});return true;
      }
    }
  }
  return false;
}
function stepIdlePondFish(a,dt){
  if(!keepFishInPond(a))return false;
  if(a.path?.length){
    const to=a.path[0];
    if(wetTile(to)&&playDistance(playCell(pointOf(a)),playCell(to))<=1)walkPlotLeg(a,a.path.slice(0,1),dt*.84)&&a.path.shift();
    else a.path=[];
  }
  return true;
}
function pondLeaseValid(w){
  return w.site.x===w.x&&w.site.y===w.y&&validFacing(w.site.facing)===w.facing&&wetTile(w.door);
}
function releasePondLease(a,w){
  const current=pointOf(a);
  if(!wetTile(current)&&w.lastWet&&wetTile(w.lastWet)){a.x=w.lastWet[0];a.y=w.lastWet[1];}
  const returning=w.oldPath.filter(wetTile);
  a.path=returning.length&&playDistance(playCell(pointOf(a)),playCell(returning[0]))<=1?returning:[];
  plotWalks.delete(a);delete a.facilityDoor;
}
function reserveFish(v,l){
  const routes=playRoutes(l.wet,v.site,5,wetTile);
  let best;
  for(const a of state.monsters){
    if(townMotionAsset(a)?.motion!=='fish'||!inPondRange(a,v.site)||!wetTile(pointOf(a))||a.indoorRest||a.expeditionVisit||a.ranchTarget200||a.jobTarget211||a.jobTask212||townSceneActors.has(a)||plotWalks.has(a)||ranchActors124.has(a)||greetings.has(a))continue;
    const timer=monsterWalkTimer139(a);if(timer.visit||timer.pastime)continue;
    const r=playLeg(a,l.splash,routes);if(!r||best&&best.points.length<=r.length)continue;
    best={a,points:r};
  }
  if(!best)return;
  const a=best.a,home=pointOf(a),oldPath=(a.path||[]).map(p=>p.slice()),m=townJoin(v,a,{door:home,points:[]});
  if(!m)return;
  Object.assign(m,{role:'swim',phase:'submerged',points:best.points,home,walk:{site:v.site,x:v.site.x,y:v.site.y,facing:v.site.facing,phase:'use',depth:0,door:home,lastWet:home.slice(),swims:true,oldPath}});
  wetResidents.set(a,{ranch:state,bank:v.site});a.facilityDoor=ranchTile124(a);plotWalks.set(a,m.walk);a.act=companionActs.swim;
}
function finishCompanion(m){
  if(m.phase==='return'||m.phase==='swimBack')return;
  if(m.role==='swim'){
    const path=playLeg(m.actor,m.home,playRoutes(m.home,m.venue.site,10,wetTile));
    if(!path){townRelease(m);return;}
    m.phase='swimBack';m.points=path;m.surface=0;return;
  }
  departPlay(m);
}
function releaseScene(v){
  for(const m of v.members.slice())finishCompanion(m);
  v.scene=null;
}
function choosePartner(v,s,l,actors){
  if(!s.mate)return;
  if(s.mate==='swim'){reserveFish(v,l);return;}
  const eligible=s.mate==='chase'?actors.filter(a=>townMotionAsset(a)?.motion==='fly'):actors;
  const mate=playNearest(eligible,l.mate,v.site,4);
  if(mate)joinPlay(v,mate,s.mate);
}
function beginCompanion(v){
  const b=v.site,s=companionScenes[b.type],l=companionLayout(b);
  if(!l||b.type==='shadowScreen'&&!gardenNight())return false;
  const candidates=companionCandidates(b);
  const role=b.type==='nutTable'&&v.gift?'take':s.lead;
  const land=['drop','blow'].includes(role)?candidates.filter(a=>landVisits.has(townMotionAsset(a)?.motion)):candidates;
  const source=role==='take'?land.filter(a=>a.id!==v.gift.giver):land;
  const choice=playNearest(source,role==='take'?l.mate:l.lead,b,5);
  if(!choice||!joinPlay(v,choice,role))return false;
  v.scene={role,layout:l,at:null,t:0,started:townSceneSeconds,wrong:b.type==='echoStage'&&Math.random()<.16};
  choosePartner(v,s,l,candidates.filter(a=>a!==choice.actor));
  return true;
}
function moveFish(m,s,dt){
  if(m.phase==='swimBack'||m.phase==='swimming'){
    if(!m.points.every(wetTile)){
      const route=playLeg(m.actor,m.home,playRoutes(m.home,m.venue.site,10,wetTile));
      if(!route){townRelease(m);return;}
      m.phase='swimBack';m.points=route;m.surface=0;
    }
    const arrived=walkPlotLeg(m.actor,m.points,dt*.90);
    if(wetTile(pointOf(m.actor)))m.walk.lastWet=pointOf(m.actor);
    if(!arrived)return;
    if(m.phase==='swimBack'){townRelease(m);return;}
    m.phase='surfacing';m.upAt=townSceneSeconds;
  }
  if(m.phase==='surfacing'){
    const age=townSceneSeconds-m.upAt;
    m.surface=playSmooth(age/.50)*(1-playSmooth((age-1.10)/.57));
    m.actor.act=m.surface>.3?companionActs.surface:companionActs.swim;
    if(age>=1.75)finishCompanion(m);
  }
}
function runStump(s,lead,mate,dt){
  const l=s.layout,t=s.t;
  if(s.peekAt==null&&t>=2.5&&(!mate||mate.phase==='ready'&&playDistance(pointOf(mate.actor),l.pass)<.42||t>4.6))s.peekAt=t;
  const hidden=s.peekAt==null;
  safeStepTo(lead,hidden?l.hidden:l.peek,dt*.90);
  lead.actor.act=hidden?companionActs.hide:companionActs.peek;
  if(mate?.phase==='ready'&&t>.65)safeStepTo(mate,l.pass,dt*.75);
  return s.peekAt!=null&&t>s.peekAt+2.55;
}
function runPuffs(s,lead,mate,dt){
  const t=s.t,l=s.layout;
  lead.actor.act=t<1?companionActs.blow:companionActs.watchPuff;
  if(mate?.phase==='ready'&&t>1.0){
    const strength=playSmooth((t-1.0)/2.25)*(1-playSmooth((t-3.45)/1.20));
    safeStepTo(mate,mixPoint(l.mate,l.gust,strength),dt*1.05);
  }
  return t>4.9;
}
function runPebble(s,lead,fish){
  const t=s.t;
  if(fish?.phase==='submerged'&&t>.88)fish.phase='swimming';
  return t>(fish?9.1:3.6)||t>3.6&&(!fish||fish.phase==='swimBack');
}
function giftGesture(a){
  const q=giftCheers.get(a);
  if(!q||townSceneSeconds<q.at||townSceneSeconds>q.at+1.05)return null;
  const t=townSceneSeconds-q.at,p=townMotionPose(a);
  return {facing:townTravelFacing(q.atPoint[0]-a.x,q.atPoint[1]-a.y,p.facing),frame:0,dy:-Math.round(4*Math.sin(Math.PI*t/1.05)),icon:t>.15&&t<.86?'♪':''};
}
function receiveGift(v,lead){
  const b=v.site,old=v.gift;
  if(!old||old.giver===lead.actor.id)return;
  const giver=state.monsters.find(a=>a.id===old.giver);
  if(giver&&!giver.indoorRest&&!giver.expeditionVisit&&playDistance(pointOf(giver),v.scene.layout.dish)<=4.0){
    giftCheers.set(giver,{at:townSceneSeconds,atPoint:pointOf(lead.actor)});
  }
  v.gift=null;v.scene.lifted=true;
}
function runGift(v,s,lead,dt){
  const t=s.t;
  if(s.role==='give'){
    if(t>=1.0&&!s.placed){v.gift={giver:lead.actor.id,at:townSceneSeconds};s.placed=true;}
    if(t>=1.55){v.next=townSceneSeconds+.6;return true;}
  }else{
    if(t>=.82&&!s.lifted)receiveGift(v,lead);
    if(t>=2.5)return true;
  }
  return false;
}
function stageBeat(t,wrong,face){
  const bow=Math.sin(Math.PI*clamp((t-.20)/1.00,0,1));
  const turn=t<1.35?0:t<1.60?1:t<1.87?2:3;
  return {facing:(face+(wrong?4-turn:turn))%4,frame:0,heightScale:1-.24*bow,dy:-5,grounded:1};
}
function companionPose(m){
  const v=m.venue,s=v.scene,role=m.role,base=townMotionPose(m.actor);
  if(role==='swim')return {facing:base.facing,frame:base.frame,hideShadow:true};
  if(!s||m.phase!=='ready')return null;
  const t=s.t,l=s.layout,face=(v.site.facing+1)%4;
  if(role==='bow'||role==='copy'){
    const response=s.reactAt??3.45;
    if(s.wrong&&t>response&&t<response+1.25){
      const other=v.members.find(o=>o!==m&&o.phase==='ready');
      if(other)return {...facePlay(m,pointOf(other.actor)),dy:-5,icon:t<response+.8?'？':''};
    }
    return stageBeat(t-(role==='copy'?Math.max(1.14,(m.readyAt??s.at)-s.at+.28):0),role==='copy'&&s.wrong,face);
  }
  if(role==='blow')return facePlay(m,t>1?l.gust:l.source,.14*Math.sin(Math.PI*clamp((t-.2)/.68,0,1)));
  if(role==='chase')return {facing:base.facing,frame:base.frame,dy:-Math.round(5*playSmooth((t-1)/.8)*(1-playSmooth((t-3.5)/1.1)))};
  if(role==='drop')return facePlay(m,l.splash,.16*Math.sin(Math.PI*clamp(t/.76,0,1)));
  if(role==='give'||role==='take')return facePlay(m,l.dish,.17*Math.sin(Math.PI*clamp((t-.15)/1.02,0,1)));
  if(role==='shadow'||role==='shadowMate'){
    const beat=clamp((t-(role==='shadowMate'?1.1:.3))/3.1,0,1);
    const turn=(beat>.32&&beat<.74)?1:0;
    return {facing:(face+turn+(role==='shadowMate'?1:0))%4,frame:0,dy:-Math.round(2*Math.sin(beat*Math.PI)),grounded:1};
  }
  return null;
}
function stepCompanionSite(v,dt,poll){
  if(lastPlayState!==state){lastPlayState=state;nextPlayStart=0;}
  for(const m of v.members.slice()){
    if(!state.monsters.includes(m.actor)||plotWalks.get(m.actor)!==m.walk||!plotUsable(m.walk)){townRelease(m,false);continue;}
    if(m.role==='swim'){moveFish(m,v.scene,dt);continue;}
    if(m.phase==='approach'||m.phase==='return'){
      stepPlayLeg(m,dt);
      if(m.phase==='ready'){m.readyAt=townSceneSeconds;m.actor.act=companionActs[m.role];}
    }
  }
  const b=v.site,s=v.scene;
  if(s){
    const lead=v.members.find(m=>m.role===s.role&&m.phase!=='return');
    if(!lead||townSceneSeconds-s.started>22||b.type==='shadowScreen'&&!gardenNight()||b.type==='pebbleShore'&&!wetTile(s.layout.splash)){releaseScene(v);return;}
    if(lead.phase!=='ready')return;
    if(s.at===null)s.at=townSceneSeconds;
    s.t=townSceneSeconds-s.at;
    let mate=v.members.find(m=>m!==lead&&m.phase!=='return');
    if(!mate&&poll&&companionScenes[b.type].mate&&s.t<(b.type==='shadowScreen'?4.1:1.05)){
      choosePartner(v,companionScenes[b.type],s.layout,companionCandidates(b));
      mate=v.members.find(m=>m!==lead&&m.phase!=='return');
    }
    let done=false;
    switch(b.type){
      case 'hideStump':done=runStump(s,lead,mate,dt);break;
      case 'puffStand':done=runPuffs(s,lead,mate,dt);break;
      case 'pebbleShore':done=runPebble(s,lead,mate);break;
      case 'nutTable':done=runGift(v,s,lead,dt);break;
      case 'echoStage':
        s.reactAt=Math.max(3.45,mate?.readyAt!=null?mate.readyAt-s.at+2.33:0);
        if(s.wrong&&mate?.phase==='ready'&&s.t>s.reactAt)lead.actor.act=mate.actor.act=companionActs.oops;
        done=s.t>Math.min(8,Math.max(5.4,s.reactAt+1.30));break;
      case 'shadowScreen':done=s.t>6.0;break;
    }
    if(done)releaseScene(v);
    return;
  }
  const handoff=b.type==='nutTable'&&v.gift;
  if(townSceneSeconds<v.next||(!poll&&!handoff)||phase213(state.hour)==='sleep')return;
  if(handoff&&v.members.some(m=>m.role==='give'&&playDistance(pointOf(m.actor),companionLayout(b).dish)<.8))return;
  if(v.members.length&&!(handoff&&v.members.every(m=>m.phase==='return')))return;
  if(!handoff&&townSceneSeconds<nextPlayStart)return;
  v.next=townSceneSeconds+(handoff?2.2:4.7)+Math.random()*2;
  if(beginCompanion(v)){v.next=townSceneSeconds+companionScenes[b.type].wait*(.87+Math.random()*.26);nextPlayStart=townSceneSeconds+5+Math.random()*4;}
}
