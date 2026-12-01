const shoreAtlas=ART_JSON;
function shoreArt(type,pose,f){return townNativeFrame(type+pose,validFacing(f),shoreAtlas).canvas;}
function ribbonBlocksEntry(x,y) {
  return (STATE.bridges||[]).some(bridge=>isBridgeBank(bridge,x,y)) ||
    (isPath(x,y)&&losesRoad((u,v)=>u===x&&v===y,null));
}
function ribbonWind(ms) {
  const period=9100,cycle=Math.floor(ms/period),phase=(ms%period)-4200;
  if(phase<=0||phase>=2750)return 0;
  const t=phase/2750;
  const amplitude=Math.sin(Math.PI*t)**.72*(3.45+.65*Math.sin(phase/130));
  return (cycle%2?-1:1)*Math.min(4,Math.round(amplitude));
}
let strollRanch=null;
const shoreStrolls=new Map();
function stepShoreStrolls(dt,poll) {
  if(strollRanch!==STATE){shoreStrolls.clear();strollRanch=STATE;}
  for(const [fish,m] of shoreStrolls){
    const valid=STATE.monsters.includes(fish)&&PLOT.get(fish)===m.walk&&residentRoad(...m.door);
    if(valid&&m.points.every(p=>p===m.door||wetTile(p))&&!walkPlotLeg(fish,m.points,dt*.76))continue;
    townRelease(m);shoreStrolls.delete(fish);
  }
  if(!poll||!STATE.buildings.some(b=>b.type==='pondFloatLeaf'))return;
  for(const fish of STATE.monsters){
    if(!swimmingGaits.has(townMotionAsset(fish)?.motion)||fish.path?.length||fish.jobTarget211||
       fish.jobTask212||PLOT.has(fish))continue;
    const door=ranchTile124(fish);
    if(!residentRoad(...door)||bridgeAt(...door)||!ranchAt124(fish,door))continue;
    for(const [dx,dy] of playStepDirs){
      const water=[];let leaves=null;
      for(let n=1;n<=4;n++){
        const p=[door[0]+dx*n,door[1]+dy*n];if(!wetTile(p))break;
        water.push(p);
        const lot=getBuildingAt(...p);if(lot?.type==='pondFloatLeaf')leaves=lot;
      }
      if(!leaves||!townActorAvailable(fish,'monster',leaves))continue;
      const venue={site:leaves,members:[],mode:'pondStroll'};
      const m=townJoin(venue,fish,{door,points:[]});if(!m)break;
      m.role='swim';m.phase='swim';fish.act='池をすいすい泳いでいる';
      m.points=water.concat(water.slice(0,-1).reverse(),[m.door]);
      m.walk={site:leaves,phase:'swim',pondStroll:true,door:m.door,depth:leaves.x+leaves.y+1};
      PLOT.set(fish,m.walk);fish.facilityDoor=m.door.slice();
      shoreStrolls.set(fish,m);break;
    }
  }
}
