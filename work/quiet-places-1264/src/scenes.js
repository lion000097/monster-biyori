// Clock, routes, ownership, save recovery and walk animations come from the town simulation.
const quietRules = {
  birdRestBranch:    {people:['monster'], min:1,max:1,wait:48,stay:4.8},
  rootNapGarden:     {people:['monster'], min:1,max:2,wait:51,stay:7.2},
  saplingKeeperHut:  {people:['citizen','monster'], min:2,max:2,wait:49,stay:6.5,ensemble:true},
  royalAudienceRoom: {people:['monster'], min:2,max:2,wait:54,stay:6.8,ensemble:true},
  monsterBellStand:     {people:['monster'], min:1,max:1,wait:37,stay:4.6},
  palaceDanceCourt:  {people:['monster'], min:2,max:3,wait:39,stay:8.4,ensemble:true}
};
Object.assign(townSceneRules,quietRules);
Object.assign(townSceneActs,{birdRestBranch:'枝で羽を休めている',rootNapGarden:'根にもたれてお昼寝中',
  saplingKeeperHut:'鉢苗を見に来ている',royalAudienceRoom:'玉座の前で待っている',
  monsterBellStand:'真鍮の鐘をちょんと鳴らしている',palaceDanceCourt:'踊る仲間を待っている'});

