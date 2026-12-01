function ranchStreetRoute124Safe75(a,b){
  const doors=entranceRoads(a),ends=entranceRoads(b);
  if(!doors.length||!ends.length)return false;
  const goals=new Set(ends.map(p=>keyXY(...p))), seen=new Set(), queue=[];
  for(const p of doors){
    const k=keyXY(...p);
    if(seen.has(k)||!residentRoad(...p))continue;
    if(goals.has(k))return true;
    seen.add(k);queue.push([p[0],p[1],0]);
  }
  for(let i=0;i<queue.length;i++){
    const [x,y,d]=queue[i];
    if(d>=128)continue;
    for(const [dx,dy] of DIRS){
      const nx=x+dx,ny=y+dy,k=keyXY(nx,ny);
      if(seen.has(k)||!residentRoad(nx,ny)||!streetEdge(x,y,nx,ny))continue;
      if(goals.has(k))return true;
      seen.add(k);queue.push([nx,ny,d+1]);
    }
  }
  return false;
}
