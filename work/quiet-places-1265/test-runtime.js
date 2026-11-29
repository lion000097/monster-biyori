// Injected only by the local QA runner into a copy of the game.
window.quietQA = (() => {
  function identity() {
    return {
      level:state.worldTreeLevel, coins:state.coins, food:state.food, magic:state.magic, fame:state.fame,
      elements:state.buildings.map(b=>[b.id,b.type,b.x,b.y,b.level,b.facing||0,b.w,b.h]),
      residents:state.staff.map(a=>[a.id,a.name,a.portrait,a.job,a.level]),
      monsters:state.monsters.map(a=>[a.id,a.name,a.kind,a.lv,a.shiny,a.iv,a.equipment12512]),
      paths:state.paths.slice().sort(), paving:Object.entries(state.stoneTiles).sort(),
      eggs:state.eggs, stock:state.stock
    };
  }
  function menu() {
    const controls=[...document.querySelectorAll('[data-action=build][data-id]')];
    return Object.entries(quietPlaces).map(([id,spec])=>({
      id,category:spec.role,shown:controls.some(x=>x.dataset.id===id),
      unlock:spec.unlock,size:[spec.w,spec.h],under:acceptsRoadFloor130(id),
      fixed:fixedScenic130(id),below:townCountLimit(id,spec.unlock-1),at:String(townCountLimit(id,spec.unlock))
    }));
  }
  function buildLocks() {
    const original=[state.worldTreeLevel,state.villageLv,state.coins];
    try {
      state.worldTreeLevel=7;state.villageLv=7;state.coins=500000;
      renderUI(true);
      const panel=document.getElementById('tabBody');
      const fold=panel.querySelector('details.build-locks1264');
      if(!fold || fold.open)throw Error('locked section should start closed');
      const buttons=Object.keys(quietPlaces).map(id=>panel.querySelector('[data-action=build][data-id="'+id+'"]'));
      for(const button of buttons){
        if(!button)throw Error('missing building button');
        const locked=quietPlaces[button.dataset.id].unlock>7;
        if(button.disabled!==locked||fold.contains(button)!==locked)throw Error('unlock placement '+button.dataset.id);
      }
      const levels=[...fold.querySelectorAll('.build-option .price')].map(el=>Number(el.textContent.match(/Lv\.(\d+)/)?.[1]??Infinity));
      if(levels.some((v,i)=>i>0&&v<levels[i-1]))throw Error('locked section order');
      const summary=fold.querySelector('summary');
      summary.click();if(!fold.open)throw Error('open locked section');
      summary.click();if(fold.open)throw Error('close locked section');
      return true;
    }finally{
      [state.worldTreeLevel,state.villageLv,state.coins]=original;
      renderUI(true);
    }
  }
  async function pixels() {
    const output={};
    for (const id of Object.keys(quietArtData.frames)) {
      const [type,face,layer]=id.split('/');
      const art=quietArt.get(type,Number(face),layer);
      if(!art)return null;
      const data=art.getContext('2d').getImageData(0,0,art.width,art.height).data;
      const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',data));
      output[id]=Array.from(hash, b=>b.toString(16).padStart(2,'0')).join('');
    }
    return output;
  }
  function clearTown() {
    state.speed=0;state.starterGuide='done';state.coins=500000;state.villageLv=30;state.worldTreeLevel=30;
    state.buildings=state.buildings.filter(b=>b.type==='worldtree');
    state.monsters=[];state.staff=[];state.guests=[];state.ponds=[];state.paths=[];state.stoneTiles={};
    state.clearedPonds=[];state.clearedScenery=[];state.removedDefaultPaths=[];state.hour=12;
    for(let y=-12;y<18;y++)for(let x=-18;x<32;x++){
      const key=keyXY(x,y);state.clearedPonds.push(key);state.clearedScenery.push(key);state.removedDefaultPaths.push(key);
    }
  }
  const addPath=(x,y)=>{const key=keyXY(x,y);if(!state.paths.includes(key))state.paths.push(key);};
  function buildTown() {
    clearTown();
    const added=[];
    for(const [i,[type,spec]] of Object.entries(quietPlaces).entries()){
      const x=-11+i%5*6,y=5+Math.floor(i/5)*6;
      for(let a=-1;a<=spec.w;a++){
        addPath(x+a,y-1);addPath(x+a,y+spec.h);addPath(x-1,y+a);addPath(x+spec.w,y+a);
      }
      if(spec.roadFloor){addPath(x,y);state.stoneTiles[keyXY(x,y)]='brick';}
      const first=state.buildings.length, paid=state.coins;
      place(type,x,y);
      const site=state.buildings.find(b=>b.type===type);
      if(!site || state.buildings.length!==first+1)throw Error('place '+type+' '+x+','+y+' '+JSON.stringify([canBuild(x,y,null,false,type),placementRoad130(type,x,y,0),unlocked(x,y),B[type].cost]));
      if(state.coins!==paid-constructionCost(type))throw Error('price '+type);
      for(const k of [1,2,3,0])if(!saveFacilityFacing(site,k)||validFacing(site.facing)!==k)throw Error('facing '+type);
      if(spec.roadFloor&&(!isPath(x,y)||roadSurface(x,y)!=='brick'||!residentRoad(x,y)))throw Error('road floor '+type);
      added.push(site.type);
    }
    return added;
  }
  function actors(templates, type, door, count) {
    const mk=(base,n)=>Object.assign({},base,{id:7000+n,x:door[0],y:door[1],path:[],energy:85,
      act:'待機中',ranchTarget200:null,jobTask212:null,jobTarget211:null,indoorRest:null,expeditionVisit:null});
    const walk=templates.walk,fly=templates.fly;
    state.monsters=Array.from({length:count},(_,n)=>mk(type==='birdRestBranch'&&n===1?fly:walk,n));
    state.staff=type==='saplingKeeperHut'?[mk(templates.staff,20)]:[];
  }
  function scene(type, facing, templates, hour) {
    const site=state.buildings.find(b=>b.type===type);
    site.facing=facing;state.hour=hour;state.speed=1;
    const door=townSceneDoors(site)[0];if(!door)throw Error('door '+type);
    const rule=quietRules[type];
    actors(templates,type,door,type==='birdRestBranch'?2:rule.max);
    const v=townVenue(site);v.next=Infinity;townBeginRound(v);
    const selected=v.members.map(m=>m.kind==='citizen'?'citizen':townMotionAsset(m.actor)?.motion);
    const phases=new Set(),indices=new Set();let taps=false,water=false,sleep=false,bow=false,turn=false,rest=false,rang=false,activeCount=0;
    const resources=JSON.stringify([state.coins,state.food,state.magic,state.fame,state.stock,state.eggs]);
    let steps=0;
    for(;v.members.length && steps<1100;steps++){
      for(const m of v.members.slice())townStepMember(m,.08);
      townStepGroup(v,.08);
      for(const m of v.members){
        phases.add(m.phase);if(m.phase!=='use')continue;
        const pose=townMemberPose(m.actor,32);if(!pose)throw Error('no pose');
        if(quietArt.bellMoment(site)){rang=true;if(quietArt.map(site,facing,false)!==quietArt.get(type,facing))taps=true;indices.add(m.bellIndex);}
        water ||= !!pose.water;sleep ||= pose.icon==='Zz';bow ||= m.slot===1&&pose.heightScale<.8;
        turn ||= type==='palaceDanceCourt'&&pose.frame>0;rest ||= type==='birdRestBranch'&&pose.dy<0;
        activeCount=Math.max(activeCount,v.members.filter(a=>a.phase==='use').length);
      }
    }
    state.speed=0;
    const effects={taps,water,sleep,bow,turn,rest,rang};
    if(resources!==JSON.stringify([state.coins,state.food,state.magic,state.fame,state.stock,state.eggs]))throw Error('scene reward '+type);
    const ended=v.members.length===0;
    const returned=[...state.monsters,...state.staff].every(a=>residentRoad(Math.round(a.x),Math.round(a.y)));
    if(!ended||!returned)throw Error('exit '+type+' '+JSON.stringify([steps,selected,[...phases],ended,returned]));
    return {type,facing,selected,phases:[...phases],indices:[...indices],activeCount,steps,effects};
  }
  function templates(){
    const choose=motion=>state.monsters.find(m=>townMotionAsset(m)?.motion===motion);
    const walk=state.monsters.find(m=>townMotionAsset(m)&&!['fly','fish'].includes(townMotionAsset(m).motion));
    if(!walk||!choose('fly')||!state.staff.length)throw Error('missing scene fixtures');
    return {walk:structuredClone(walk),fly:structuredClone(choose('fly')),staff:structuredClone(state.staff[0])};
  }
  function bellLayers(){
    const site=state.buildings.find(b=>b.type==='monsterBellStand'),v=townVenue(site);
    let count=0;
    for(let f=0;f<4;f++){
      site.facing=f;
      const native=quietArt.get(site.type,f),n=native.width;
      const original=native.getContext('2d').getImageData(0,0,n,n).data;
      for(let i=0;i<3;i++){
        const member={phase:'use',stay:1.30,bellIndex:i};
        v.members.push(member);
        try{
          const art=quietArt.map(site,f,false),now=art.getContext('2d').getImageData(0,0,n,n).data;
          const [sx,sy,w,h,x,y]=quietArtData.frames[site.type+'/'+f+'/bell-'+i];
          let changed=0;
          for(let a=0;a<now.length;a+=4){
            if(now[a]===original[a]&&now[a+1]===original[a+1]&&now[a+2]===original[a+2]&&now[a+3]===original[a+3])continue;
            const px=(a/4)%n,py=Math.floor(a/(4*n));
            if(px<x-8||px>x+w+8||py<y-8||py>y+h+8)throw Error('moving two bells');
            changed++;
          }
          if(!changed)throw Error('still bell '+f+'/'+i);
          member.stay=4;
          if(quietArt.bellMoment(site)!==null||quietArt.map(site,f,false)!==native)throw Error('bell stayed active');
          count++;
        }finally{v.members.pop();}
      }
    }
    return count;
  }
  function initScenes(){
    // Initialize the ordinary town scheduler before driving its rounds in isolation.
    state.speed=1;stepTownScenes(.01);state.speed=0;
    for(const b of state.buildings){const v=townSceneState(b);if(v)for(const m of v.members.slice())townRelease(m);}
  }
  return {identity,save:()=>save(true),pixels,menu,buildLocks,buildTown,templates,scene,initScenes,bellLayers,
    version:()=>GAME_APP_VERSION, towns:()=>state.buildings.map(b=>b.type),
    light:()=>{const b=state.buildings.find(b=>b.type==='hangingNutLight'),out=[];for(let f=0;f<4;f++){state.hour=12;const day=quietArt.map(b,f,false);state.hour=21;out.push(day===quietArt.get(b.type,f)&&quietArt.map(b,f,false)===quietArt.get(b.type,f,'lit')&&day!==quietArt.map(b,f,false));}return out;},
    ready:()=>!!state&&typeof quietArt!=='undefined'&&quietArt.quality()===2,
    replay:()=>{state.speed=0;renderUI(true);}};
})();
