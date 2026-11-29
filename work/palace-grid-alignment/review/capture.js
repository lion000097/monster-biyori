window.alignmentReview = (() => {
  const faces=['down','left','up','right'];
  function turn(u,v,d,s){return [[u,v],[s-v,u],[s-u,s-v],[v,s-u]][d];}
  function street(type,face,hour,width,height){
    state.sceneCamera81=false;state.starterGuide='done';state.speed=0;
    stopWalkCamera();setZoom(1);buildMode=null;selectedBuilding=null;selectedMonster=null;hover=null;guideMarker=null;
    while(weatherInfo().name!=='晴れ')state.day++;
    state.monsters=[];state.staff=[];state.guests=[];state.ponds=[];state.economy.festival=false;state.paths=[];state.stoneTiles={};
    state.clearedScenery=[];state.clearedPonds=[];state.removedDefaultPaths=[];
    for(let y=-10;y<23;y++)for(let x=-10;x<26;x++){
      const key=keyXY(x,y);state.clearedScenery.push(key);state.clearedPonds.push(key);state.removedDefaultPaths.push(key);
    }
    const s=type==='palace'?6:type==='monsterBellStand'?2:3;
    const src=state.buildings.find(b=>b.type===type)||{type,level:1,id:74012};
    const b={...src,x:3,y:3,type,w:s,h:s,level:1,facing:face};
    state.buildings=[b];
    const path=(u,v,surface)=>{
      const [x,y]=turn(u+.5,v+.5,face,s);
      const key=keyXY(b.x+Math.floor(x),b.y+Math.floor(y));state.paths.push(key);if(surface)state.stoneTiles[key]=true;
    };
    if(type==='palace'){
      for(let u=2;u<4;u++)for(let v=s;v<s+5;v++)path(u,v,true);
    }else if(type==='monsterBellStand'){
      // A parallel stone lane gives the viewer an independent ground-axis reference.
      for(let v=-4;v<7;v++) path(-1,v,true);
    }else{
      for(let u=-3;u<6;u++)path(u,3,false);
    }
    state.hour=hour;tickAccum=.4;worldAnimationMs=4200;
    canvas.width=width;canvas.height=height;VW=width/T;VH=height/T;
    const r=plotImageRect(b),center=type==='palace'?[r.x+192,r.y+258]:type==='royalAudienceRoom'?[r.x+96,r.y+124]:[r.x+64,r.y+87];
    const c=unprojectGround(...center);cameraX=c.x-VW/2;cameraY=c.y-VH/2;
    drawWorld(worldAnimationMs);
    const origin=mapScreenOrigin(),project=(u,v)=>{const [a,c]=turn(u,v,face,s),p=projectGround(b.x+a,b.y+c);return [origin.x+p.x,origin.y+p.y];};
    const gates=entranceRoads(b);
    return {data:canvas.toDataURL(),gates,paths:state.paths.slice(),mouth:[project(2,6),project(3,6),project(4,6)],away:[project(2,7),project(3,7),project(4,7)]};
  }
  function quality(){return quietArt.quality()===2&&townFacilities1263.quality()===2;}
  return {street,quality};
})();
