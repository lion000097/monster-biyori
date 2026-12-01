// Roofs follow the actual lot art. The eight outdoor counters stay open.
const visibleCounterTypes12652=new Set([
  'breadMarket','postcards','maskStall','stall','saplingKeeperHut','seedSwap','shoeRepair','umbrellaHut'
]);
const enclosedRoofTypes12652=new Set([
  'home','shop','lab','tower','cafe','inn','workshop','clinic','palace','hut','ranch',
  'guild212','greenhouse212','gallery212','treasureMuseum213','expeditionOffice','postOffice',
  'jobOffice','forestClock','snackDepot','forestArchive','requestOffice','relicPolisher',
  'travelOutfitter','treeGuesthouse','artHut','rainPavilion','townHall','bakery','starLodge',
  'guideOffice','tradePost','theater','restaurant','aquarium','royalAudienceRoom',
  'eggWatch','starChart','jarHut','toyRepair','bookBind','stoneStudy','specimenHut','nightHide',
  'teaRoom','grainMill','pantryDiner','musicMaker','freight','traderTent','rugShop',
  'fishKeeper','drumTower','costumes','backStage'
]);
function isRoofRoom12652(type){
  return !visibleCounterTypes12652.has(type)&&enclosedRoofTypes12652.has(type);
}
const roofRoomIcons12652={
  artHut:'✦',rainPavilion:'☂',townHall:'♪',guideOffice:'🗺️',musicHall:'♫',tradePost:'🛍️',
  theater:'🎭',restaurant:'🍚',bakery:'🛍️',treeGuesthouse:'🛏️',royalAudienceRoom:'👑',
  eggWatch:'🥚',nightHide:'🔭',teaRoom:'☕',pantryDiner:'🍚',backStage:'🎭',
  fishKeeper:'💧',traderTent:'🛍️',rugShop:'🛍️',workshop:'🔨',expeditionOffice:'🧭'
};
function roofRoomCue12652(actor,walk){
  if(!walk||!isRoofRoom12652(walk.site.type)||walk.swims)return '';
  const site=walk.site;
  if(walk.phase!=='use'){
    if(walk.phase!=='enter'&&walk.phase!=='exit')return '';
    const x=actor.x+.5-site.x,y=actor.y+.5-site.y,{w,h}=buildingOf(site);
    const inset=[h-y,x,y,w-x][walk.facing];
    if(x<0||y<0||x>=w||y>=h||inset+.000001<.17)return '';
  }
  if(actor.indoorRest)return 'Zz';
  if(actor.expeditionVisit)return '🧭';
  const icon=roofRoomIcons12652[site.type]||ACTIVITIES[site.type]?.[0];
  return townCueFaces[icon]?icon:'✦';
}
function addRoofRoomCue12652(rooms,site,cue){
  const old=rooms.get(site);
  if(!old||cue==='Zz'||(cue==='🧭'&&old!=='Zz'))rooms.set(site,cue);
}
