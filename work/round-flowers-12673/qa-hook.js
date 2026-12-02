const rfColors=['roundFlowerBlock','roundFlowerBlockWhite','roundFlowerBlockBlue'];
const rfXY=(x,y)=>x+','+y;
function rfState(){
  return {
    lv:state.villageLv, grant:state.decorationGrantLevel, gold:state.coins,
    lots:state.buildings.filter(b=>rfColors.includes(b.type)).map(({type,x,y,facing})=>[type,x,y,facing]),
    roads:state.stoneTiles, pending:state.buildingUpdateDelivery?.pending,
    known:state.buildingUpdateDelivery?.known?.filter(k=>rfColors.includes(k))
  };
}
window.flowerQA={
  fixture(lv){
    const clear=[];
    for(let x=-22;x<44;x++)for(let y=-20;y<30;y++)clear.push(rfXY(x,y));
    const tree=state.buildings.find(b=>b.type==='worldtree')||{type:'worldtree',id:899,facing:0};
    Object.assign(tree,{level:lv,x:1,y:0});
    Object.assign(state,{starterGuide:'done',villageLv:lv,worldTreeLevel:lv,decorationGrantLevel:lv,
      speed:0,hour:12,coins:7500,zones:ZONES.map((_,i)=>i),clearedScenery:clear,clearedPonds:clear,
      removedDefaultPaths:clear,paths:[],stoneTiles:{},ponds:[],bridges:[],staff:[],guests:[],monsters:[],
      buildings:[tree],nextId:1000});
    for(let x=10;x<=22;x++){state.paths.push(rfXY(x,18));state.stoneTiles[rfXY(x,18)]='lightWood';}
    if(lv>=2){
      placementFacing=3;
      const plan=borderRowPlan({tile:{x:20,y:18},borderType:rfColors[0]},{x:20,y:18});
      if(plan.error)throw Error(plan.error);
      placeBorderRow(plan);
    }
    startFreshDeliveryRecord(state);
    if(!save(true))throw Error('Historical save failed');
    return rfState();
  },
  snapshot:rfState,
  ready:()=>rfColors.every(type=>ranchSheets130[type]?.img?.naturalWidth===512),
  art:(id,face)=>spriteBuildingV161(id,1,face).toDataURL(),
  cardArt:id=>ceremonyArt91(id,1).toDataURL(),
  rules(){
    return rfColors.map(id=>[id,B[id].name,B[id].unlock,constructionCost(id),B[id].w,B[id].h,
      isTownDecor(id),facilityRoles.decor.types.includes(id),facilityCountCap193(id,2)===Infinity,
      acceptsPavedGround12625(id),treeUnlockGroups91(2).find(g=>g.label==='装飾').types.includes(id)]);
  },
  available(id){return borderRowPlan({tile:{x:10,y:18},borderType:id},{x:10,y:18}).error;},
  grow(){
    const lv=state.villageLv;
    for(const r of treeRequirementStatus193(lv+1)){
      const group=state.buildings.filter(b=>b.type===r.type);
      group.forEach(b=>b.level=r.minLevel);
      while(group.length<r.need){
        const b={type:r.type,id:state.nextId++,level:r.minLevel,x:2+group.length,y:8,facing:0};
        group.push(b);state.buildings.push(b);
      }
    }
    const cost=treeCost193(lv);
    state.villageXp=villageThreshold(lv);state.magic=cost.magic;state.coins=cost.coins+4000;
    growWorldTree193();
    return rfState();
  },
  plant(id,x,y,face,length){
    placementFacing=face;
    const plan=borderRowPlan({tile:{x,y},borderType:id},{x:x+length-1,y});
    if(plan.error)throw Error(plan.error+' '+[id,x,y,length]);
    placeBorderRow(plan);
    return {price:plan.price,snapshot:rfState(),under:plan.cells.map(p=>isPath(p.x,p.y))};
  },
  menu(){
    document.querySelector('[data-tab="build"]')?.click();
    document.querySelector('[data-facility-role="decor"]')?.click();
    return rfColors.map(id=>document.querySelector('[data-action="build"][data-id="'+id+'"]')?.closest('.build-option')?.textContent);
  },
  scene(face){
    state.buildings=state.buildings.filter(b=>!rfColors.includes(b.type));
    rfColors.forEach((type,i)=>state.buildings.push({type,id:10000+i,x:16+i,y:12-i,facing:face,w:1,h:1,level:1}));
    state.hour=12;
    selectedBuilding=null;buildMode=null;hover=null;manualCamera81();guideCameraSet82(17.5,11.5,1);
    drawWorld(performance.now());
    const origin=mapScreenOrigin(), map=document.querySelector('canvas#game');
    const pos=projectGround(17.5,11.5);
    const scale=map.width/(VW*T);
    return {image:map.toDataURL(),x:(origin.x+pos.x*zoom)*scale,y:(origin.y+pos.y*zoom)*scale,scale};
  }
};
