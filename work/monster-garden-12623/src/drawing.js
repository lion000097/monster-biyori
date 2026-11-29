const gardenAtlasInfo=__ART_JSON__;
const gardenSheet=new Image();
const gardenFrames=new Map(),gardenTileFaces=new WeakMap(),gardenNutCups=new WeakSet();
const gardenReady=gardenSheet.decode?loadGardenSheet():Promise.resolve();
function loadGardenSheet(){
  gardenSheet.src='__ART_URI__';
  return gardenSheet.decode().then(()=>{if(state){paintVillageCanvases();renderFacingPicker();}});
}
function gardenFrame(type,face,layer='base'){
  const id=type+'/'+validFacing(face)+'/'+layer;
  if(gardenFrames.has(id))return gardenFrames.get(id);
  if(!gardenSheet.complete||!gardenSheet.naturalWidth)return null;
  const info=gardenAtlasInfo.frames[id];if(!info)return null;
  const [x,y,w,h,dx,dy,n]=info;
  const art=pixelSprite(n,n,g=>g.drawImage(gardenSheet,x,y,w,h,dx,dy,w,h));gardenFrames.set(id,art);return art;
}
function gardenCards(site){
  let cards=gardenTileFaces.get(site);
  if(!cards){cards=[0,1,2];gardenTileFaces.set(site,cards);}return cards;
}
function gardenNight(){return state.hour>=18||state.hour<6;}
const gardenAmbientCache=new Map();
function gardenAmbient(site,ms,period){
  const slot=Math.floor(ms/period),list=state.buildings;
  let v=gardenAmbientCache.get(site.type);
  if(!v||v.ranch!==state||v.list!==list||v.size!==list.length||v.slot!==slot){
    const sites=list.filter(b=>b.type===site.type);
    v={ranch:state,list,size:list.length,slot,selected:sites[(slot+state.day)%Math.max(1,sites.length)]};gardenAmbientCache.set(site.type,v);
  }
  return site===v.selected?(ms%period)/period:-1;
}
function gardenMapFrame(b,f,preview,menu=false){
  if(!gardenCatalog[b.type])return null;
  const night=!preview&&gardenNight();let layer='base';
  if(b.type==='monsterGarden'){
    layer=gardenOwned()&1?'flowers':'base';if(night&&(gardenOwned()&2))layer+='-lit';
  }else if(b.type==='palaceFootlight'&&night)layer='lit';
  else if(b.type==='silhouetteBox'&&night){
    const t=gardenAmbient(b,worldAnimationMs,8500);layer='show-'+(t<0?0:Math.min(16,Math.floor(t*17)));
  }else if(b.type==='sunTiles'&&!menu)layer='board';
  return gardenFrame(b.type,f,layer)||pixelSprite(B[b.type].pixel,B[b.type].pixel,()=>{});
}
function gardenNutPosition(b,t){
  const [a,c]=gardenAtlasInfo.nut[validFacing(b.facing)];const k=t===null?Number(gardenNutCups.has(b)):clamp((t-.76)/1.65,0,1);
  const u=k*k*(3-2*k);return [a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u];
}
function gardenHalo(g,x,y,scale=1){
  g.save();g.translate(Math.round(x),Math.round(y));g.scale(scale,scale);
  for(const [w,h,c] of [[41,19,'#ffc65a21'],[35,16,'#ffbd4f38'],[29,13,'#ffc25b58'],[23,10,'#ffcc7370'],[16,7,'#ffe2a289']]){
    g.beginPath();g.ellipse(0,0,w,h,0,0,Math.PI*2);g.fillStyle=c;g.fill();
  }g.restore();
}
function gardenExtras(b,r,f,preview){
  if(!gardenCatalog[b.type])return;
  f=validFacing(f);const night=!preview&&gardenNight();
  const m=!preview&&townSceneState(b)?.members.find(m=>m.phase==='use');
  ctx.save();ctx.translate(r.x,r.y);
  if(b.type==='sunTiles'){
    const cards=preview?[0,1,2]:gardenCards(b);
    cards.forEach((symbol,slot)=>{
      let lift=0;if(m&&m.card===slot){const p=clamp((m.stay-.72)/1.04,0,1);lift=Math.round(2*Math.sin(p*Math.PI));}
      const a=gardenFrame(b.type,f,'card-'+slot+'-'+symbol+'-'+lift);if(a)ctx.drawImage(a,0,0);
    });
  }else if(b.type==='nutRun'){
    if(m&&m.stay>=2.41)gardenNutCups.add(b);
    const [x,y]=gardenNutPosition(b,m?m.stay:null).map(Math.round);ctx.fillStyle='#5e3921';ctx.fillRect(x-3,y-4,6,5);ctx.fillRect(x-2,y-5,4,7);
    ctx.fillStyle='#ca893b';ctx.fillRect(x-2,y-3,4,4);ctx.fillStyle='#96652f';ctx.fillRect(x-3,y-4,6,2);ctx.fillStyle='#ffe0a2';ctx.fillRect(x-1,y-3,2,1);
  }else if(b.type==='dewLeaf'&&!preview&&state.hour>=6&&state.hour<10){
    const t=gardenAmbient(b,worldAnimationMs,5200);const [x,y]=gardenAtlasInfo.dew[f];
    if(t>.16&&t<.36){const q=(t-.16)/.20;ctx.fillStyle='#4f9faa';ctx.fillRect(x-1,y+Math.round(9*q*q),3,3);ctx.fillStyle='#e6ffff';ctx.fillRect(x,y+Math.round(9*q*q),1,2);}
    if(t>=.36&&t<.47){const k=Math.sin(Math.PI*(t-.36)/.11);ctx.fillStyle='#fcffe0';ctx.globalAlpha*=k;ctx.fillRect(x-2,y+10,5,1);ctx.fillRect(x,y+8,1,5);}
  }else if(b.type==='monsterGarden'&&night&&(gardenOwned()&2)){
    const halo=gardenBedHalo(b,f);if(halo)ctx.drawImage(halo,0,0);
  }
  ctx.restore();
}
const gardenHalos=new Map(),gardenEmissions=new Map();
function gardenBedHalo(b,f){
  const key=f+'/'+(gardenOwned()&1);if(gardenHalos.has(key))return gardenHalos.get(key);
  const base=gardenFrame(b.type,f,(gardenOwned()&1)?'flowers':'base'),lit=gardenFrame(b.type,f,(gardenOwned()&1)?'flowers-lit':'base-lit');if(!base||!lit)return null;
  const n=base.width,day=base.getContext('2d').getImageData(0,0,n,n).data,lamps=lit.getContext('2d').getImageData(0,0,n,n).data;
  const result=pixelSprite(n,n,g=>{for(const [x,y] of gardenAtlasInfo.lamps[f])gardenHalo(g,x,y+2,.75);
    const part=g.getImageData(0,0,n,n),d=part.data;
    for(let i=0;i<d.length;i+=4)if(day[i]!==lamps[i]||day[i+1]!==lamps[i+1]||day[i+2]!==lamps[i+2]||day[i+3]!==lamps[i+3])d[i+3]=0;
    g.putImageData(part,0,0);
  });gardenHalos.set(key,result);return result;
}
function gardenEmission(b,art,r){
  if(!gardenNight()||!nightOpacity125()||!['palaceFootlight','silhouetteBox','monsterGarden'].includes(b.type)||(b.type==='monsterGarden'&&!(gardenOwned()&2)))return;
  if(!gardenEmissions.has(art)){
    const f=validFacing(b.facing),base=gardenFrame(b.type,f,b.type==='monsterGarden'&&(gardenOwned()&1)?'flowers':'base');if(!base)return;
    const n=art.width,day=art.getContext('2d').getImageData(0,0,n,n).data,old=base.getContext('2d').getImageData(0,0,n,n).data;
    const target=new Uint8ClampedArray(day.length);let l=n,h=n,r=-1,bottom=-1;
    for(let i=0;i<day.length;i+=4){
      if(day[i+3]<240||!([0,1,2].some(k=>Math.abs(day[i+k]-old[i+k])>2)))continue;
      if(b.type!=='silhouetteBox'&&(day[i]<171||day[i+1]<119||day[i+2]>day[i+1]*.90))continue;
      const x=(i/4)%n,y=Math.floor(i/(4*n));l=Math.min(l,x);h=Math.min(h,y);r=Math.max(r,x);bottom=Math.max(bottom,y);
      if(b.type==='silhouetteBox'&&day[i]<126){target.set([day[i]*.78,day[i+1]*.72,day[i+2]*.83,255],i);}
      else target.set([Math.min(255,day[i]*.48+151),Math.min(241,day[i+1]*.6+88),Math.min(183,day[i+2]*.65+40),255],i);
    }
    let glow=null;
    if(r>=l){const w=r-l+1,height=bottom-h+1,basePixels=new Uint8ClampedArray(w*height*4),litPixels=new Uint8ClampedArray(w*height*4);
      for(let y=0;y<height;y++){const a=((h+y)*n+l)*4,k=y*w*4;basePixels.set(day.subarray(a,a+w*4),k);litPixels.set(target.subarray(a,a+w*4),k);}
      glow={x:l,y:h,w,h:height,day:basePixels,target:litPixels};}
    gardenEmissions.set(art,{art,glow});
  }
  townFacilities1263.place(ctx,gardenEmissions.get(art),r);
}
function gardenGhostRoad(b){
  const kind=gardenRoadKind(b),season=seasonInfo().name,palaces=state.buildings.filter(s=>s.type==='palace');
  const prior=gardenRoadGhost;gardenRoadGhost=b;
  try{for(let d=0;d<2;d++){const [x,y]=gardenCell(b,d),p=projectGround(x,y);
    const tile=meadowTerrain?meadowTerrain.tile(x,y,season,kind,palaces):kind==='white'?palaceRoadTile(x,y,palaces).canvas:groundArt(x,y,season,kind);
    ctx.drawImage(tile,p.x-T,p.y);
  }}finally{gardenRoadGhost=prior;}
}
let gardenRoadGhost=null;
const gardenPriorSprite=spriteBuildingV161;
spriteBuildingV161=function(type,level=1,facing=0){
  if(gardenCatalog[type])return gardenMapFrame({type,facing},facing,true,true);
  return gardenPriorSprite(type,level,facing);
};
spriteBuilding=spriteBuildingV161;
