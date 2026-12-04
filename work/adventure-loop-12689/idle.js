 let idlePaintAt=-Infinity,idleStage=0;
 function drawStandby89(now){
  if(!ready||STATE.battle){
   if(!root.hidden)root.hidden=true;
   idleStage=0;return;
  }
  const looping=!!STATE.adventure.bossLoop,stage=STATE.adventure.bossLoop||publicAdventureStage(),fresh=root.hidden||stage!==idleStage;
  if(fresh){
   root.hidden=false;restore.hidden=true;skip.hidden=true;
   root.classList.remove('finished75');lastInput='';idleStage=stage;
  }
  if(document.hidden||(!fresh&&(!belowTown86.onScreen()||now-idlePaintAt<100)))return;
  idlePaintAt=now;
  const area=Math.floor((stage-1)/5),entry=encounterArea(area+1),done=!looping&&adventureComplete();
  const party=crewParty().map(who),enc=previewEncounterV161(stage);
  const place=area===5&&enc.boss?ENEMY[entry.boss].biome:entry.biome;
  const tag=looping?'ボス周回':done?'全エリア制覇':!party.length?'編成待ち':'出発準備';
  const msg=looping?'次の戦闘を準備中':done?'冒険メニューからボスに再挑戦できます':!party.length?'牧舎から仲間を放牧しよう':'冒険メニューで編成を確認して出発しよう';
  const label=stageLabel(stage)+' '+place+'　'+tag+'　'+msg;
  if(ann.textContent!==label)ann.textContent=label;
  // Rendering only. No battle, journey, focus change or reward is created.
  const prev=scenePhase;
  S={stage,area,place,party,boss:enc.boss,t:STATE.speed?now/1000:0,standby:tag};
  try{
   resize();if(!skinImg)return;
   scenePhase='standby';lastActorBoxes=[];lastHpBoxes=[];heading();
   g.save();
   try{
    g.translate(edge,topbar);box(0,0,F,B,compact?6:10,'#172336');g.clip();
    scenery(S.t,.48);
    const foes=done?[]:enc.foes.map(foeData);
    const [us,them]=layout(party,foes.slice(0,3));
    if(foes.length>3){
     them.length=0;
     const points=foes.length===4?[[.68,.62],[.89,.62],[.58,.88],[.80,.88]]:[[.64,.59],[.80,.59],[.56,.88],[.72,.88],[.89,.88]];
     for(const [x,y] of points)them.push({x:x*F,y:y*B,s:Math.min(F*.143,B*.237)});
    }
    for(const i of [2,0,1])if(us[i])actor(party[i],{...us[i],x:us[i].x+(done?.25*F:0)},0);
    them.map((p,i)=>({p,m:foes[i]})).sort((a,b)=>a.p.y-b.p.y).forEach(({p,m})=>actor(m,p,0));
    badge(done?'全15エリア クリア！':enc.boss?'ボス　'+foes[0].name:'次の相手　'+foes.length+'体',.15);
   }finally{g.restore()}
   box(edge,topbar,F,B,compact?6:10,null,'#98703e',1.5);
   cards({tag,msg});
  }finally{S=null;scenePhase=prev}
 }
