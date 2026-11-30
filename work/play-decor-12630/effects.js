function companionAnchor(p){
  return p.key.startsWith('stage')?48:p.key.startsWith('screen')?59:p.h*.86;
}
function queueCompanionPart(b,part,objects){
  let depth=part.point[0]+part.point[1]+1.013;
  if(b.type==='echoStage')depth=b.x+b.y+.04;
  objects.push({depth,draw(){
    drawPlayPart(ctx,part,part.lamp===-2&&gardenNight()?.86:0);
    if(part.key.startsWith('screen')&&gardenNight())drawShadowCloth(b,part);
  }});
}
const silhouetteTextures=new WeakMap();
function castSilhouette(m){
  const actor=m.actor,asset=townMotionAsset(actor),pose=companionPose(m);
  const art=asset?townMotionArt(actor,asset,pose):spriteMonsterHD(actor.kind,!!actor.shiny);
  if(!silhouetteTextures.has(art)){
    const ink=pixelSprite(art.width,art.height,g=>{
      g.drawImage(art,0,0);g.globalCompositeOperation='source-in';g.fillStyle='#473341';g.fillRect(0,0,art.width,art.height);
    });
    silhouetteTextures.set(art,ink);
  }
  return silhouetteTextures.get(art);
}
const litCloths=new Map();
function warmCloth(part,face){
  if(litCloths.has(part.key))return litCloths.get(part.key);
  const base=playSprite(part.key),w=base.width,h=base.height,slope=face%2?-.5:.5;
  const art=pixelSprite(w,h,g=>g.drawImage(base,0,0)),brush=art.getContext('2d'),im=brush.getImageData(0,0,w,h),rgb=im.data;
  const target=new Uint8ClampedArray(rgb.length);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=4*(y*w+x),u=x-41,v=y-52-u*slope;
    if(Math.abs(u)>25||v<-22||v>0||rgb[i+3]<236||rgb[i]<155||rgb[i+1]<127||rgb[i]-rgb[i+2]<19)continue;
    const warmth=Math.max(0,1-Math.hypot(u/34,(v+9)/24));
    for(let k=0;k<3;k++){
      rgb[i+k]=Math.round(rgb[i+k]*(1-.36*warmth)+[255,214,133][k]*.36*warmth);
      target[i+k]=Math.round(rgb[i+k]*(.68+.28*warmth)+[11,7,2][k]);
    }
    target[i+3]=255;
  }
  brush.putImageData(im,0,0);
  const mat={art,glow:{x:0,y:0,w,h,day:rgb,target}};litCloths.set(part.key,mat);return mat;
}
function drawShadowCloth(b,part){
  const p=playWorld(part.point),f=validFacing(b.facing),slope=f%2?-.5:.5;
  const left=Math.round(p.x-part.w/2),top=Math.round(p.y-companionAnchor(part)),v=townSceneState(b);
  const material=warmCloth(part,f);ctx.drawImage(material.art,left,top);
  townFacilities1263.place(ctx,material,{x:left,y:top,w:part.w,h:part.h});
  ctx.save();ctx.translate(left+41,top+52);ctx.transform(1,slope,0,1,0,0);
  ctx.beginPath();ctx.rect(-24,-22.3,48,22);ctx.clip();
  const shadows=v?.members.filter(m=>m.phase==='ready'&&(m.role==='shadow'||m.role==='shadowMate'))||[];
  for(const m of shadows){
    const actor=m.actor,offset=(playWorld(pointOf(actor)).x-p.x)-(playWorld(v.scene?.layout.lamp||part.point).x-p.x)*.50;
    const center=clamp(offset,-12,12),art=castSilhouette(m),height=SPECIES[actor.kind]?.large?24:21;
    ctx.globalAlpha=.86;
    const pose=companionPose(m);
    ctx.drawImage(art,Math.round(center-height*.5),-height+1+(pose?.dy||0),height,height);
  }
  ctx.restore();
}
function drawPondFish(a,art,x,y,w,h,flipped){
  const m=townSceneActors.get(a);
  if(m?.role!=='swim'&&!wetResidents.has(a))return false;
  if(!wetTile(pointOf(a)))return false;
  const p=playWorld(pointOf(a)),up=m?.surface||0;
  ctx.save();ctx.beginPath();ctx.ellipse(p.x,p.y+1,w*.42,Math.max(4,w*.16),0,0,Math.PI*2);ctx.clip();
  ctx.globalAlpha*=.31;drawMapCharacter12522(art,Math.round(p.x-w*.38),Math.round(p.y-h*.42),Math.round(w*.76),Math.round(h*.71),flipped);
  ctx.fillStyle='rgba(58,135,151,.42)';ctx.fillRect(p.x-w*.5,p.y-h*.4,w,h);ctx.restore();
  if(up>.01){
    ctx.save();ctx.beginPath();ctx.rect(x-3,p.y-h-3,w+6,h+3);ctx.clip();
    drawMapCharacter12522(art,x,Math.round(p.y+.8*h-h*1.44*up),w,h,flipped);ctx.restore();
    ctx.save();ctx.strokeStyle='rgba(191,234,224,.76)';ctx.lineWidth=1;ctx.beginPath();ctx.ellipse(p.x,p.y+1,w*.32,3.3,0,0,Math.PI);ctx.stroke();ctx.restore();
  }
  return true;
}
function seedPuffs(s){
  const {source,gust}=s.layout;
  ctx.save();for(let i=0;i<8;i++){
    const t=(s.t-.76-i*.092)/3.09;if(t<0||t>1)continue;
    const at=playWorld(mixPoint(source,gust,t)),x=Math.round(at.x+Math.sin(4*t+i*2.1)*(2+7*t)),y=Math.round(at.y-24-11*Math.sin(t*Math.PI)-5*t+Math.cos(t*5+i)*3);
    ctx.globalAlpha=playSmooth(t/.1)*(1-playSmooth((t-.72)/.28));
    ctx.fillStyle='#806d43';ctx.fillRect(x,y+1,1,3);ctx.fillStyle='#fff9db';
    ctx.fillRect(x-2,y-2,1,1);ctx.fillRect(x-1,y-1,3,1);ctx.fillRect(x+2,y-2,1,1);ctx.fillRect(x,y-3,1,2);
  }ctx.restore();
}
function pebbleFall(s){
  const t=s.t,land=playWorld(s.layout.lead),water=playWorld(s.layout.splash);
  ctx.save();
  if(t>=.35&&t<.84){
    const u=(t-.35)/.49,x=playLerp(land.x,water.x,u),y=playLerp(land.y-11,water.y,u)-Math.sin(Math.PI*u)*9;
    ctx.fillStyle='#5c655c';ctx.fillRect(Math.round(x)-2,Math.round(y)-2,5,4);ctx.fillStyle='#e1d5ab';ctx.fillRect(Math.round(x)-1,Math.round(y)-2,3,1);
  }
  for(let i=0;i<3;i++){
    const age=(t-.84-i*.26)/1.62;if(age<0||age>1)continue;
    ctx.globalAlpha=(1-age)*.84;ctx.strokeStyle=i===1?'#9cd3d4':'#ebf3da';ctx.lineWidth=1.25;ctx.beginPath();ctx.ellipse(water.x,water.y,2+16*age,1+6.8*age,0,0,Math.PI*2);ctx.stroke();
  }
  ctx.restore();
}
function giftNut(b,v){
  const s=v?.scene,l=s?.layout||companionLayout(b),dish=playWorld(l.dish);let x=dish.x,y=dish.y-20;
  const lead=v?.members.find(m=>m.role===s?.role&&m.phase==='ready');
  if(lead&&s?.at!=null){
    const p=playWorld(pointOf(lead.actor));
    if(s.role==='give'&&!s.placed){
      const u=playSmooth((s.t-.12)/.88);x=playLerp(p.x+5,x,u);y=playLerp(p.y-11,y,u)-3*Math.sin(u*Math.PI);
    }else if(s.role==='take'&&s.lifted){
      const u=playSmooth((s.t-.82)/.78);x=playLerp(x,p.x-4,u);y=playLerp(y,p.y-24,u);
    }else if(!v.gift)return;
  }else if(!v?.gift)return;
  const art=playSprite('nut');ctx.drawImage(art,Math.round(x-6),Math.round(y-4),12,10);
}
function queueCompanionEffects(b,v,objects){
  if(!v)return;
  const s=v.scene;
  if(b.type==='nutTable'&&(v.gift||s?.at!=null)){objects.push({depth:b.x+b.y+2.7,draw:()=>giftNut(b,v)});return;}
  if(s?.at==null)return;
  if(b.type==='puffStand')objects.push({depth:b.x+b.y+3.5,draw:()=>seedPuffs(s)});
  if(b.type==='pebbleShore'){
    const p=s.layout.splash;objects.push({depth:p[0]+p[1]+.98,draw:()=>pebbleFall(s)});
  }
}
function companionActorDepth(a,depth){
  const m=townSceneActors.get(a);
  if(m?.venue.site.type!=='shadowScreen'||m.phase!=='ready')return depth;
  const b=m.venue.site,p=townLocalPoint(b,.5,.16),wall=p[0]+p[1]+1.013;
  return b.facing===1||b.facing===2?Math.min(depth,wall-.015):Math.max(depth,wall+.015);
}
