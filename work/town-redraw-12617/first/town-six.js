// Six existing town drawings. Placement, navigation, venue selection and saving use their original code.
const courtyardArt = (() => {
  const layout = __LAYOUT__;
  const planes = new Map();
  const frames = new Map(), bills = new Map();
  const curtainClips = new Map();
  const has = type => Object.hasOwn(layout,type);
  const hasApron = type => type==='rainPavilion'||type==='herbPlot'||type==='musicHall'||type==='relicPolisher';
  async function load() {
    await Promise.all(Object.entries(layout).map(async ([type,entry])=>{
      const plane=new Image();
      plane.src='data:image/webp;base64,'+entry.pixels;
      await plane.decode();
      const c=document.createElement('canvas');c.width=plane.width;c.height=plane.height;
      const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(plane,0,0);
      const rgba=g.getImageData(0,0,c.width,c.height).data;
      const bytes=new Uint8Array(c.width*c.height);
      for(let i=0;i<bytes.length;i++)bytes[i]=rgba[i*4];
      const palette=Uint8Array.from(entry.palette.match(/../g),v=>parseInt(v,16));
      planes.set(type,{bytes,palette});
    }));
  }
  function curtainClip(face) {
    if(curtainClips.has(face))return curtainClips.get(face);
    const {size,foregroundRuns}=layout.musicHall;
    const runs=atob(foregroundRuns[face]),visible=new Path2D();
    // Only a visitor in this footprint is clipped. Leave the surrounding area clear for tails and bubbles.
    visible.rect(-size,-size,3*size,3*size);
    for(let i=0;i<runs.length;i+=3){
      visible.rect(runs.charCodeAt(i+1),runs.charCodeAt(i),runs.charCodeAt(i+2),1);
    }
    curtainClips.set(face,visible);
    return visible;
  }
  function drawStageVisitor(g,site,actor,monster,now,star,origin) {
    const face=validFacing(site.facing),x=actor.x+.5,y=actor.y+.5;
    const {w,h}=buildingOf(site);
    // The curtain stands 0.29 tiles from the back edge. People on its camera side remain in front.
    const behind=face===1?x<site.x+w-.29:face===2&&y<site.y+h-.29;
    if(!behind||!areaContains(site,x,y)){
      drawMapActor(actor,monster,now,star,origin);
      return;
    }
    const rect=plotImageRect(site),size=layout.musicHall.size;
    const transform=g.getTransform();
    g.save();
    try{
      g.translate(rect.x,rect.y);g.scale(rect.w/size,rect.h/size);
      g.clip(curtainClip(face),'evenodd');
      g.setTransform(transform);
      drawMapActor(actor,monster,now,star,origin);
    }finally{g.restore();}
  }
  function image(type, direction, layer='day', openEaves=false) {
    const face=validFacing(direction),key=type+'/'+face+'/'+layer+'/'+Number(openEaves);
    if(frames.has(key))return frames.get(key);
    const {size,keys}=layout[type],row=keys.indexOf(layer),canopyRow=openEaves?keys.indexOf('canopy'):-1;
    const {bytes,palette}=planes.get(type),canvas=document.createElement('canvas');
    canvas.width=canvas.height=size;
    const g=canvas.getContext('2d'),data=g.createImageData(size,size);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const p=y*size*4+face*size+x,u=row*4*size*size+p;
      let index=bytes[p],alpha=255;
      if(layer==='canopy'){
        if(!bytes[u])continue;
        // Foreground eaves are composited only in the occupied visitors' silhouettes.
        alpha=face===1||face===2?40:85;
      }else {
        if(row>0)index^=bytes[u];
        if(canopyRow>=0){
          const m=canopyRow*4*size*size+p;
          if(bytes[m]){
            const edge=y<2||!bytes[m-8*size]||x<1||!bytes[m-1];
            alpha=edge?150:76;
          }
        }
      }
      if(!index)continue;
      const dst=(y*size+x)*4,src=index*3;
      data.data[dst]=palette[src];data.data[dst+1]=palette[src+1];data.data[dst+2]=palette[src+2];data.data[dst+3]=alpha;
    }
    g.putImageData(data,0,0);frames.set(key,canvas);return canvas;
  }
  function drawing(type, face, visual) {
    const site=visual.site75;
    const wet=site&&((type==='leafGutter'&&visual.phase75)||(type==='rainPavilion'&&weatherInfo().name==='雨'));
    // In these two rear views the nearer roof plane crosses the entrance and all three resting places.
    const openEaves=Boolean(type==='rainPavilion'&&site&&(face===1||face===2)&&
      townSceneState(site)?.members.some(m=>areaContains(site,m.actor.x+.5,m.actor.y+.5)));
    const base=image(type,face,wet?'rain'+(Math.floor(worldAnimationMs/340)%3):'day',openEaves);
    if (type!=='playBill'||!site) return base;
    const friends=state.catalog.friends;
    const cast=state.buildings.find(b=>b.type==='backStage')?.cast75??friends[state.day%friends.length];
    if (!SPECIES[cast]) return base;
    const old=bills.get(face);
    if(old&&old.cast===cast) return old.canvas;
    const canvas=document.createElement('canvas');
    canvas.width=canvas.height=base.width;
    const g=canvas.getContext('2d'),[x,y]=layout.playBill.portraits[face];
    g.imageSmoothingEnabled=false;g.drawImage(base,0,0);
    // The reverse carries the same little printed cast slip.
    if(face===1||face===2){g.fillStyle='#584431';g.fillRect(x-4,y-3,9,7);g.fillStyle='#e4d0a4';g.fillRect(x-3,y-3,7,6);}
    g.drawImage(spriteMonsterHD(cast,false),x-3,y-4,7,7);
    bills.set(face,{cast,canvas});
    return canvas;
  }
  function outsideFor(b,x,y) {
    const {w,h}=buildingOf(b);
    if(x<b.x||x>=b.x+w||y<b.y||y>=b.y+h) return null;
    switch(validFacing(b.facing)){
      case 1: return x===b.x ? [x-1,y] : null;
      case 2: return y===b.y ? [x,y-1] : null;
      case 3: return x===b.x+w-1 ? [x+1,y] : null;
      default: return y===b.y+h-1 ? [x,y+1] : null;
    }
  }
  function surface(b,x,y) {
    const cell=outsideFor(b,x,y);
    if(!cell)return null;
    if(isPath(...cell))return roadSurface(...cell);
    // Keep the entire two- or three-tile apron aligned even in an older street with one connecting tile.
    const face=validFacing(b.facing),alongX=face%2===0,{w,h}=buildingOf(b);
    const width=alongX?w:h,at=alongX?x-b.x:y-b.y;
    let distance=width,nearest=null;
    for(let i=0;i<width;i++){
      const gap=Math.abs(i-at);
      if(gap>=distance)continue;
      const tx=alongX?b.x+i:cell[0],ty=alongX?cell[1]:b.y+i;
      if(isPath(tx,ty)){distance=gap;nearest=roadSurface(tx,ty);}
    }
    return nearest;
  }
  function forFront(b,visit) {
    const {w,h}=buildingOf(b), face=validFacing(b.facing);
    const count=face%2?h:w;
    for(let i=0;i<count;i++){
      const [x,y]=frontPoint(b.type,b.x,b.y,face,(i+.5)/count,-.5,{w,h}).map(Math.floor);
      const kind=surface(b,x,y);
      if(kind)visit(x,y,kind);
    }
  }
  function appendSurfaces(lots,surfaces) {
    for(const b of lots) if(hasApron(b.type)) forFront(b,(x,y,kind)=>surfaces.set(keyXY(x,y),kind));
  }
  let previewLot=null;
  function isPreviewRoad(x,y) {return previewLot&&surface(previewLot,x,y);}
  function preview(g,b) {
    const season=seasonInfo().name, palaces=state.buildings.filter(lot=>lot.type==='palace');
    previewLot=b;
    try {
      forFront(b,(x,y,kind)=>{
        const p=projectGround(x,y);
        const tile=meadowTerrain?meadowTerrain.tile(x,y,season,kind,palaces):
          kind==='white'?palaceRoadTile(x,y,palaces).canvas:groundArt(x,y,season,kind==='brick'?'road':kind);
        g.drawImage(tile,p.x-T,p.y);
      });
    } finally {previewLot=null;}
  }
  return {load,has,hasApron,image,drawing,surface,appendSurfaces,preview,isPreviewRoad,drawStageVisitor};
})();
await courtyardArt.load();
