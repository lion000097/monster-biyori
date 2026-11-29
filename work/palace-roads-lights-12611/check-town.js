// Injected into disposable copies of the game by the review runner.
window.whiteRoadReview = (() => {
  function assert(ok, name) { if (!ok) throw Error(name); }
  function reset(hour = 12) {
    state.speed = 0; state.starterGuide = 'done'; state.sceneCamera81 = false;
    stopWalkCamera(); stopTerrainEditing(); buildMode = null; hover = null; guideMarker = null;
    state.buildings = []; state.monsters = []; state.staff = []; state.guests = [];
    state.paths = []; state.ponds = []; state.stoneTiles = {};
    state.removedDefaultPaths = []; state.clearedPonds = []; state.clearedScenery = [];
    state.zones = ZONES.map((_, i) => i);
    for (let y = MIN_Y; y < H; y++) for (let x = MIN_X; x < W; x++) {
      const key = keyXY(x,y);
      state.removedDefaultPaths.push(key); state.clearedPonds.push(key); state.clearedScenery.push(key);
    }
    state.day = 2; while (weatherInfo().name !== '晴れ' || weatherInfo(state.day - 1).name === '雨') state.day++;
    state.economy.festival = false; state.hour = hour; tickAccum = .4; worldAnimationMs = 4200;
  }
  function lot(type, x, y, facing, level = 1) {
    const {w,h} = buildingMeta(type, facing);
    const b = {type, id:87910+x*100+y, x, y, w, h, facing, level};
    state.buildings.push(b); return b;
  }
  function pave(x,y,surface) {
    const key = keyXY(x,y);
    if (!state.paths.includes(key)) state.paths.push(key);
    state.stoneTiles[key] = surface;
  }
  function view(width,height,px,py) {
    canvas.width=width; canvas.height=height; VW=width/T; VH=height/T; zoom=1;
    const center=unprojectGround(px,py);
    cameraX=center.x-VW/2; cameraY=center.y-VH/2;
    drawWorld(4200);
    return canvas.toDataURL('image/png');
  }
  function palace(face,white) {
    reset();
    const b=lot('palace',6,6,face);
    for(let i=0;i<4;i++)for(const t of [2.5/6,3.5/6]){
      const [x,y]=frontPoint(b.type,b.x,b.y,face,t,i+.5);
      pave(Math.floor(x),Math.floor(y),white?'white':true);
    }
    const gates=entranceRoads(b);assert(gates.length===2,'two gate tiles on face '+face);
    assert(gates.every(([x,y])=>residentRoad(x,y)&&isWalkable(x,y)),'gate walkability');
    const r=plotImageRect(b), data=view(460,340,r.x+192,r.y+228);
    const door=projectGround(...frontPoint(b.type,b.x,b.y,face,.5,0));
    const origin=mapScreenOrigin();
    return {data,gate:[door.x+origin.x,door.y+origin.y],gates,origin};
  }
  function lamps(face,hour) {
    reset(hour);
    const a=lot('acornLamp',8,9,face), b=lot('lamp211',10,7,face,4);
    for (const lamp of [a,b]) {
      for(let i=-1;i<=1;i++)pave(lamp.x,lamp.y+i,true);
    }
    const main=plotImageRect(a), other=plotImageRect(b);
    const image=view(248,114,(main.x+32+other.x+40)/2,(main.y+other.y)/2+40);
    const o=mapScreenOrigin();
    return {data:image,rects:[main,other].map(r=>[r.x+o.x,r.y+o.y,r.w,r.h])};
  }
  function brushes() {
    reset();state.coins=1000;
    const range=(start,end,mode)=>terrainRowPlan12527({x:start,y:6},{x:end,y:6},mode);
    const road=(x)=>roadSurface(x,6), bill=state.economy.expense;
    lot('acornLamp',9,6,1);
    assert(!blocksTerrainBrush130('white',9,6),'road below acorn lantern');
    assert(placeTerrainRow12527(range(8,10,'white')),'3-cell road');
    assert([8,9,10].every(x=>road(x)==='white'&&residentRoad(x,6)),'walkable white road under decoration');
    assert(state.coins===700&&state.economy.expense===bill+300,'cost of three cells');
    assert(range(8,10,'white').gold===0&&!placeTerrainRow12527(range(8,10,'white')),'no charge on repeat');
    assert(undoMapEdit1258()&&state.coins===1000&&[8,9,10].every(x=>!isPath(x,6)),'row undo');
    putTerrain('stone',8,6);putTerrain('brick',9,6);pave(10,6,true);
    assert(road(8)==='stone'&&road(9)==='brick','old surface formats');
    const coins=state.coins;
    assert(placeTerrainRow12527(range(8,10,'white'))&&state.coins===coins-300,'replace mixed row');
    assert(undoMapEdit1258()&&road(8)==='stone'&&road(9)==='brick'&&road(10)==='stone','undo restores surfaces');
    state.coins=99;
    assert(!!range(8,8,'white').error&&!placeTerrainRow12527(range(8,8,'white'))&&state.coins===99,'insufficient gold row');
    putTerrain('white',8,6);assert(state.coins===99&&road(8)==='stone','insufficient gold tap');
    state.coins=300;putTerrain('white',8,6);putTerrain('white',8,6);
    assert(state.coins===200&&road(8)==='white','single charge');
    assert(placeTerrainRow12527(range(8,8,'roadErase'))&&!isPath(8,6)&&!state.stoneTiles[keyXY(8,6)],'erase');
    assert(undoMapEdit1258()&&road(8)==='white','undo erase');
    const b=lot('palace',10,10,0);
    const [gx,gy]=frontPoint(b.type,b.x,b.y,0,2.5/6,.5).map(Math.floor);
    putTerrain('white',gx,gy);
    assert(entranceRoads(b).length===1,'guard setup');
    assert(!!terrainRowPlan12527({x:gx,y:gy},{x:gx,y:gy},'roadErase').error,'last entrance guard');
    const blob={paths:['1,2','2,2','3,2','4,2'],stoneTiles:{'1,2':true,'2,2':'brick','3,2':'white','4,2':'bad','-100,-100':'white'}};
    loadStoneTiles(blob);assert(Object.keys(blob.stoneTiles).length===3,'load valid walkable floor values only');
    const previousSave=save,oldCoins=state.coins,oldSurface=road(10);let attempted=false,failed=false;
    try {save=()=>{attempted=true;return false;};failed=!placeTerrainRow12527(range(10,10,'white'));}
    finally {save=previousSave;}
    assert(attempted&&failed&&oldCoins===state.coins&&oldSurface===road(10),'failed save rollback');
    assert(save(true),'save new road');
    return {threeCells:300,oldSurfaces:true,undo:true,erase:true,underDecor:true,entranceGuard:true,rollback:true};
  }
  function inputScene(){
    reset();state.coins=1600;
    const p=projectGround(9.5,7.5);
    zoom=1;const c=unprojectGround(p.x,p.y);cameraX=c.x-VW/2;cameraY=c.y-VH/2;
    drawWorld(4200);
  }
  function screenPoint(x,y){
    const r=canvas.getBoundingClientRect(),p=projectGround(x+.5,y+.5),o=mapScreenOrigin();
    return {x:r.x+(p.x*zoom+o.x)*r.width/(VW*T),y:r.y+(p.y*zoom+o.y)*r.height/(VH*T)};
  }
  return {
    ready:()=>!!meadowTerrain&&facilitySheetReady&&townFacilities1263.quality()>0,
    rank:()=>townFacilities1263.quality(), pause:()=>{state.speed=0;},
    palace, lamps, brushes,inputScene,screenPoint, save:()=>save(true),
    wallet:()=>state.coins, surfaces:(x,y)=>[isPath(x,y),roadSurface(x,y)],
    art:(type,face)=>townFacilities1263.mapFrame(type,1,face).art.toDataURL(),
    lowPower:()=>powerModeActive12550(), lowPowerSet:(on)=>{powerMode12550=on;},
    selected:()=>terrainMode
  };
})();
