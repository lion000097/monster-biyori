// Visitor routes prefer continuous roads, but can still cross walkable grass.
// An off-road step costs three times a road step, so extremely long routes
// do not stall commerce. Use integer buckets and the current map snapshot.
const guestDirs12664=[[0,-1],[1,0],[0,1],[-1,0]];
function guestRoadSearch12664(start,visit){
  if(!isWalkable(...start))return;
  const key=keyXY(...start),root={p:start,previous:null,cost:0,road:residentRoad(...start)};
  const open=[[root]],best=new Map([[key,root]]);
  for(let cost=0;cost<open.length;cost++){
    const bucket=open[cost];
    if(!bucket)continue;
    for(const node of bucket){
      const [x,y]=node.p;
      if(best.get(keyXY(x,y))!==node)continue;
      if(visit(node))return;
      for(const [dx,dy] of guestDirs12664){
        const u=x+dx,v=y+dy,id=keyXY(u,v),old=best.get(id);
        if((old&&old.cost<=cost+1)||!isWalkable(u,v)||!streetEdge(x,y,u,v))continue;
        const road=residentRoad(u,v),nextCost=cost+(road&&node.road?1:3);
        if(old&&old.cost<=nextCost)continue;
        const next={p:[u,v],previous:node,cost:nextCost,road};
        best.set(id,next);(open[nextCost]??=[]).push(next);
      }
    }
  }
}
function guestRoadRoute12664(sx,sy,x,y){
  const start=[Math.round(sx),Math.round(sy)];
  const target=[Math.round(x),Math.round(y)];
  if(start[0]===target[0]&&start[1]===target[1])return [];
  if(!isWalkable(...target))return [];
  if(!isWalkable(...start))return pathTo(...start,...target);
  let path=[];
  guestRoadSearch12664(start,node=>{
    if(node.p[0]!==target[0]||node.p[1]!==target[1])return false;
    for(;node.previous;node=node.previous)path.push(node.p);
    path.reverse();return true;
  });
  return path;
}
function guestPreferredDoor12664(site){
  const doors=site?entranceRoads(site):[];
  if(doors.length)return rnd(doors);
  const target=site?[site.x,site.y]:[10,8];
  const road=nearestResidentRoad(...target);
  if(road&&Math.hypot(road.x-target[0],road.y-target[1])<=4)return [road.x,road.y];
  return nearestPlace(12,9,...target);
}
