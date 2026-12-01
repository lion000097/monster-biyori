// Water-decor geometry and a transient leaf reaction. No new movement routes.
function waterBubble12656(a,asset){
  if(!swimmingGaits.has(asset?.motion))return false;
  const x=Math.round(a.x),y=Math.round(a.y);
  return !isPond(x,y)||!!bridgeAt(x,y);
}
function canPlacePondLeaf12656(x,y,ignoreId=null){
  if(!Number.isInteger(x)||!Number.isInteger(y)||x<=MIN_X||y<=MIN_Y||x>=W-1||y>=H-1||
      !unlocked(x,y)||!isPond(x,y)||isPath(x,y)||sceneryAt(x,y)||bridgeAt(x,y))return false;
  const lot=getBuildingAt(x,y);
  return !lot||lot.id===ignoreId;
}
const pondLeafPictures12656=new Map(),pondLeafReactions12656=new WeakMap();
const pondLeafByActor12656=new WeakMap();
let pondLeafLots12656=null,pondLeafCount12656=-1,pondLeafAny12656=false;
const pondLeafSwatches12656=[
  ['#245d42','#38774b','#57914a','#75a95a','#a4c47c','#c1ce8e'],
  ['#255745','#3d8050','#679a51','#86b462','#aeca72','#d1da9c'],
  ['#385f49','#507a4d','#7b9e58','#96b66b','#bdcd87','#d6dca4']
];
function pondLeafSprite12656(i,f){
  const key=i+':'+f;
  if(pondLeafPictures12656.has(key))return pondLeafPictures12656.get(key);
  const art=pixelSprite(32,24,g=>{
    const colors=pondLeafSwatches12656[i],angle=[.55,2.12,3.69,5.26][f]+[0,.8,2.4][i];
    const cs=Math.cos(angle),sn=Math.sin(angle),tiny=[1,.72,.47][i],center=[15.5,10.5];
    for(let y=0;y<24;y++)for(let x=0;x<32;x++){
      const u=(x-center[0])/(13.2*tiny),v=(y-center[1])/(7.35*tiny);
      const r=Math.hypot(u,v),a=Math.atan2(v,u);
      const edge=.96+.04*Math.sin(a*3+i)+.022*Math.sin(a*7);
      const uu=u*cs+v*sn,vv=-u*sn+v*cs;
      if(r>edge||uu>.12&&Math.abs(vv)<uu*.26)continue;
      const rim=edge-r;
      let shade=rim<.102?(u+v<-.48?3:0):v>.43||u>.67?1:v+u*.4<-.29?3:2;
      const d=Math.min(...[-2.2,-1.27,-.47,.49,1.38,2.3,3.08].map(t=>Math.abs(Math.sin(a-t-angle))));
      if(rim>.14&&r>.30&&d<.095)shade=Math.min(4,shade+(v<.21?1:0));
      if(rim>.18&&r>.31&&(x*11+y*17+i*13)%37<2)shade=Math.min(4,shade+1);
      if(rim<.20&&u+v<-.68&&((x+y)%5!==0))shade=Math.max(4,shade);
      if(rim>.23&&v<-.31&&(x*13+y*21+i)%73<2)shade=5;
      g.fillStyle=colors[shade];g.fillRect(x,y,1,1);
    }
  });
  pondLeafPictures12656.set(key,art);
  return art;
}
function paintPondLeaves12656(g,x,y,f,age=-1){
  const cs=[1,0,-1,0][f],sn=[0,1,0,-1][f];
  const centers=[[-.20,-.14],[.21,.02],[.025,.28]].map(([u,v],i)=>{
    const a=cs*u-sn*v,b=sn*u+cs*v;
    return {i,x:Math.round(x+32*(a-b)),y:Math.round(y+16*(a+b))};
  }).sort((a,b)=>a.y-b.y);
  const opacity=g.globalAlpha;
  const pulse=age>=0&&age<1.12?Math.sin(age*12.5)*(1-age/1.12):0;
  g.save();g.translate(Math.round(x),Math.round(y));
  if(age>=0&&age<1.18){
    for(let i=0;i<2;i++){
      const r=(age-i*.18)/.98;
      if(r<0||r>1)continue;
      const rx=3+19*r,ry=1.55+8*r;
      g.fillStyle=i?'#a9dfd0':'#caedda';g.globalAlpha=opacity*(1-r)*.67;
      // Break the ring into short pixel glints, as on the main-game water.
      for(let j=0;j<24;j++){
        const a=j*Math.PI/12;
        if(j%6===4||j%6===5)continue;
        g.fillRect(Math.round(Math.cos(a)*rx),Math.round(Math.sin(a)*ry),j%5===0?2:1,1);
      }
    }
  }
  g.restore();
  for(const p of centers){
    const sway=Math.round(pulse*(p.i===1?-2:2)),bob=Math.round(pulse*(1+p.i*.38));
    const x=p.x+sway,y=p.y+bob;
    g.save();g.globalAlpha*=.34;g.fillStyle='#236268';
    g.fillRect(x-(9-p.i*2),y+2,18-p.i*4,2);g.restore();
    g.drawImage(pondLeafSprite12656(p.i,f),x-16,y-10);
  }
}
function pondLeafIcon12656(f){
  const key='icon:'+f;
  if(!pondLeafPictures12656.has(key)){
    pondLeafPictures12656.set(key,pixelSprite(64,64,g=>paintPondLeaves12656(g,32,48,f)));
  }
  return pondLeafPictures12656.get(key);
}
function stepPondLeaves12656(){
  const lots=state.buildings;
  if(lots!==pondLeafLots12656||lots.length!==pondLeafCount12656){
    pondLeafLots12656=lots;pondLeafCount12656=lots.length;
    pondLeafAny12656=lots.some(b=>b.type==='pondFloatLeaf');
  }
  if(!pondLeafAny12656)return;
  for(const a of state.monsters){
    if(a.indoorRest||a.expeditionVisit||!swimmingGaits.has(townMotionAsset(a)?.motion)){
      pondLeafByActor12656.delete(a);continue;
    }
    const x=Math.round(a.x),y=Math.round(a.y);
    const previous=pondLeafByActor12656.get(a);
    if(previous?.x===a.x&&previous?.y===a.y)continue;
    const lot=isPond(x,y)&&!bridgeAt(x,y)&&!isPath(x,y)?getBuildingAt(x,y):null;
    const site=lot?.type==='pondFloatLeaf'?lot:null;
    const priorSite=previous?.site;
    if(previous){previous.x=a.x;previous.y=a.y;previous.site=site;}
    else pondLeafByActor12656.set(a,{x:a.x,y:a.y,site});
    if(!site||!previous||priorSite===site)continue;
    const reaction=pondLeafReactions12656.get(site);
    if(!reaction||reaction.x!==site.x||reaction.y!==site.y||townSceneSeconds-reaction.at>=.55)
      pondLeafReactions12656.set(site,{x:site.x,y:site.y,at:townSceneSeconds});
  }
}
