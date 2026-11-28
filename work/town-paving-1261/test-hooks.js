window.paveQA={
  seed(){
    state.zones=ZONES.map((_,i)=>i);state.speed=0;state.day=1;state.hour=12;state.coins=7000;state.sceneCamera81=false;
    state.stoneTiles['10,4']=true;state.starterGuide='done';guideMarker=null;
    save(true);
  },
  counts(){return {coins:state.coins,expense:state.economy.expense,paths:[...state.paths],ponds:[...state.ponds],stone:{...state.stoneTiles},cleared:[...state.clearedScenery]}},
  getSave(){return {key:SAVE_KEY,data:localStorage.getItem(SAVE_KEY)}},
  wallet(n){state.coins=n;save(true)},
  loaded:didLoad,
  selected(){return terrainMode},
  layout(){const a=[];for(let y=MIN_Y;y<H;y++)for(let x=MIN_X;x<W;x++)a.push((isWalkable(x,y)?1:0)|(isPath(x,y)?2:0)|(isPond(x,y)?4:0)|(getBuildingAt(x,y)?8:0)|(sceneryAt(x,y)==='tree'?16:0)|(sceneryAt(x,y)==='stone'?32:0));return a;},
  center(x,y){zoom=1;cameraX=x-VW/2;cameraY=y-VH/2;hover=null;drawWorld(1500)},
  point(x,y){const r=canvas.getBoundingClientRect(),p=projectGround(x+.5,y+.5),o=mapScreenOrigin();
    return {x:r.x+(p.x*zoom+o.x)*r.width/(VW*T),y:r.y+(p.y*zoom+o.y)*r.height/(VH*T)};},
  update(){drawWorld(1500);return {mode:terrainMode,tab,sub:document.querySelector('[data-id="brick"]')?.outerHTML,tip:$('terrainRowStatus12527').textContent}},
  tiles(x,y){return {walk:isWalkable(x,y),path:isPath(x,y),pond:isPond(x,y),scenery:sceneryAt(x,y),surf:state.stoneTiles[keyXY(x,y)]??false}},
  legacyPut(mode,x,y){putTerrain(mode,x,y);return this.tiles(x,y)},
  rollbackTest(){
    const owner=save, wallet=state.coins;
    try{
      state.coins=2000;
      const from=JSON.stringify(this.counts());
      const plan=terrainRowPlan12527({x:12,y:1},{x:14,y:1},'brick');
      if(plan.error)throw Error(plan.error);
      let attempted=false;
      save=()=>{attempted=true; return false};
      return !placeTerrainRow12527(plan)&&attempted&&from===JSON.stringify(this.counts());
    }finally{save=owner;state.coins=wallet}
  },
  decor(){
    const type=Object.keys(townCatalog).find(id=>townCatalog[id].roadFloor&&townCatalog[id].role==='decor'),base=state.buildings,meta=buildingMeta(type,0);
    try{
      state.buildings=base.concat({type,id:12800,x:13,y:2,level:1,facing:0,w:meta.w,h:meta.h});
      return !blocksTerrainBrush130('brick',13,2)&&!blocksTerrainBrush130('stone',13,2);
    }finally{state.buildings=base}
  },
  seamChecks(){
    const x=12,y=2,dirs=[[0,-1],[1,0],[0,1],[-1,0],[-1,-1],[1,-1],[1,1],[-1,1]];
    const changed=new Set([keyXY(x,y),...dirs.map(([a,b])=>keyXY(x+a,y+b))]);
    const paths=state.paths,ponds=state.ponds,stone=state.stoneTiles,home=state.buildings.find(b=>b.type==='home'),f=home.facing;
    const p0=paths.filter(k=>!changed.has(k)),w0=ponds.filter(k=>!changed.has(k));
    let joins=0,doors=0,shore=0;
    const rgba=(tile,u,v)=>tile.getContext('2d').getImageData(Math.floor(T+(u-v)*T),Math.floor((u+v)*T/2),1,1).data;
    function asphalt(c,grass,k){
      return c[3]===255&&(k==='pond'?c[1]>c[0]+15&&c[2]>c[0]+15:k==='brick'?c[0]>c[1]+18:k==='road'?c[0]>c[1]+12:Math.abs(c[1]-c[0])<28 && c[1]-c[2]<47)&&
        c.slice(0,3).some((v,i)=>v!==grass[i]);
    }
    try{
      for(const kind of ['pond','road','stone','brick'])for(let mask=0;mask<256;mask++){
        const keys=[keyXY(x,y),...dirs.flatMap(([a,b],i)=>mask&(1<<i)?[keyXY(x+a,y+b)]:[])];
        state.paths=kind==='pond'?p0:p0.concat(keys);state.ponds=kind==='pond'?w0.concat(keys):w0;
        state.stoneTiles=(kind==='stone'||kind==='brick')?{...stone,...Object.fromEntries(keys.map(k=>[k,storedSurface(kind)]))}:stone;
        for(let side=0;side<4;side++)if(mask&(1<<side)){
          const [dx,dy]=dirs[side];
          for(const [tx,ty,j]of [[x,y,side],[x+dx,y+dy,(side+2)%4]]){
            const tile=meadowTerrain.tile(tx,ty,'春',kind),grass=meadowTerrain.tile(tx,ty,'春','grass');
            for(const t of [.36,.50,.64]){
              const [u,v]=[[t,.028],[.972,t],[t,.972],[.028,t]][j];
              if(!asphalt(rgba(tile,u,v),rgba(grass,u,v),kind))throw Error('Join '+[kind,mask,j,t,Array.from(rgba(tile,u,v))]);
              joins++;
            }
          }
        }
      }
      for(const kind of ['road','stone','brick'])for(let side=0;side<4;side++){
        const [a,b]=dirs[side],k=keyXY(x+a,y+b);state.paths=p0.concat(k);state.ponds=w0.concat(keyXY(x,y));
        state.stoneTiles={...stone};if(storedSurface(kind))state.stoneTiles[k]=storedSurface(kind);else delete state.stoneTiles[k];
        for(const [tx,ty,q,face]of [[x,y,'pond',side],[x+a,y+b,kind,(side+2)%4]]){
          const tile=meadowTerrain.tile(tx,ty,'春',q),grass=meadowTerrain.tile(tx,ty,'春','grass');
          for(const t of [.32,.44,.56,.68]){
            const [u,v]=[[t,.023],[.977,t],[t,.977],[.023,t]][face],c=rgba(tile,u,v),g=rgba(grass,u,v);
            if(c[3]!==255||c.slice(0,3).every((v,i)=>v===g[i]))throw Error('Shore gap');
            shore++;
          }
        }
      }
      for(let facing=0;facing<4;facing++)for(const kind of ['road','stone','brick']){
        home.facing=facing;
        const points=[.25,.75].map(t=>frontPoint(home.type,home.x,home.y,facing,t,.5).map(Math.floor));
        state.paths=[...new Set([...paths,...points.map(p=>keyXY(...p))])];state.stoneTiles={...stone};
        for(const p of points){if(storedSurface(kind))state.stoneTiles[keyXY(...p)]=storedSurface(kind);else delete state.stoneTiles[keyXY(...p)]}
        for(const t of [.38,.49,.62])for(const off of [-.15,-.11,-.06,-.02,.02,.07,.13,.21]){
          const world=projectGround(...frontPoint(home.type,home.x,home.y,facing,t,off)),sx=Math.floor(world.x),sy=Math.floor(world.y),q=unprojectGround(sx+.5,sy+.5);
          const tx=Math.floor(q.x),ty=Math.floor(q.y),type=isPath(tx,ty)?roadSurface(tx,ty):'grass';
          const c=rgba(meadowTerrain.tile(tx,ty,'春',type),q.x-tx,q.y-ty);
          if(!asphalt(c,[],kind))throw Error('Threshold gap '+[kind,facing,t,off,Array.from(c)]);
          doors++;
        }
      }
    }finally{state.paths=paths;state.ponds=ponds;state.stoneTiles=stone;home.facing=f}
    return {joins,doors,shore};
  },
  picture(){state.day=1;state.hour=12;state.speed=0;state.zones=ZONES.map((_,i)=>i);state.sceneCamera81=false;
    for(const [x,y] of [[16,6],[16,5],[16,4],[17,4],[18,4],[18,8],[18,9],[18,10]])if(!state.paths.includes(keyXY(x,y)))state.paths.push(keyXY(x,y));
    for(let y=1;y<=5;y++)state.stoneTiles[keyXY(10,y)]=true;
    for(const [x,y] of [[15,7],[16,7],[16,6],[16,5],[16,4],[17,4],[18,4],[17,7],[18,7],[18,8],[18,9],[18,10]])state.stoneTiles[keyXY(x,y)]='brick';
    state.ponds.push(keyXY(14,3));canvas.width=784;canvas.height=512;VW=canvas.width/T;VH=canvas.height/T;zoom=1;
    const c=unprojectGround(canvas.width/2-164,canvas.height/2+112);cameraX=c.x-VW/2;cameraY=c.y-VH/2;hover=null;guideMarker=null;
    drawWorld(1600);return canvas.toDataURL('image/png');
  }
};
