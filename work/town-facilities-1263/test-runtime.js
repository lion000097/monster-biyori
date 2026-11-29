window.facilityReleaseQA=(()=>{
  const get=id=>state.buildings.find(b=>b.id===id);
  let stored=null, target=null;
  function init(){
    state.speed=0;state.sceneCamera81=false;state.starterGuide='done';guideMarker=null;
    selectedBuilding=null;selectedMonster=null;hover=null;state.economy.festival=false;
    while(weatherInfo().name!=='晴れ')state.day++;
    stopWalkCamera();setZoom(1);tickAccum=0;
    return [state.day,seasonInfo().name,weatherInfo().name,state.buildings.length,zoom];
  }
  function stage(id,d){
    if(stored)throw Error('already staged');
    const src=get(id),s=buildingOf(src).w,original=entranceRoads(src);target=id;
    if(src.facing!==0||!original.length)throw Error('missing connected frontage');
    stored={};
    for(const k of ['buildings','monsters','staff','guests','paths','stoneTiles','clearedScenery','clearedPonds','ponds'])stored[k]=state[k];
    const rotate=(x,y)=>{const u=x-src.x+.5,v=y-src.y+.5,[a,b]=[[u,v],[s-v,u],[s-u,s-v],[v,s-u]][d];return [src.x+Math.floor(a),src.y+Math.floor(b)];};
    const y=src.y+s,road=[];
    for(let x=MIN_X;x<W;x++)if(isPath(x,y))road.push({cell:rotate(x,y),surface:roadSurface(x,y)});
    const b={...src,facing:d},actor=state.monsters.find(m=>m.id===482);
    state.buildings=[b];state.monsters=[{...actor}];state.staff=[];state.guests=[];
    const keys=new Set(road.map(a=>a.cell.join(',')));
    state.paths=[...keys];state.stoneTiles=Object.create(null);
    for(const row of road)if(row.surface!=='road')state.stoneTiles[row.cell.join(',')]=row.surface==='brick'?'brick':true;
    state.ponds=stored.ponds.filter(p=>!keys.has(p));
    state.clearedPonds=[...new Set([...stored.clearedPonds,...keys])];state.clearedScenery=[...new Set([...stored.clearedScenery,...keys])];
    const gates=entranceRoads(b);
    if(JSON.stringify(original.map(p=>rotate(...p).join(',')).sort())!==JSON.stringify(gates.map(p=>p.join(',')).sort()))throw Error('wrong road');
    const near=[];for(let v=-2;v<s+2;v++)for(let u=-2;u<s+2;u++)near.push([!!isWalkable(b.x+u,b.y+v),!!isPath(b.x+u,b.y+v),!!getBuildingAt(b.x+u,b.y+v)]);
    return {world:[b.x,b.y],facing:d,size:s,unlock:B[b.type].unlock,gates,near,routes:gates.map(p=>plotItinerary(b,p)),rect:plotImageRect(b,buildingOf(b),d)};
  }
  function restore(){for(const k of Object.keys(stored))state[k]=stored[k];stored=null;}
  function walk(){
    const b=get(target),actor=state.monsters[0],gate=entranceRoads(b)[Math.floor(entranceRoads(b).length/2)];
    const test={...actor,x:gate[0],y:gate[1]};state.monsters=[test];
    let visit=beginPlotWalk(test,b,gate,1),used=false,done=false,stop=null;
    if(!visit)throw Error('could not enter');
    for(let i=0;i<150;i++){
      const phase=stepPlotWalk(test,b,gate,.16,1);
      if(phase==='use'){used=true;stop=[test.x,test.y];}
      if(phase==='done'){done=true;break;}
    }
    done=done&&Math.hypot(test.x-gate[0],test.y-gate[1])<.001;
    plotWalks.delete(test);state.monsters=[actor];return {used,done,stop};
  }
  async function hash(bytes){
    return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  }
  async function shot(level,phase,hour,occlude=false,normalZoom=1,raw=false){
    const b=get(target),r=plotImageRect(b,buildingOf(b),b.facing),old=b.level;
    try{
      b.level=level;state.hour=hour;tickAccum=({sprout:.12,leaves:.48,ripe:.84})[phase];worldAnimationMs=4600;
      const n=r.w,side=Math.round(n*normalZoom);canvas.width=side;canvas.height=side;VW=side/T;VH=side/T;
      ctx.setTransform(1,0,0,1,0,0);ctx.imageSmoothingEnabled=false;ctx.fillStyle='#787766';ctx.fillRect(0,0,side,side);
      ctx.save();ctx.scale(normalZoom,normalZoom);ctx.translate(-r.x,-r.y);
      mapPickItems=[];drawLot(b,b.facing,b.level,false,0,worldAnimationMs);
      if(mapPickItems.length!==1 || mapPickItems[0].building!==b)throw Error('missing native pick');
      const art=mapPickItems[0].art;
      ctx.restore();
      if(occlude){ctx.fillStyle='#ff00ff';ctx.fillRect(0,0,side,side);}
      drawMapWeather(worldAnimationMs,null,{x:-r.x*normalZoom,y:-r.y*normalZoom},[b],new Map());
      const out=ctx.getImageData(0,0,side,side).data;
      if(occlude){
        const count=new Set();for(let i=0;i<out.length;i+=4)count.add(out[i]+','+out[i+1]+','+out[i+2]);
        return [...count];
      }
      const mask=art.getContext('2d').getImageData(0,0,art.width,art.height).data;
      if(side!==n||art.width!==n||art.height!==n)throw Error('incorrect native dimensions');
      for(let i=0;i<out.length;i+=4)if(!mask[i+3])out.fill(0,i,i+4);
      if(raw==='alpha'){const alpha=new Uint8Array(n*n);for(let i=0;i<alpha.length;i++)alpha[i]=out[i*4+3];return hash(alpha);}
      if(raw){const z=pixelSprite(n,n,g=>g.putImageData(new ImageData(out,n,n),0,0));return z.toDataURL('image/png').split(',')[1];}
      return hash(out);
    }finally{b.level=old;}
  }
  const area=()=>state.buildings.map(b=>[b.id,b.type,b.x,b.y,b.w,b.h,b.facing||0,b.level||1]);
  function identity(){
    return {tree:state.worldTreeLevel,buildings:area(),roads:[...state.paths].sort(),
      paving:Object.entries(state.stoneTiles).sort(),monsters:state.monsters.map(m=>[m.id,m.kind]),
      residents:state.staff.map(p=>[p.id,p.name]),balance:[state.food,state.coins]};
  }
  function town(h){
    state.hour=h;tickAccum=.84;worldAnimationMs=4600;canvas.width=900;canvas.height=630;VW=900/T;VH=630/T;
    const b=get(46),r=plotImageRect(b,buildingOf(b),b.facing),p=unprojectGround(r.x+r.w/2,r.y+r.h*.54);
    cameraX=p.x-VW/2;cameraY=p.y-VH/2;limitCamera();drawWorld(worldAnimationMs);
    return {visible:mapPickItems.length,image:canvas.toDataURL('image/png').split(',')[1]};
  }
  return {init,stage,restore,walk,shot,identity,town,save:()=>save(true),
    ready:()=>facilitySheetReady&&villageSheetReady&&growthArt.ready(),
    quality:()=>typeof townFacilities1263==='undefined'?0:townFacilities1263.quality(),
    version:()=>GAME_APP_VERSION};
})();
