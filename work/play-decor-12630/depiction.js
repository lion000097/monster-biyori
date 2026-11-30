// Native-size sprites are projected in tile space, as are the feet of visitors.
const playPictures=__PROP_RECTS__;
const playSpriteCache=new Map();
const playPartsCache=new WeakMap();

function playSprite(key) {
  if(playSpriteCache.has(key))return playSpriteCache.get(key);
  const lit=key.startsWith('lit'),source=lit?'post'+key.slice(3):key;
  const [x,y,w,h]=playPictures[source];
  const art=pixelSprite(w,h,g=>{
    g.drawImage(playSheet,x,y,w,h,0,0,w,h);
    if(!lit)return;
    const pixels=g.getImageData(0,0,w,h),d=pixels.data;
    for(let i=0;i<d.length;i+=4){
      if(d[i+3]<64||d[i+2]<d[i]*1.10||d[i+2]<d[i+1]*1.15)continue;
      const light=(d[i]+d[i+1]+d[i+2])/765;
      d[i]=Math.min(255,236+light*42);d[i+1]=Math.min(249,166+light*110);d[i+2]=82+light*118;
    }
    g.putImageData(pixels,0,0);
  });
  playSpriteCache.set(key,art);return art;
}
function playWorld(point){return projectGround(point[0]+.5,point[1]+.5);}
const boatNormals=[[0,1],[-1,0],[0,-1],[1,0]];
function playParts(b){
  const f=validFacing(b.facing),old=playPartsCache.get(b);
  if(old&&old.x===b.x&&old.y===b.y&&old.face===f)return old.parts;
  const parts=[];
  function part(key,u,v,scale=1,lamp=-1){
    const point=townLocalPoint(b,u,v),art=playSprite(key);
    parts.push({key,point,w:Math.round(art.width*scale),h:Math.round(art.height*scale),lamp});
  }
  if(b.type==='acornMeadow'){
    part('log'+f,.24,.19);
    part('stone',.76,.18,1.0);
    part('stone',.84,.77,.61);
    part('nuts',.19,.78,.95);
    part('nuts',.48,.12,.64);
  }else if(b.type==='starWalk'){
    for(let i=0;i<3;i++)part('post'+f,.24,(i+.5)/3,1,i);
  }else if(b.type==='leafBoatBank'){
    part('stone',.20,.45,.62);
    part('bank'+f,.59,.78);
  }
  if(companionScenes[b.type]){
    const design=companionScenes[b.type];part(design.art+f,.50,design.centerV??.5);
    if(b.type==='shadowScreen')part('post'+f,.49,.86,.59,-2);
  }
  playPartsCache.set(b,{x:b.x,y:b.y,face:f,parts});return parts;
}
// Use the town's night compositing so a passing monster can occlude a lit pane.
function playLampFrame(key,intensity){
  const step=Math.round(clamp(intensity,0,1)*32),id=key+'/glass/'+step;
  if(playSpriteCache.has(id))return playSpriteCache.get(id);
  const day=playSprite(key),lit=playSprite('lit'+key.slice(4)),t=step/32,w=day.width,h=day.height;
  const art=pixelSprite(w,h,g=>{g.drawImage(day,0,0);g.globalAlpha=t;g.drawImage(lit,0,0);});
  const box={x:Math.floor(w*.20),y:Math.floor(h*.12),w:Math.ceil(w*.61),h:Math.ceil(h*.42)};
  const read=canvas=>canvas.getContext('2d').getImageData(box.x,box.y,box.w,box.h).data;
  const normal=read(day),colour=read(art),max=read(lit),target=new Uint8ClampedArray(colour.length);
  for(let i=0;i<colour.length;i+=4){
    if(normal[i+3]<245||max[i]-normal[i]<35)continue;
    for(let c=0;c<3;c++){
      const unlit=normal[i+c]*.61+[10,23,64][c]*.39;
      target[i+c]=unlit+(max[i+c]-unlit)*t;
    }
    target[i+3]=255;
  }
  const material={art,glow:{...box,day:colour,target}};playSpriteCache.set(id,material);return material;
}
function drawPlayPart(g,part,intensity=0){
  const p=playWorld(part.point),x=Math.round(p.x-part.w/2),y=Math.round(p.y-companionAnchor(part));
  const shadowW=part.key.startsWith('stage')||part.key.startsWith('screen')?0:part.w*.42;
  g.save();g.fillStyle='rgba(48,62,38,.18)';g.beginPath();g.ellipse(p.x+1,p.y+1,shadowW,Math.max(2,shadowW*.30),0,0,Math.PI*2);g.fill();
  if(intensity>0&&part.key.startsWith('post')){
    const lx=x+part.w*.5,ly=y+part.h*.33;
    g.save();g.globalAlpha*=intensity;
    const halo=g.createRadialGradient(lx,ly,2,lx,ly,19);
    halo.addColorStop(0,'rgba(255,228,153,.68)');halo.addColorStop(.48,'rgba(255,213,120,.29)');halo.addColorStop(1,'rgba(255,200,116,0)');
    g.fillStyle=halo;g.fillRect(lx-19,ly-19,38,38);g.restore();
    const mat=playLampFrame(part.key,intensity);g.drawImage(mat.art,x,y,part.w,part.h);
    if(g===ctx)townFacilities1263.place(g,mat,{x,y,w:part.w,h:part.h});
  }else g.drawImage(playSprite(part.key),x,y,part.w,part.h);
  g.restore();
}
function drawPlayNut(g,point,angle=0){
  const p=playWorld(point),art=playSprite('nut'),cx=Math.round(p.x),cy=Math.round(p.y-art.height*.44);
  g.save();g.fillStyle='rgba(53,63,35,.28)';g.beginPath();g.ellipse(cx,p.y+1,10,3,0,0,Math.PI*2);g.fill();
  g.translate(cx,cy);g.rotate(angle);g.drawImage(art,-Math.round(art.width/2),-Math.round(art.height/2));g.restore();
}
function playFrame(type,face,lit=false){
  const f=validFacing(face),id=type+':'+f+(lit?':lit':'');
  if(playSpriteCache.has(id))return playSpriteCache.get(id);
  const b={type,facing:f,x:0,y:0},r=plotImageRect(b),items=playParts(b).map(part=>({p:part.point,draw:g=>drawPlayPart(g,part,lit&&part.lamp>=0?1:0)}));
  if(type==='acornMeadow'){
    const p=townLocalPoint(b,.28,.55);items.push({p,draw:g=>drawPlayNut(g,p)});
  }
  const art=pixelSprite(r.w,r.h,g=>{
    g.translate(-r.x,-r.y);
    items.sort((a,b)=>a.p[0]+a.p[1]-b.p[0]-b.p[1]);
    for(const item of items)item.draw(g);
  });
  playSpriteCache.set(id,art);return art;
}
const beforePlayPortrait=spriteBuildingV161;
spriteBuildingV161=function(type,level=1,face=0){return playDecor[type]?playFrame(type,face):beforePlayPortrait(type,level,face);};
spriteBuilding=spriteBuildingV161;

