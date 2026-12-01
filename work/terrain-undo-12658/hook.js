window.terrainQA=(()=>{
  const tile=(x,y)=>{const o=mapScreenOrigin(),p=projectGround(x+.5,y+.5),r=canvas.getBoundingClientRect();return {x:r.left+(o.x+p.x*zoom)*r.width/(VW*T),y:r.top+(o.y+p.y*zoom)*r.height/(VH*T)};};
  function configure(){
    state.villageLv=30;state.coins=999999;state.speed=0;state.hour=14;state.day=4;state.starterGuide='done';
    state.zones=ZONES.map((_,i)=>i);
    state.clearedScenery=[];state.clearedPonds=[...DEFAULT_POND_KEYS];state.removedDefaultPaths=[...DEFAULT_PATH_KEYS];
    for(let x=8;x<=17;x++)for(let y=3;y<=12;y++)state.clearedScenery.push(keyXY(x,y));
    state.ponds=[];state.paths=[];state.stoneTiles={};state.bridges=[];
    state.buildings=state.buildings.filter(b=>b.type==='worldtree');
    const tree=state.buildings[0];if(tree){tree.x=22;tree.y=15;}
    state.staff=[];state.monsters=[];state.guests=[];
    mapUndo1258=null;stopTerrainEditing();stopWalkCamera();buildMode=null;moveMode=null;selectedBuilding=null;
    finishBuild();
  }
  function finishBuild(){
    tab='build';facilityRole='terrain';zoom=1.1;cameraX=13-VW/(2*zoom);cameraY=8-VH/(2*zoom);
    if(mobileMedia12521?.matches)mobileSetPane12521('menu');
    for(const d of document.querySelectorAll('dialog[open]'))d.close();
    renderUI(true);
  }
  function center(x,y){cameraX=x-VW/(2*zoom);cameraY=y-VH/(2*zoom);}
  const read=(x,y)=>({path:isPath(x,y),pond:isPond(x,y),scenery:sceneryAt(x,y),paving:state.stoneTiles[keyXY(x,y)],coins:state.coins,xp:state.villageXp,expense:state.economy.expense,building:getBuildingAt(x,y)?.type,bridge:bridgeAt(x,y)?.type});
  function clearFixture(){
    const points=[];
    for(let y=1;y<=14;y++)for(let x=1;x<=23;x++)if(sceneryAt(x,y)&&!isPath(x,y)&&!isPond(x,y))points.push([x,y]);
    const stone=points.find(([x,y])=>sceneryAt(x,y)==='stone');
    const tree=points.find(([x,y])=>sceneryAt(x,y)==='tree');
    return {stone,tree};
  }
  const block=(x,y,on)=>{const t='flowerGrassBlock';if(on)state.buildings.push({id:8801,type:t,x,y,level:1,facing:0});else state.buildings=state.buildings.filter(b=>b.id!==8801);};
  return {tile,configure,center,read,finishBuild,clearFixture,block,
    mode:()=>({terrain:terrainMode,clear:clearMode,drag:terrainDragging,hidden:$('mapTerrainCancel12657').hidden,undo:$('mapTerrainUndo12658').textContent,
    count:terrainUndoEntry12658(mapUndo1258)?1+Number(!!mapUndo1258.previous):0,
    role:facilityRole,bar:$('mapTerrainLabel12657').textContent}),
    openMenu:()=>mobileSetPane12521('menu')};
})();
