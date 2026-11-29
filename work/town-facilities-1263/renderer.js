// Placed art for the ten approved lots. Only the drawing reads the ranch clock.
const townFacilities1263 = (() => {
  const layout = __TOWN_LAYOUT__;
  let atlas = null;
  let quality = 0;
  const frames = new Map();
  const queued = [];
  const buffers = [];

  function install(src, priority) {
    const image = new Image();
    image.src = src;
    return image.decode().then(() => {
      if (priority <= quality) return;
      atlas = image;
      quality = priority;
      frames.clear();
      if (state) {
        cachedOverview = null;
        paintVillageCanvases();
        renderFacingPicker();
      }
    });
  }

  function paste(ctx, index) {
    if (index < 0) return;
    const [x,y,w,h,dx,dy] = layout.tiles[index];
    ctx.drawImage(atlas,x,y,w,h,dx,dy,w,h);
  }

  function cropPhase(progress) {
    if (progress < 1/3) return 'sprout';
    if (progress < 2/3) return 'leaves';
    return 'ripe';
  }

  function frame(type, level, facing, phase='ripe') {
    const entry = type === 'farm' ? 'farm-'+phase : type;
    if (!atlas || !Object.hasOwn(layout.frames,entry)) return null;
    const face = validFacing(facing);
    const tier = level >= 4 ? 4 : level >= 2 ? 2 : 1;
    const key = entry+'/'+face+'/'+tier;
    if (frames.has(key)) return frames.get(key);
    const [size,base,night,second,fourth] = layout.frames[entry][face];
    const art = pixelSprite(size,size,g => {
      paste(g,base);
      if (tier >= 2) paste(g,second);
      if (tier >= 4) paste(g,fourth);
    });
    let glow = null;
    if (night >= 0) {
      const [x,y,w,h,dx,dy] = layout.tiles[night];
      const target = pixelSprite(w,h,g => g.drawImage(atlas,x,y,w,h,0,0,w,h));
      const clearMark = (g,idx) => {
        const [sx,sy,sw,sh,ax,ay] = layout.tiles[idx];
        g.drawImage(atlas,sx,sy,sw,sh,ax-dx,ay-dy,sw,sh);
      };
      const g = target.getContext('2d');
      g.globalCompositeOperation = 'destination-out';
      if (tier >= 2) clearMark(g,second);
      if (tier >= 4) clearMark(g,fourth);
      glow = {x:dx,y:dy,w,h, target:g.getImageData(0,0,w,h).data,
        day:art.getContext('2d').getImageData(dx,dy,w,h).data};
    }
    const result = {art,glow};
    frames.set(key,result);
    return result;
  }

  function place(g,material,rect) {
    if (!material.glow || !nightOpacity125()) return;
    const glow = material.glow, m = g.getTransform();
    const scaleX = m.a*rect.w/material.art.width, scaleY = m.d*rect.h/material.art.height;
    const x = m.e+m.a*rect.x+glow.x*scaleX, y = m.f+m.d*rect.y+glow.y*scaleY;
    const left = Math.max(0,Math.floor(x)), top = Math.max(0,Math.floor(y));
    const right = Math.min(g.canvas.width,Math.ceil(x+glow.w*scaleX));
    const bottom = Math.min(g.canvas.height,Math.ceil(y+glow.h*scaleY));
    if (left < right && top < bottom) queued.push({glow,x,y,left,top,right,bottom,scaleX,scaleY});
  }

  // Read the still-visible day colours before the normal night wash. Only the
  // authorised light pixels that survived actors, fences and roofs are restored.
  function capture(g) {
    if (!queued.length) return 0;
    const items = queued.splice(0,queued.length);
    for (let i=0;i<items.length;i++) {
      const {glow,x,y,left,top,right,bottom,scaleX,scaleY} = items[i];
      const w=right-left, h=bottom-top;
      let buffer=buffers[i];
      if (!buffer || buffer.w!==w || buffer.h!==h) {
        const layer=pixelSprite(w,h,()=>{}), brush=layer.getContext('2d');
        buffer=buffers[i]={w,h,layer,brush,pixels:brush.createImageData(w,h)};
      }
      buffer.x=left;buffer.y=top;
      const scene=g.getImageData(left,top,w,h).data, rgba=buffer.pixels.data;
      const day=glow.day, target=glow.target;
      for (let row=0;row<h;row++) {
        const sy=Math.floor((top+row+.5-y)/scaleY);
        for (let col=0;col<w;col++) {
          const sx=Math.floor((left+col+.5-x)/scaleX);
          const j=4*(row*w+col), k=4*(sy*glow.w+sx);
          if (sx<0 || sx>=glow.w || sy<0 || sy>=glow.h || !target[k+3] ||
              scene[j]!==day[k] || scene[j+1]!==day[k+1] || scene[j+2]!==day[k+2]) {
            rgba[j+3]=0;
            continue;
          }
          rgba[j]=target[k];rgba[j+1]=target[k+1];rgba[j+2]=target[k+2];rgba[j+3]=255;
        }
      }
      buffer.brush.putImageData(buffer.pixels,0,0);
    }
    return items.length;
  }

  function illuminate(g,count,dark) {
    if (!count) return;
    g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=Math.min(1,dark/.39);
    for (let i=0;i<count;i++) g.drawImage(buffers[i].layer,buffers[i].x,buffers[i].y);
    g.restore();
  }

  return {frame,place,capture,illuminate,cropPhase,install,quality:()=>quality};
})();
// Thumbnail canvases and the facing selector use the same native silhouette.
const previousFacility1263 = spriteBuildingV161;
spriteBuildingV161 = function(type,level=1,facing=0) {
  return townFacilities1263.frame(type,level,facing)?.art || previousFacility1263(type,level,facing);
};
spriteBuilding = spriteBuildingV161;
__TOWN_INSTALL__