function drawFloatingLeaf(boat){
  const p=playWorld(boat.point),art=playSprite('leaf');
  ctx.save();
  if(boat.ripple<1){
    const launch=playWorld(boat.launch);
    ctx.save();ctx.globalAlpha*=(1-boat.ripple)*.85;
    for(const size of [3+boat.ripple*12,1+boat.ripple*7]){
      ctx.beginPath();ctx.strokeStyle='#e0f3dc';ctx.lineWidth=1.2;
      ctx.ellipse(launch.x,launch.y,size,size*.45,0,0,Math.PI*2);ctx.stroke();
    }
    ctx.restore();
  }
  ctx.globalAlpha*=boat.alpha;
  ctx.translate(Math.round(p.x),Math.round(p.y));ctx.scale(boat.right?1:-1,1);
  ctx.fillStyle='rgba(24,72,74,.35)';ctx.beginPath();ctx.ellipse(0,1,9,2,0,0,2*Math.PI);ctx.fill();
  ctx.rotate(boat.rock);
  ctx.drawImage(art,-Math.round(art.width/2),-Math.round(art.height*.72));ctx.restore();
}
function playQueue(b,objects){
  function queue(point,draw){objects.push({depth:point[0]+point[1]+1.013,draw});}
  const r=plotImageRect(b),v=townSceneState(b);
  objects.push({depth:b.x+b.y+.005,draw:()=>mapPickItems.push({building:b,art:playFrame(b.type,b.facing),rect:r})});
  for(const part of playParts(b)){
    if(companionScenes[b.type]){queueCompanionPart(b,part,objects);continue;}
    queue(part.point,()=>drawPlayPart(ctx,part,part.lamp>=0?playLampStrength(b,part.lamp):0));
  }
  if(companionScenes[b.type])queueCompanionEffects(b,v,objects);
  if(b.type==='acornMeadow'){
    const point=townLocalPoint(b,v?.nutU??.28,.55);
    queue(point,()=>drawPlayNut(ctx,point,v?.nutAngle??0));
  }
  if(v?.boat&&v.boat.alpha>0)queue(v.boat.point,()=>drawFloatingLeaf(v.boat));
}
function bankEdge(b,face=b.facing){
  const f=validFacing(face),d=boatNormals[f];
  const m=buildingMeta(b.type,f),count=f%2?m.h:m.w;
  return Array.from({length:count},(_,i)=>({d,w:f%2?[f===1?b.x-1:b.x+m.w,b.y+i]:[b.x+i,f===2?b.y-1:b.y+m.h]}));
}
function isBoatWater(x,y){return x>=MIN_X&&y>=MIN_Y&&x<W&&y<H&&unlocked(x,y)&&isPond(x,y)&&!getBuildingAt(x,y)&&!isPath(x,y);}
function bankFacesWater(b,face=b.facing){return bankEdge(b,face).some(({w})=>isBoatWater(...w));}
function drawBankGuide(b,face){
  const edges=bankEdge(b,face),ok=edges.some(({w})=>isBoatWater(...w));
  ctx.save();ctx.lineWidth=2;
  for(const {w,d} of edges){
    const usable=isBoatWater(...w),color=usable?'#adfff0':ok?'#85b8ba':'#ffb3a0';
    const p=playWorld([w[0]-d[0]*.7,w[1]-d[1]*.7]),q=playWorld([w[0]-d[0]*.12,w[1]-d[1]*.12]);
    const a=Math.atan2(q.y-p.y,q.x-p.x);
    ctx.strokeStyle=color;ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();
    ctx.beginPath();ctx.moveTo(q.x,q.y);
    for(const sign of [-1,1])ctx.lineTo(q.x-8*Math.cos(a+sign*.55),q.y-8*Math.sin(a+sign*.55));
    ctx.closePath();ctx.fill();
  }
  const at=playWorld(edges[0].w);ctx.font='bold 10px sans-serif';ctx.textAlign='center';
  const line=ok?'池側':'池が必要';
  const w=ctx.measureText(line).width+10;ctx.fillStyle='#263f48';ctx.fillRect(at.x-w/2,at.y+8,w,15);ctx.fillStyle=ok?'#befaeb':'#ffd2c4';ctx.fillText(line,at.x,at.y+19);ctx.restore();
}