function quietHours(type,h){
  if(type==='palaceDanceCourt')return h>=17&&h<21;
  if(type==='rootNapGarden'||type==='saplingKeeperHut')return h>=6&&h<18;
  return true;
}
function quietEdgeVisit(type){return type==='birdRestBranch'||type==='monsterBellStand';}
function quietGround(site,point){
  const r=plotImageRect(site),g=unprojectGround(r.x+point[0],r.y+point[1]);
  return [g.x-.5,g.y-.5];
}
function quietSeat(member){
  const site=member.venue.site,type=site.type,face=validFacing(site.facing);
  if(type==='monsterBellStand'){
    const bells=quietArtData.bells[face];
    member.bellIndex=Math.floor(Math.random()*bells.length);
    const [cx,cy]=bells[member.bellIndex], r=plotImageRect(site);
    const door=projectGround(member.door[0]+.5,member.door[1]+.5);
    // Stand on the grass in front of the plinth with the struck bell beside the shoulder.
    member.bellSide=member.bellIndex===1?(door.x<r.x+cx?-1:1):(member.bellIndex===0?-1:1);
    const large=SPECIES[member.actor.kind]?.large;
    return quietGround(site,[cx+member.bellSide*(large?23:18),cy+(large?28:24)]);
  }
  const q=quietArtData.seats[type][face][member.slot];
  member.raise=q[2]||0;
  return quietGround(site,q);
}
function quietEnter(member,walk){
  const seat=quietSeat(member), site=member.venue.site;
  const apron=quietEdgeVisit(site.type)?[]:walk.points.slice(0,4);
  if(site.type==='monsterBellStand'){
    const r=plotImageRect(site), bells=quietArtData.bells[validFacing(site.facing)];
    const [left,right]=[bells[0],bells[2]];
    const groundAt=x=>left[1]+(right[1]-left[1])*(x-left[0])/(right[0]-left[0])+19;
    const start=projectGround(member.door[0]+.5,member.door[1]+.5);
    const x=start.x-r.x, y=start.y-r.y;
    if(y<groundAt(x)){
      // Approach from behind by passing the nearest stone post first.
      const end=x<(left[0]+right[0])/2?20:108;
      apron.push(quietGround(site,[end,groundAt(end)-9]),quietGround(site,[end,groundAt(end)+7]));
    }
  }
  walk.points=[...apron,seat];walk.out=[...apron].reverse().concat([[...member.door]]);
  member.seat=seat;member.walk=walk;member.phase='enter';
}
function quietTurn(member,target){
  const a=member.actor;
  return townTravelFacing(target[0]-a.x,target[1]-a.y,townMotionPose(a).facing);
}
function quietStepGroup(v,dt){
  const type=v.site.type,rule=quietRules[type],members=v.members;
  if(!members.length)return;
  const stop=()=>{
    for(const m of members.slice()){
      if(m.phase==='road')townRelease(m);
      else if(m.phase==='use'||m.phase==='enter')townLeave(m);
    }
  };
  const present=members.filter(m=>m.phase==='use');
  if(members.length<rule.min||!quietHours(type,state.hour)||members.some(m=>m.phase==='exit')){stop();return;}
  if(!v.running){
    if(present.length!==members.length)return;
    v.running=true;v.elapsed=0;
    for(const m of members){
      if(type==='saplingKeeperHut')m.actor.act=m.kind==='citizen'?'鉢苗に水やり中':'水やりをそばで見ている';
      if(type==='royalAudienceRoom')m.actor.act=m.slot?'玉座に向かっておじぎ':'玉座に腰かけている';
      if(type==='palaceDanceCourt')m.actor.act=m.slot?'仲間の踊りをまねしている':'くるっと踊っている';
    }
  }
  v.elapsed+=dt;
  if(v.elapsed>=rule.stay)stop();
}
function quietPose(actor,size,member){
  const v=member.venue,type=v.site.type,t=member.stay,slot=member.slot;
  const front=[3,2,1,0][validFacing(v.site.facing)],toward=quietTurn(member,[v.site.x+(v.site.w||B[type].w)/2-.5,v.site.y+(v.site.h||B[type].h)/2-.5]);
  const mate=v.members.find(other=>other!==member),faceMate=mate?quietTurn(member,[mate.actor.x,mate.actor.y]):toward;
  const settled=Math.min(1,t/.65),base={frame:0,facing:front};
  if(type==='birdRestBranch')return {...base,dy:-Math.round((member.raise||0)*settled),grounded:settled,hideShadow:true};
  if(type==='rootNapGarden')return {...base,heightScale:1-.28*settled,dy:1,grounded:1,icon:t>1.6&&t<5.7?'Zz':''};
  if(type==='monsterBellStand'){
    const r=plotImageRect(v.site),[bx,by]=quietArtData.bells[validFacing(v.site.facing)][member.bellIndex];
    const p=projectGround(actor.x+.5,actor.y+.5),x=r.x+bx,y=r.y+by+5;
    const pulse=Math.sin(Math.PI*clamp((t-.9)/.60,0,1));
    return {...base,facing:quietTurn(member,quietGround(v.site,[bx,by+8])),heightScale:1-.06*pulse,
      dx:Math.round(Math.sign(x-p.x)*4*pulse),tap:pulse,bellX:x,bellY:y};
  }
  if(type==='royalAudienceRoom'){
    if(!slot)return {...base,facing:faceMate,heightScale:.84,dy:-(member.raise||0),grounded:1,hideShadow:true};
    const s=v.running?v.elapsed:0,bow=Math.sin(Math.PI*clamp((s-1.15)/2.0,0,1));
    return {...base,facing:faceMate,heightScale:1-.30*bow,dx:Math.round(Math.sign((mate?.actor.x-mate?.actor.y)-(actor.x-actor.y))*3*bow)||0,dy:Math.round(1.5*bow),grounded:1};
  }
  if(type==='saplingKeeperHut'){
    const target=quietArtData.targets[type][validFacing(v.site.facing)],point=quietGround(v.site,target);
    const face=member.kind==='citizen'?quietTurn(member,point):faceMate;
    return {...base,facing:face,water:member.kind==='citizen'&&v.running,waterTime:v.elapsed,waterTarget:target,waterSite:v.site};
  }
  if(type==='palaceDanceCourt'&&v.running){
    const beat=Math.max(0,v.elapsed-slot*.42),step=Math.floor(beat/.43),spin=[0,1,2,3,0,0,0,0];
    return {facing:(front+spin[step%8])%4,frame:step%8<4?1+step%2:0,dy:-Math.round(2*Math.max(0,Math.sin(beat*Math.PI/.43))),icon:step%8===5?'♪':''};
  }
  return base;
}
function quietDrawWatering(pose,x,foot,size){
  if(!pose.water)return;
  const r=plotImageRect(pose.waterSite),targetX=r.x+pose.waterTarget[0],targetY=r.y+pose.waterTarget[1];
  const side=Math.sign(targetX-x)||1,t=pose.waterTime,pour=t>.7&&t<5.6;
  const handX=Math.round(x+side*size*.23),handY=Math.round(foot-size*.34-(pour?2:0));
  ctx.save();ctx.translate(handX,handY);ctx.scale(side,1);
  ctx.fillStyle='#35585c';ctx.fillRect(-4,-4,8,7);ctx.fillRect(-6,-6,4,2);ctx.fillRect(-6,-5,2,5);ctx.fillRect(2,-2,5,2);ctx.fillRect(6,-3,3,2);
  ctx.fillStyle='#70aaa2';ctx.fillRect(-3,-3,6,4);ctx.fillStyle='#b9d9b8';ctx.fillRect(-2,-3,4,1);ctx.restore();
  if(!pour)return;
  for(let i=0;i<3;i++){
    const u=(t*1.45+i/3)%1;ctx.fillStyle=i===1?'#b6edeb':'#72bece';
    ctx.fillRect(Math.round(handX+side*8+(targetX-handX-side*8)*u),Math.round(handY-2+(targetY-handY+2)*u*u),2,2);
  }
}

function quietForeground(objects,visible){
  for(const site of visible){
    if(!quietRules[site.type]||!townSceneState(site)?.members.length)continue;
    const r=plotImageRect(site);
    if(site.type==='monsterBellStand'){
      const hit=quietArt.bellMoment(site);
      if(hit){
        const actor=hit.member.actor, size=buildingOf(site);
        const depth=Math.max(actor.x+actor.y+1,site.x+site.y+(size.w+size.h)/2)+.5;
        objects.push({depth,draw:()=>quietArt.effects(site,r)});
      }
      continue;
    }
    const front=quietArt.get(site.type,site.facing,'front');
    if(!front)continue;
    const m=buildingOf(site);
    objects.push({depth:site.x+site.y+(m.w+m.h)/2+.015,draw:()=>ctx.drawImage(front,r.x,r.y,r.w,r.h)});
  }
}
