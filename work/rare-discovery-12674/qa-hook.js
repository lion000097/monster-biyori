const qaRare = window.qaRare = {
  speed(n){state.speed=n;},
  summary(){
    const j=journey12554.get(state.battle),m=state.monsters[0];
    return {day:state.day,hour:state.hour,ticks:state.ticks,sim:worldAnimationMs,auto:state.adventure.auto,
      battle:state.battle?[state.battle.stage,j?.phase,j?.progress,state.battle.round]:null,
      stage:state.adventure.stage,stock:state.stock,harvest:qaRare.harvest||0,
      queue:(state.rareDiscoveryQueue||[]).map(x=>[x.kind,x.id]),
      counts:[treasureCopies(-101),treasureCopies(-102),state.materialStock211?.[24]],
      speed:state.speed,pos:[m.x,m.y]};
  },
  saved(){return JSON.parse(localStorage.getItem(SAVE_KEY));},
  fixture(){
    document.querySelector('#ranchGuideDialog [data-guide-stop]')?.click();
    state.starterGuide='done';state.hour=10;state.speed=4;
    for(const m of state.monsters){m.lv=16;m.energy=90;}
    state.zones=ZONES.map((_,i)=>i);
    state.villageLv=state.worldTreeLevel=state.decorationGrantLevel=8;
    state.buildings.find(b=>b.type==='worldtree').level=8;
    for(const [type,x,y,facing] of [['expeditionOffice',10,8,0],['cafe',12,3,1],['shop',2,9,0],['flowerbed211',7,6,0],['lamp211',8,7,0]]){
      state.buildings.push({id:state.nextId++,type,x,y,facing,level:1});
    }
    recordTreasure(25);state.treasureStock[25]=0;
    ensureMaterials211();state.materialSeen211.push(26);state.materialStock211[26]=0;
    startFreshDeliveryRecord(state);save(true);
    return {treasure:TREASURE_ITEMS[25],monsters:state.monsters.length,buildings:state.buildings.map(b=>[b.type,b.x,b.y,b.w,b.h])};
  },
  material(which){
    const pool=MATERIALS211.map((m,i)=>m[3]===MATERIALS211[which][3]?i:-1).filter(x=>x>=0);
    state.monsters[0].gift212=2;
    const original=Math.random, rolls=[{SSR:.000005,UR:.0000007,SR:.05,N:.9}[MATERIALS211[which][3]],(pool.indexOf(which)+.5)/pool.length];
    try{Math.random=()=>rolls.length?rolls.shift():.5;return gatherMaterial211(state.monsters[0],3);}
    finally{Math.random=original;}
  },
  loot(t){recordTreasure(t);},
  expedition(id){
    const roll=rollExpeditionTreasure213;
    try{
      rollExpeditionTreasure213=()=>id;
      state.expeditionAuto213=true;state.exploreProgress=expeditionGoal213(state.expeditionArea213)-1;
      return advanceExpedition(1);
    }finally{rollExpeditionTreasure213=roll;}
  },
  replayKnown(){recordTreasure(25);this.material(26);recordTreasure(0);},
  drops(){this.expedition(-102);this.loot(-101);const first=this.material(24);this.loot(-101);return first+this.material(24);},
  route(stage=2){
    state.battle=null;state.adventure.stage=stage;state.adventure.auto=true;state.adventure.cooldown=0;
    state.adventure.bossLoop=null;selectedBattleStage=0;
    startAdventure();
    return this.summary();
  },
  carried(id){
    this.route();const b=state.battle,j=journey12554.get(b);j.loot=id;
    const before=this.summary();finishAdventureVictory12554(b,crewParty(),false);
    return [before,this.summary()];
  },
  priority(kind){
    if(kind==='tree'){celebrateFacilities91(30);return;}
    state.battle=null;state.adventure.auto=false;
    if(kind==='raid'){state.adventure.stage=51;startYuguru(false);return;}
    selectedBattleStage=5;state.adventure.stage=5;startAdventure({manual:true});beginBossJournal(state.battle);
  },
  closePriority(){
    endBossJournal();document.querySelector('.facility-celebration91[open]')?.close();
  },
  completeWork(){
    let ranch=state.buildings.find(b=>b.type==='ranch');
    if(!ranch){
      ranch={id:state.nextId++,type:'ranch',x:5,y:9,level:1,facing:0};
      state.buildings.push(ranch);const {w,h}=buildingOf(ranch);
      for(let x=ranch.x-1;x<=ranch.x+w;x++)for(let y=ranch.y-1;y<=ranch.y+h;y++){
        if(x<ranch.x||x>=ranch.x+w||y<ranch.y||y>=ranch.y+h){
          const key=x+','+y;if(!state.paths.includes(key))state.paths.push(key);
          if(!state.clearedScenery.includes(key))state.clearedScenery.push(key);
          if(!state.clearedPonds.includes(key))state.clearedPonds.push(key);
        }
      }
    }
    const m=state.monsters[1],door=(quietEdgeVisit(ranch.type)?ranchSiteRoads124(ranch):entranceRoads(ranch)).find(([x,y])=>residentRoad(x,y));
    if(!door)throw Error('No ranch entrance: '+JSON.stringify(ranch));
    cancelPlotWalk(m);Object.assign(m,{x:door[0],y:door[1],path:[],ranchTarget200:ranch.id,ranchGoal200:door,produce:12});
    const visit=beginPlotWalk(m,ranch,door,1.6);
    if(!visit)throw Error('No ranch visit');
    visit.phase='use';visit.remaining=.45;
    tickAccum=.985;
  },
  focus(){manualCamera81();guideCameraSet82(8.8,9,1);},
  hideRoute(){document.querySelector('#journeyMap12554 button')?.click();},
  flush(){return save(true);}
};
const rareQaGather=gatherMaterial211;
gatherMaterial211=function(...a){const qty=rareQaGather(...a);qaRare.harvest=(qaRare.harvest||0)+qty;return qty;};
