window.aquaQA=(()=>{
  let whale,leaf;
  const assert=(cond,msg)=>{if(!cond)throw new Error(msg);return msg;};
  const actor=(id,k,x,y)=>({id,kind:SPECIES.findIndex(m=>m.id===k),lv:20,x,y,path:[],act:'',bob:0,shiny:false,name:k});
  const tile=(x,y)=>{const o=mapScreenOrigin(),p=projectGround(x+.5,y+.5),r=canvas.getBoundingClientRect();return {x:r.left+(o.x+p.x*zoom)*r.width/(VW*T),y:r.top+(o.y+p.y*zoom)*r.height/(VH*T)};};
  const center=(x,y,z)=>{zoom=z;cameraX=x-VW/(2*zoom);cameraY=y-VH/(2*zoom);};
  function configure(){
    state.villageLv=30;state.coins=999999;state.speed=0;state.hour=14;state.day=4;
    state.zones=ZONES.map((_,i)=>i);
    state.clearedScenery=[];state.clearedPonds=[...DEFAULT_POND_KEYS];state.removedDefaultPaths=[...DEFAULT_PATH_KEYS];
    for(let x=8;x<=17;x++)for(let y=5;y<=14;y++)state.clearedScenery.push(keyXY(x,y));
    state.ponds=['12,8','12,9','13,9','14,9','12,10','13,10','14,10','13,11','14,11'];
    state.paths=['8,8','9,8','10,8','11,8','13,8','14,8','15,8','15,7','15,6','16,6'];
    state.bridges=[{type:'plankBridge',axis:'x',x:12,y:8}];
    state.buildings=state.buildings.filter(b=>b.type==='worldtree');
    const tree=state.buildings[0];if(tree){tree.x=23;tree.y=17;}
    state.staff=[];state.guests=[];
    whale=actor(8401,'whale',10,8);state.monsters=[whale];
    buildMode=null;moveMode=null;selectedBuilding=null;stopWalkCamera();
    center(12.5,9.1,1.55);renderUI(true);drawWorld(0);
  }
  function verify(){
    const checks=[],ok=(cond,msg)=>checks.push(assert(cond,msg));
    const types=SPECIES.map((m,kind)=>({kind,id:m.id,asset:townMotionSpecies.get(m.id)}));
    for(const m of types){
      const expected=swimmingGaits.has(m.asset?.motion);
      const bubble=(x,y)=>waterBubble12656({x,y},m.asset);
      ok(bubble(11,8)===expected&&bubble(11,9)===expected&&bubble(12,8)===expected&&!bubble(13,9),m.id);
    }
    ok(types.filter(x=>swimmingGaits.has(x.asset?.motion)).length===14,'14 swimming species');
    ok(isWalkable(12,8)&&bridgeConnected(bridgeAt(12,8)),'existing bridge is connected and walkable');
    ok(!canBuild(12,8,null,false,'pondFloatLeaf')&&!canBuild(11,8,null,false,'pondFloatLeaf')&&!canBuild(11,9,null,false,'pondFloatLeaf'),'bridge / road / grass rejected');
    ok(canBuild(13,9,null,false,'pondFloatLeaf')&&isBoatWater(13,9),'open water accepted');
    ok(facilityCountCap193('pondFloatLeaf',9)===0&&facilityCountCap193('pondFloatLeaf',10)===Infinity,'unlock and unlimited');
    const before={coins:state.coins,fame:state.fame,build:state.metrics.build,path:JSON.stringify(whale.path)};
    place('pondFloatLeaf',13,9);leaf=state.buildings.find(b=>b.type==='pondFloatLeaf');
    ok(!!leaf&&state.coins===before.coins-210&&state.fame===before.fame&&state.metrics.build===before.build,'placement without fame or building rewards');
    ok(JSON.stringify(whale.path)===before.path&&isBoatWater(13,9),'placement leaves paths and water passability untouched');
    ok(!canBuild(13,9,null,false,'pondFloatLeaf')&&!canBuild(13,9,null,false,'farm'),'occupied tile cannot be built over');
    ok(!!bridgePlan('plankBridge',{x:13,y:9},'x').error&&blocksTerrainBrush130('pondErase',13,9),'bridge or fill cannot overwrite leaf');
    ok(canBuild(13,9,leaf.id,true,leaf.type,2),'placed leaf can rotate');
    const facings=new Set([0,1,2,3].map(i=>pondLeafIcon12656(i).toDataURL()));ok(facings.size===4,'four distinct orientations');
    const walk=actor(9011,'mofu',13,8.2);state.monsters.push(walk);stepPondLeaves12656();walk.y=9;stepPondLeaves12656();
    ok(!pondLeafReactions12656.has(leaf),'land monster does not react');state.monsters.pop();
    whale.x=12;whale.y=8;stepPondLeaves12656();whale.x=13;whale.y=8;stepPondLeaves12656();
    ok(!pondLeafReactions12656.has(leaf),'bridge and shore do not react');
    whale.y=9;stepPondLeaves12656();
    ok(pondLeafReactions12656.has(leaf),'whale crossing pond leaf reacts');
    townSceneSeconds+=2;stepPondLeaves12656();
    ok(townSceneSeconds-pondLeafReactions12656.get(leaf).at>1.18,'stationary fish does not retrigger');
    drawWorld(0);
    whale.x=10;whale.y=8;pondLeafReactions12656.delete(leaf);pondLeafByActor12656.delete(whale);
    selectedBuilding=null;renderUI(true);
    return checks.length;
  }
  function frame(x,y,t){
    whale.x=x;whale.y=y;townSceneSeconds=t;
    const pose=townMotionPose(whale);
    pose.facing=t<2.05?0:1;pose.frame=1+Math.floor(t*7)%2;
    if(isBoatWater(Math.round(x),Math.round(y))){
      wetResidents.set(whale,{ranch:state,bank:leaf});
      const surface=.74*Math.max(0,1-Math.abs(t-3.1)/.52);
      townSceneActors.set(whale,{role:'swim',surface,venue:{site:leaf},phase:'swimming'});
    }else{wetResidents.delete(whale);townSceneActors.delete(whale);}
    stepPondLeaves12656();drawWorld(t*1000);
    const points=[tile(10,8),tile(12,8),tile(13,9)];
    return {png:canvas.toDataURL().split(',')[1],box:canvas.getBoundingClientRect().toJSON(),points};
  }
  function prepareUI(){
    state.monsters=[];state.speed=0;state.starterGuide='done';tab='build';facilityRole='decor';
    if(mobileMedia12521?.matches)mobileSetPane12521('menu');renderUI(true);
    if(document.querySelector('dialog[open]'))for(const d of document.querySelectorAll('dialog[open]'))d.close();
  }
  function openMap(){if(mobileMedia12521?.matches)mobileSetPane12521('map');}
  return {configure,verify,frame,tile,center,state,prepareUI,openMap,mobileDebug:()=>({mode:buildMode,pane:mobilePane12521,armed:entranceTap1258,hover,rect:canvas.getBoundingClientRect().toJSON(),point:tile(13,9),valid:canBuild(13,9,null,false,'pondFloatLeaf'),bound:document.elementFromPoint(tile(13,9).x,tile(13,9).y)?.id}),get mode(){return buildMode},get leaf(){return leaf},reloaded:()=>({leaf:state.buildings.find(b=>b.type==='pondFloatLeaf'),water:isBoatWater(13,9),bridge:!!bridgeAt(12,8)})};
})();
