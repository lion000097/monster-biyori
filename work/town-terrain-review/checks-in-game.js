window.reviewExport=()=>{if(!save(true))throw Error('Baseline save failed');return {key:SAVE_KEY,value:localStorage.getItem(SAVE_KEY)}};
window.reviewChecks=()=>{
  const fields=()=>({
    buildings:state.buildings.map(b=>[b.type,b.x,b.y,b.level,b.facing??0]), paths:[...state.paths],
    stone:{...state.stoneTiles}, ponds:[...state.ponds],clearedPonds:[...state.clearedPonds],
    erasedPaths:[...state.removedDefaultPaths], cleared:[...state.clearedScenery],
    coins:state.coins,zones:[...state.zones],creatures:state.monsters.map(m=>[m.id,m.kind,m.name]),roads:state.buildings.map(entranceRoads)
  });
  const logical=()=>{const result=[];for(let y=MIN_Y;y<H;y++)for(let x=MIN_X;x<W;x++){
    result.push((unlocked(x,y)?1:0)|(isWalkable(x,y)?2:0)|(isPath(x,y)?4:0)|(isPond(x,y)?8:0)|
      (sceneryAt(x,y)==='tree'?16:0)|(sceneryAt(x,y)==='stone'?32:0)|(getBuildingAt(x,y)?64:0));
  }return result};
  const initial=fields(), tiles=logical();
  const beforePaint=JSON.stringify(fields());
  for(const z of [1,.45,1]){
    zoom=z;drawWorld(1616);
  }
  const pure=JSON.stringify(fields())===beforePaint;
  const row=(mode,x,y,dx,dy)=>{
    const plan=terrainRowPlan12527({x,y},{x:x+dx,y:y+dy},mode);
    if(plan.error||!placeTerrainRow12527(plan))throw Error(mode+' failed: '+plan.error);
    drawWorld(1616);
    return {mode,cost:plan.gold,cells:plan.cells.map(p=>[p.x,p.y,isPath(p.x,p.y),isPond(p.x,p.y),Boolean(state.stoneTiles[keyXY(p.x,p.y)]),isWalkable(p.x,p.y)])};
  };
  const outcomes=[];
  const ux=12,uy=2;
  outcomes.push(row('pond',ux,uy,2,0),row('pondErase',ux,uy,2,0),row('road',ux,uy,2,0),
    row('stone',ux,uy,2,0),row('roadErase',ux,uy,2,0));
  const removed=[];
  for(const [x,y] of [[17,2],[19,9]]){
    const kind=sceneryAt(x,y),price=state.coins;
    clearScenery(x,y);
    removed.push([kind,price-state.coins,sceneryAt(x,y),isWalkable(x,y)]);
  }
  const stateAfter=fields();
  const qa={loaded:didLoad,initial,tiles,pure,outcomes,removed,stateAfter};
  if(typeof meadowTerrain==='undefined'||!meadowTerrain)return qa;
  // Sample both sides of every open axial join for all eight-neighbour
  // patterns. Other terrain and foreground actors stay out of the sample.
  const x=12,y=2, offsets=[[0,-1],[1,0],[0,1],[-1,0],[-1,-1],[1,-1],[1,1],[-1,1]];
  const changed=new Set([keyXY(x,y),...offsets.map(([a,b])=>keyXY(x+a,y+b))]);
  const origPaths=state.paths,origPonds=state.ponds,origStone=state.stoneTiles;
  const pBase=origPaths.filter(k=>!changed.has(k)),wBase=origPonds.filter(k=>!changed.has(k));
  let samples=0, masks=0, nonempty=0;
  const failures=[];
  const inspect=(tile,a,b,kind,mask,side)=>{
    const c=tile.getContext('2d').getImageData(0,0,2*T,T).data;
    for(const t of [.36,.50,.64]) {
      let u=a??t, v=b??t;
      const i=Math.floor(T+T*(u-v)),j=Math.floor(T*(u+v)/2),off=4*(j*2*T+i);
      const [r,g,bl,alpha]=c.subarray(off,off+4);samples++;
      const ok=kind==='pond'?g>r+16&&bl>r+18:kind==='road'?r>g+12:Math.abs(r-g)<24&&g-bl<32;
      if(alpha!==255||!ok)failures.push([kind,mask,side,t,[r,g,bl,alpha]]);
    }
  };
  try{
    for(const kind of ['road','stone','pond'])for(let mask=0;mask<256;mask++){
      const act=[keyXY(x,y),...offsets.flatMap(([a,b],i)=>(mask&(1<<i))?[keyXY(x+a,y+b)]:[])];
      state.paths=kind==='pond'?pBase:pBase.concat(act);state.ponds=kind==='pond'?wBase.concat(act):wBase;
      state.stoneTiles=kind==='stone'?Object.assign({},origStone,Object.fromEntries(act.map(k=>[k,true]))):origStone;
      const center=meadowTerrain.tile(x,y,'春',kind);
      if(center.width===64&&center.height===32)nonempty++;
      masks++;
      const insets=[[null,.028],[.972,null],[null,.972],[.028,null]];
      for(let side=0;side<4;side++)if(mask&(1<<side)){
        const [dx,dy]=offsets[side],other=meadowTerrain.tile(x+dx,y+dy,'春',kind);
        inspect(center,...insets[side],kind,mask,side);
        inspect(other,...insets[(side+2)%4],kind,mask,side);
      }
    }
  }finally{state.paths=origPaths;state.ponds=origPonds;state.stoneTiles=origStone}
  qa.joins={masks,samples,nonempty,failures:failures.slice(0,20),failed:failures.length};
  const seasons=[];
  for(const season of ['春','夏','秋','冬'])for(const [u,v] of [[0,0],[21,21],[-11,-11]]){
    const bitmap=meadowTerrain.tile(u,v,season,'grass');
    const d=bitmap.getContext('2d').getImageData(0,0,64,32).data;
    let filled=0;for(let i=3;i<d.length;i+=4)if(d[i]===255)filled++;
    if(filled!==1024)throw Error('Grass pixel coverage '+filled);
    seasons.push([season,u,v]);
  }
  let waterfrontSamples=0;
  try{
    for(const kind of ['road','stone'])for(let side=0;side<4;side++){
      const [dx,dy]=offsets[side],tx=x+dx,ty=y+dy;
      state.paths=pBase.concat(keyXY(tx,ty));state.ponds=wBase.concat(keyXY(x,y));
      state.stoneTiles={...origStone};if(kind==='stone')state.stoneTiles[keyXY(tx,ty)]=true;
      for(const [cx,cy,substance,face] of [[x,y,'pond',side],[tx,ty,kind,(side+2)%4]]){
        const actual=meadowTerrain.tile(cx,cy,'春',substance).getContext('2d').getImageData(0,0,2*T,T).data;
        const turf=meadowTerrain.tile(cx,cy,'春','grass').getContext('2d').getImageData(0,0,2*T,T).data;
        for(const t of [.32,.44,.56,.68]){
          const [u,v]=[[t,.023],[.977,t],[t,.977],[.023,t]][face];
          const i=4*(Math.floor((u+v)*T/2)*2*T+Math.floor(T+(u-v)*T));
          if(actual[i+3]!==255||actual.slice(i,i+3).every((c,k)=>c===turf[i+k]))throw Error('Grass gap at road to pond');
          waterfrontSamples++;
        }
      }
    }
  }finally{state.paths=origPaths;state.ponds=origPonds;state.stoneTiles=origStone}
  qa.waterfrontSamples=waterfrontSamples;

  const home=state.buildings.find(b=>b.type==='home'),previousFacing=home.facing;
  const thresholdSamples=[];
  try{
    for(let facing=0;facing<4;facing++)for(const kind of ['road','stone']){
      home.facing=facing;
      const points=[.25,.75].map(t=>frontPoint(home.type,home.x,home.y,facing,t,.5).map(Math.floor));
      state.paths=[...new Set([...origPaths,...points.map(p=>keyXY(...p))])];
      state.stoneTiles={...origStone};
      for(const p of points){
        if(kind==='stone')state.stoneTiles[keyXY(...p)]=true;
        else delete state.stoneTiles[keyXY(...p)];
      }
      for(const t of [.38,.49,.62])for(const offset of [-.15,-.11,-.06,-.02,.02,.07,.13,.21]){
        const world=projectGround(...frontPoint(home.type,home.x,home.y,facing,t,offset));
        const sx=Math.floor(world.x),sy=Math.floor(world.y),q=unprojectGround(sx+.5,sy+.5);
        const tx=Math.floor(q.x),ty=Math.floor(q.y),tp=projectGround(tx,ty);
        const type=isPath(tx,ty)?(state.stoneTiles[keyXY(tx,ty)]?'stone':'road'):'grass';
        const c=meadowTerrain.tile(tx,ty,'春',type).getContext('2d').getImageData(sx-(tp.x-T),sy-tp.y,1,1).data;
        const [r,g,bl,a]=c;
        const fits=kind==='road'?r>g+12:Math.abs(r-g)<24&&g-bl<32;
        if(!fits||a!==255)throw Error('Door sleeve '+[facing,kind,t,offset,tx,ty,Array.from(c)]);
        thresholdSamples.push([facing,kind,t,offset]);
      }
    }
  }finally{home.facing=previousFacing;state.paths=origPaths;state.stoneTiles=origStone}
  qa.thresholdSamples=thresholdSamples.length;

  qa.seasonSamples=seasons.length;
  return qa;
};
