window.reviewScene=()=>{
  state.speed=0;state.day=1;state.hour=12;
  state.sceneCamera81=false;
  state.zones=ZONES.map((_,i)=>i);
  for(const [x,y] of [[16,6],[16,5],[16,4],[17,4],[18,4],[18,8],[18,9],[18,10]])state.paths.push(keyXY(x,y));
  for(let y=1;y<=5;y++)state.stoneTiles[keyXY(10,y)]=true;
  state.ponds.push(keyXY(14,3));
  const layoutHash=JSON.stringify([state.paths,state.ponds,state.stoneTiles,state.clearedScenery,state.buildings.map(b=>[b.type,b.x,b.y,b.facing])]);
  const topology=[];
  for(let y=0;y<=21;y++)for(let x=1;x<=25;x++)topology.push([x,y,isPond(x,y),isPath(x,y),sceneryAt(x,y),isWalkable(x,y)]);
  const report={
   build:state.buildings.map(b=>({type:b.type,x:b.x,y:b.y,facing:b.facing,front:frontPoint(b.type,b.x,b.y,b.facing,.5,.5),roads:entranceRoads(b)})),
   roads:state.paths,monsters:state.monsters.map(o=>[o.id,o.kind,o.x,o.y]),staff:state.staff.map(o=>[o.id,o.x,o.y]),zones:state.zones,
   defaultPond:[...DEFAULT_POND_KEYS],defaultRoad:[...DEFAULT_PATH_KEYS],
  };
  canvas.width=784;canvas.height=512;VW=canvas.width/T;VH=canvas.height/T;zoom=1;
  const origin={x:164,y:-112},ctr=unprojectGround(canvas.width/2-origin.x,canvas.height/2-origin.y);
  cameraX=ctr.x-VW/2;cameraY=ctr.y-VH/2;
  drawWorld(1600);
  return {...report,layoutHash,topology,origin:mapScreenOrigin(),png:canvas.toDataURL('image/png')};
};
