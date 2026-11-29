// The footprint on a placed tower is authoritative. A placement ghost uses the new catalogue size.
function legacyTower(b) { return b?.type === 'tower' && b.w === 4; }
function smallTower(b) { return b?.type === 'tower' && !legacyTower(b); }
function towerGateCell(b, inside) {
  const offset = inside ? -.5 : .5;
  return frontPoint('tower',b.x,b.y,b.facing,.5,offset).map(Math.floor);
}
function towerRoadSurface(b) {
  const [x,y] = towerGateCell(b,false);
  return isPath(x,y) ? roadSurface(x,y) : 'white';
}
function towerPavements(buildings) {
  const surfaces = new Map();
  for (const b of buildings) if (smallTower(b)) surfaces.set(keyXY(...towerGateCell(b,true)),towerRoadSurface(b));
  return surfaces;
}
// Neighbour masks must treat only the central corridor as a continuation of the road.
function towerRoadNeighbour(b,x,y) {
  if (!smallTower(b)) return hasLevelLot(b?.type);
  const dx = x-b.x, dy = y-b.y;
  switch (validFacing(b.facing)) {
    case 1: return dy === 1 && dx <= 1;
    case 2: return dx === 1 && dy <= 1;
    case 3: return dy === 1 && dx >= 1;
    default: return dx === 1 && dy >= 1;
  }
}
function towerGhostRoad(g,b) {
  const [x,y] = towerGateCell(b,true), kind = towerRoadSurface(b);
  const p = projectGround(x,y), season = seasonInfo().name;
  const palaces = state.buildings.filter(lot=>lot.type==='palace');
  const tile = meadowTerrain ? meadowTerrain.tile(x,y,season,kind,palaces) :
    kind==='white' ? palaceRoadTile(x,y,palaces).canvas : groundArt(x,y,season,kind==='brick'?'road':kind);
  g.drawImage(tile,p.x-T,p.y);
}
const compactTowerAtlas = new Image();
compactTowerAtlas.src = 'data:image/webp;base64,__ART__';
await compactTowerAtlas.decode();
const compactTowerFrames = new Map();
function compactTowerFrame(direction,level,menu) {
  const face=validFacing(direction), tier=menu?(level>=4?4:level>=2?2:1):0, key=face*8+tier;
  if (compactTowerFrames.has(key)) return compactTowerFrames.get(key);
  const n=192;
  const art=pixelSprite(n,n,g=>{
    if(menu) {
      const [x,y]=towerGateCell({x:0,y:0,facing:face},true);
      const p=projectGround(x,y);
      g.drawImage(palaceRoadTile(x,y).canvas,96+p.x-T,84+p.y);
    }
    g.drawImage(compactTowerAtlas,face*n,0,n,n,0,0,n,n);
    if(tier>=2)g.drawImage(compactTowerAtlas,0,384,7,7,92,168,7,7);
    if(tier>=4)g.drawImage(compactTowerAtlas,7,384,7,7,85,168,7,7);
  });
  const lightBounds=__LIGHT_BOUNDS__[face];
  const [x,y,w,h]=lightBounds;
  const patch=pixelSprite(w,h,g=>g.drawImage(compactTowerAtlas,face*n+x,n+y,w,h,0,0,w,h));
  const glow={x,y,w,h,target:patch.getContext('2d').getImageData(0,0,w,h).data,
    day:art.getContext('2d').getImageData(x,y,w,h).data};
  const result={art,glow};compactTowerFrames.set(key,result);return result;
}
const towerPreviousSprite=spriteBuildingV161;
spriteBuildingV161=function(type,level=1,direction=0) {
  return type==='tower'?compactTowerFrame(direction,level,true).art:towerPreviousSprite(type,level,direction);
};
spriteBuilding=spriteBuildingV161;

function convertPlacedTower(b,x,y) {
  const facing=validFacing(placementFacing);
  if(!placementRoad130('tower',x,y,facing,b))return toast('入口の中央1マスが道につながる位置を選んでね。','error');
  if(!canBuild(x,y,b.id,true,'tower',facing))return toast('3×3の空き地を選んでね。','error');
  const old={x:b.x,y:b.y,w:b.w,h:b.h,facing:b.facing};
  Object.assign(b,{x,y,w:3,h:3,facing});
  if(!save(true)) {
    Object.assign(b,old);
    if(old.facing===undefined)delete b.facing;
    toast('保存できなかったため、元の4×4の配置を保ちました。','error');
    return false;
  }
  repairMovePaths212(b.id);
  moveActorsOutOfWalls191();
  settleResidents(true);
  selectedBuilding=b.id;moveMode=null;
  renderUI(true);
  toast('ほしぞら展望台を3×3にしました。','success');
  return true;
}
const moveBeforeCompactTower=moveBuilding;
moveBuilding=function(x,y){
  const b=state.buildings.find(lot=>lot.id===moveMode);
  return legacyTower(b)?convertPlacedTower(b,x,y):moveBeforeCompactTower(x,y);
};
