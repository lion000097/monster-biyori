const placementHintText12647={
  bounds:'地図の端には置けないよ', locked:'まだ開拓していないマスがあるよ',
  stone:'石があるよ。先に整地してね', tree:'木があるよ。先に整地してね',
  pond:'池があるよ。池うめをしてね', bridge:'橋と重なっているよ',
  lot:'別の建物と重なっているよ', path:'道と重なっているよ',
  actor:'仲間がいるよ。通り過ぎるまで待ってね',
  water:'光っている側に池が必要だよ', road:'光っている入口側に道をつないでね',
  roadside:'光っている側を道につないでね', closes:'別の施設の入口の道をふさいでいるよ'
};
function placementIssues12647(b,moving=null){
  const gardenMove=moving?.type==='worldtree',kind=b.type,facing=validFacing(b.facing);
  const {w,h}=buildingMeta(kind,facing),issues=[];
  const add=(x,y,key)=>issues.push({x,y,key});
  for(let y=b.y;y<b.y+h;y++)for(let x=b.x;x<b.x+w;x++){
    if(x<=MINX||x>=MAXX-1||y<=MINY||y>=MAXY-1){add(x,y,'bounds');continue;}
    if(!unlocked(x,y)){add(x,y,'locked');continue;}
    const scenery=sceneryAt(x,y);
    if(scenery){add(x,y,scenery==='stone'?'stone':'tree');continue;}
    if(bridgeAt(x,y)){add(x,y,'bridge');continue;}
    if(!gardenMove&&isPond(x,y)){add(x,y,'pond');continue;}
    const other=getBuildingAt(x,y);
    if(other&&other.id!==moving?.id){add(x,y,'lot');continue;}
    if(!gardenMove&&((isPath(x,y)&&!acceptsPavedGround12625(kind))||
      (kind==='acorn250'&&(isPath(x,y)||STATE.stoneTiles?.[keyXY(x,y)])))){add(x,y,'path');continue;}
    if(!moving&&kind!=='roseArch250'&&[...STATE.monsters,...STATE.staff].some(a=>Math.round(a.x)===x&&Math.round(a.y)===y))add(x,y,'actor');
  }
  if(gardenMove&&(b.x+6>=MAXX||b.y+6>=MAXY)&&!issues.length)add(b.x+w-1,b.y+h-1,'bounds');
  if(issues.length)return issues;
  if(!placementRoad130(kind,b.x,b.y,facing,moving)){
    const needsWater=PLAYDECOR[kind]?.waterSide;
    if(needsWater){
      for(const {w:[x,y]} of bankEdge(b,facing))add(x,y,'water');
    }else if(kind==='acorn250'){
      for(const [x,y] of neighbors(b.x,b.y))if(unlocked(x,y)&&!blockedScenery(x,y)&&!getBuildingAt(x,y))add(x,y,'roadside');
      if(!issues.length)for(const [x,y] of neighbors(b.x,b.y))add(x,y,'roadside');
    }else{
      // Select one useful position nearest the doorway. The same restricted
      // entrance indices as frontRoads apply to the tower and garden.
      const n=facing%2?h:w,candidates=[];
      for(let i=0;i<n;i++){
        if(kind==='monsterGarden'&&i!==Math.floor(gardenAlong(facing)*4)||kind==='tower'&&n===3&&i!==1)continue;
        const [x,y]=frontPoint(kind,b.x,b.y,facing,(i+.5)/n,.5,{w,h}).map(Math.floor);
        candidates.push({x,y,d:Math.abs(i+.5-n/2),free:unlocked(x,y)&&!blockedScenery(x,y)&&!getBuildingAt(x,y)});
      }
      candidates.sort((a,b)=>Number(b.free)-Number(a.free)||a.d-b.d);
      if(candidates[0])add(candidates[0].x,candidates[0].y,'road');
    }
    return issues;
  }
  if(gardenMove||acceptsPavedGround12625(kind)&&kind!=='roseArch250'&&!roadOrnament(kind))
    for(const lot of STATE.buildings){
      if(!facilityLosesRoad12558(lot,(x,y)=>areaContains(b,x,y),moving?.id??null,moving))continue;
      for(const [x,y] of entranceRoads(lot))if(areaContains(b,x,y))add(x,y,'closes');
    }
  return issues;
}
function paintPlacementCells12647(issues){
  for(const tile of issues){
    if(tile.x<MINX||tile.y<MINY||tile.x>=MAXX||tile.y>=MAXY)continue;
    const supply=['road','roadside','water'].includes(tile.key);
    DRAWCTX.save();
    drawGroundLoop(tile,1,1);
    DRAWCTX.fillStyle=supply?'#ffcf5788':'#ff695b88';DRAWCTX.fill();
    DRAWCTX.lineWidth=4;DRAWCTX.strokeStyle='#432f27';DRAWCTX.stroke();
    DRAWCTX.lineWidth=2;DRAWCTX.strokeStyle=supply?'#ffe899':'#ffb3a2';DRAWCTX.stroke();
    const p=projectGround(tile.x+.5,tile.y+.5);
    DRAWCTX.font='bold 13px system-ui';DRAWCTX.textAlign='center';
    DRAWCTX.lineWidth=3;DRAWCTX.strokeText(supply?'+':'×',p.x,p.y+4);
    DRAWCTX.fillStyle='#fff8e7';DRAWCTX.fillText(supply?'+':'×',p.x,p.y+4);
    DRAWCTX.restore();
  }
}
function drawPlacementHints12647(b,moving,valid){
  if(!valid)paintPlacementCells12647(placementIssues12647(b,moving));
}
function placementStatus12647(target){
  if(!HOVER||!target?.preview)return '';
  const b={type:target.type,x:HOVER.x,y:HOVER.y,facing:target.direction};
  const moving=MOVE!=null?target.building:null;
  if(canBuild(b.x,b.y,moving?.id??null,!!moving,b.type,b.facing))return '';
  const issues=placementIssues12647(b,moving),key=issues[0]?.key;
  return placementHintText12647[key]??'ここには置けないよ。場所や向きを変えてね';
}
$('facingRoadStatus').setAttribute('aria-live','polite');
