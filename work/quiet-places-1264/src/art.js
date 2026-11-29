const quietArtData=__QUIET_LAYOUT__;
const quietArt=(()=>{
  const frames = new Map();
  let image = null, quality = 0;
  async function install(uri, rank) {
    const next = new Image();
    next.src = uri;
    await next.decode();
    if (rank <= quality) return;
    // Both atlases share native coordinates. The updater can draw the embedded
    // miniature immediately, including during its first offline start.
    image = next.width === quietArtData.width ? next :
      pixelSprite(quietArtData.width, quietArtData.height, g => {
        g.imageSmoothingEnabled = false;
        g.drawImage(next, 0, 0, quietArtData.width, quietArtData.height);
      });
    quality = rank;
    frames.clear();
    if (state) {
      cachedOverview = null;
      paintVillageCanvases();
      renderFacingPicker();
    }
  }
  function get(type,face,layer='day'){
    const id=type+'/'+validFacing(face)+'/'+layer,rect=quietArtData.frames[id];
    if(!image||!rect)return null;
    if(!frames.has(id)){
      const [x,y,w,h,left,top,n]=rect;
      frames.set(id,pixelSprite(n,n,g=>g.drawImage(image,x,y,w,h,left,top,w,h)));
    }
    return frames.get(id);
  }
  function bellMoment(b){
    const m=townSceneState(b)?.members.find(a=>a.phase==='use');
    const t=(m?.stay??0)-1.20;
    return m&&t>=0&&t<1.35?{index:m.bellIndex,t,member:m}:null;
  }
  function map(b,face,preview){
    const base=get(b.type,face);if(!base||preview)return base;
    if(b.type==='hangingNutLight'&&nightOpacity125()>0)return get(b.type,face,'lit');
    if(b.type!=='monsterBellStand')return base;
    const hit=bellMoment(b);if(!hit)return base;
    const frame=Math.round(Math.sin(hit.t*16)*Math.exp(-hit.t*2.6)*3);
    if(!frame)return base;
    const key='swing/'+face+'/'+hit.index+'/'+frame;
    if(!frames.has(key)){
      const n=base.width;
      frames.set(key,pixelSprite(n,n,g=>{
        g.drawImage(get(b.type,face,'frame'),0,0);
        for(let i=0;i<3;i++){
          const bell=get(b.type,face,'bell-'+i);
          if(i!==hit.index){g.drawImage(bell,0,0);continue;}
          const [x,y]=quietArtData.bells[validFacing(face)][i];
          g.save();g.translate(x,y);g.rotate(frame*.075);g.drawImage(bell,-x,-y);g.restore();
        }
      }));
    }
    return frames.get(key);
  }
  function effects(b,rect){
    if(b.type!=='monsterBellStand')return;
    const hit=bellMoment(b);if(!hit)return;
    const [px,py]=quietArtData.bells[validFacing(b.facing)][hit.index];
    const x=Math.round(rect.x+px-(hit.member.bellSide||1)*(7+hit.t*2)),y=Math.round(rect.y+py-12-13*hit.t);
    const dots=['  ###','  # #','  #  ','  #  ','###  ','##   '];
    ctx.save();ctx.globalAlpha*=Math.min(1,(1.35-hit.t)*3);
    for(const [dx,dy,color] of [[-1,0,'#fff0bd'],[0,1,'#fff0bd'],[0,0,'#263c66']]){
      ctx.fillStyle=color;
      dots.forEach((row,j)=>{for(let i=0;i<row.length;i++)if(row[i]==='#')ctx.fillRect(x+i+dx,y+j+dy,1,1);});
    }
    ctx.restore();
  }
  return {get,map,effects,install,quality:()=>quality,bellMoment};
})();
const quietPreviousSprite=spriteBuildingV161;
spriteBuildingV161=function(type,level=1,facing=0){return quietArt.get(type,facing)||quietPreviousSprite(type,level,facing);};
spriteBuilding=spriteBuildingV161;
