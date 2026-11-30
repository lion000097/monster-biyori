from pathlib import Path
CONTACT="// Foot coordinates follow the same half-tile convention as townLocalPoint.\nfunction plotAxes(b, x, y) {\n  const m = buildingOf(b), dx = x+.5-b.x, dy = y+.5-b.y;\n  switch(validFacing(b.facing)) {\n    case 1:return [dy,m.w-dx];\n    case 2:return [m.w-dx,m.h-dy];\n    case 3:return [m.h-dy,dx];\n    default:return [dx,dy];\n  }\n}\nfunction solidFoot(b,x,y) {\n  if (!b) return false;\n  if (playDecor[b.type]) {\n    for (const part of playParts(b)) {\n      const dx=x-part.point[0],dy=y-part.point[1];\n      const lateral=b.facing%2?dy:dx,along=b.facing%2?dx:dy;\n      const k=part.key;\n      if(k.startsWith('stage'))continue; // The top is the performance floor.\n      if(k.startsWith('screen')) {\n        if(Math.abs(lateral)<.81&&Math.abs(along)<.14)return true;\n        continue;\n      }\n      const radii=k.startsWith('stump')?[.62,.56]:k.startsWith('log')?[.65,.30]:\n        k.startsWith('post')?[.18,.18]:k.startsWith('bank')?[.44,.25]:\n        k.startsWith('pebble')?[.45,.23]:k.startsWith('handoff')?[.34,.30]:\n        k.startsWith('puff')?[.30,.30]:k==='stone'?[part.w/85,part.w/105]:[.20,.19];\n      if((lateral/radii[0])**2+(along/radii[1])**2<1)return true;\n    }\n    return false;\n  }\n  if(isFence(b.type))return true;\n  if(!roadOrnament(b.type))return false;\n  if(['sunTiles','shiroMosaic','pawStamp','flowerGrassBlock'].includes(b.type))return false;\n  const [u,v]=plotAxes(b,x,y),m=buildingOf(b),w=b.facing%2?m.h:m.w,h=b.facing%2?m.w:m.h;\n  if(b.type==='memorialGate')return Math.min(u,w-u)<.30&&Math.abs(v-h*.5)<.25;\n  return Math.abs(u-w*.5)<=Math.max(.30,w*.39)&&Math.abs(v-h*.5)<=Math.max(.30,h*.38);\n}\nfunction streetEdge(x,y,nx,ny){\n  const from=getBuildingAt(Math.round(x),Math.round(y)),to=getBuildingAt(Math.round(nx),Math.round(ny));\n  if(!from&&!to)return true;\n  for(let i=0;i<=8;i++){\n    const u=x+(nx-x)*i/8,v=y+(ny-y)*i/8;\n    if(solidFoot(from,u,v)||(to!==from&&solidFoot(to,u,v)))return false;\n  }\n  return true;\n}\nfunction clearPlaySegment(a,b,site){\n  const n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])*10));\n  for(let i=1;i<=n;i++)if(!playDry([a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n],site))return false;\n  return true;\n}\n// Ordinary travel stays on coarse routes. Only a blocked play leg needs a local\n// quarter-tile detour around a prop; every connection, including the last, is tested.\nfunction playDetour(start,goal,site){\n  if(!playDry(goal,site))return null;\n  if(clearPlaySegment(start,goal,site))return [goal];\n  const distance=p=>Math.hypot(p[0]-goal[0],p[1]-goal[1]);\n  const queue=[{p:start,d:0,score:distance(start),prev:null}],seen=new Map();\n  const origin=start.map(x=>Math.round(x*4));\n  while(queue.length&&seen.size<1800){\n    let best=0;\n    for(let i=1;i<queue.length;i++)if(queue[i].score<queue[best].score)best=i;\n    const node=queue[best];queue[best]=queue.at(-1);queue.pop();\n    const [a,b]=node.p.map(x=>Math.round(x*4)),id=a+','+b;\n    if(seen.has(id))continue;seen.set(id,true);\n    if(distance(node.p)<1.25&&clearPlaySegment(node.p,goal,site)){\n      const out=[goal];for(let n=node;n.prev;n=n.prev)out.push(n.p);\n      return out.reverse();\n    }\n    for(const [dx,dy] of playStepDirs){\n      const u=a+dx,v=b+dy,p=[u/4,v/4];\n      if(Math.abs(u-origin[0])+Math.abs(v-origin[1])>distance(start)*4+18||seen.has(u+','+v)||!clearPlaySegment(node.p,p,site))continue;\n      queue.push({p,prev:node,d:node.d+.25,score:node.d+.25+distance(p)});\n    }\n  }\n  return null;\n}\nfunction routedPlayLeg(start,points,site){\n  const out=[];let last=start;\n  for(let i=0;i<points.length;i++){\n    const p=points[i];if(i<points.length-1&&!playDry(p,site))continue;\n    const part=playDetour(last,p,site);if(!part)return null;\n    out.push(...part);last=p;\n  }\n  return out;\n}\nfunction rotatePlayOffset(b,right,front){\n  const dx=right+front,dy=front-right;\n  const [x,y]=[[dx,dy],[-dy,dx],[-dx,-dy],[dy,-dx]][validFacing(b.facing)];\n  return beside(townLocalPoint(b,.5,.5),x,y);\n}\nfunction stumpHidingPoint(b){\n  const center=townLocalPoint(b,.5,.5),p=rotatePlayOffset(b,-.45,-.24);\n  // Hide on the screen-far side even when the artwork turns by half a turn.\n  return p[0]+p[1]<=center[0]+center[1]?p:\n    [center[0]-(p[1]-center[1]),center[1]-(p[0]-center[0])];\n}\n// Compare feet with the two rear and two front edges only when the sprite\n// can actually cover this actor. Interiors retain their venue-specific layers.\nfunction outsidePlotDepth(actor,depth,lots,visit){\n  const x=actor.x+.5,y=actor.y+.5,p=projectGround(x,y);\n  let low=-Infinity,high=Infinity;\n  for(const entry of lots){\n    const {b,m,r,d}=entry;\n    if(entry.prop){\n      const prop=entry.prop,anchor=playWorld(prop.point);\n      if(Math.abs(p.x-anchor.x)>prop.w*.5+12||p.y<anchor.y-prop.h||p.y>anchor.y+32)continue;\n      const size=buildingOf(b),dx=x-b.x,dy=y-b.y;\n      if((dx<0&&dy<size.h)||(dy<0&&dx<size.w))high=Math.min(high,d-.001);\n      else if((dx>=size.w&&dy>=0)||(dy>=size.h&&dx>=0))low=Math.max(low,d+.001);\n      continue;\n    }\n    if(entry.part){\n      const part=entry.part,anchor=playWorld(part.point);\n      if(Math.abs(p.x-anchor.x)>part.w*.48||p.y<anchor.y-part.h||p.y>anchor.y+28)continue;\n      const z=b.facing%2?actor.x-part.point[0]:actor.y-part.point[1];\n      if(z<0)high=Math.min(high,d-.001);else low=Math.max(low,d+.001);\n      continue;\n    }\n    if(b.type==='echoStage'&&areaContains(b,x,y)){low=Math.max(low,d+.001);continue;}\n    if(visit?.site===b&&areaContains(b,x,y))continue;\n    if(p.x<r.x-14||p.x>r.x+r.w+14||p.y<r.y||p.y>r.y+r.h+35)continue;\n    const dx=x-b.x,dy=y-b.y;\n    if((dx<0&&dy<m.h)||(dy<0&&dx<m.w))high=Math.min(high,d-.001);\n    else if((dx>=m.w&&dy>=0)||(dy>=m.h&&dx>=0))low=Math.max(low,d+.001);\n  }\n  return low<=high?Math.min(high,Math.max(low,depth)):depth;\n}\nfunction accessibleShopSeat(site,slot,v){\n  const u=.35+.16*(slot%3),seat=townLocalPoint(site,u,v);\n  return solidFoot(site,...seat)?townLocalPoint(site,u,.97):seat;\n}\n"
def one(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b)
def fix(s,compact=False):
 def edit(a,b):
  nonlocal s;s=one(s,a,b)
 edit('function playDry(p,site){',CONTACT+'\nfunction playDry(p,site){')
 edit('return !lot||lot===site||(roadOrnament(lot.type)&&residentRoad(x,y));','return (!lot||lot===site||(roadOrnament(lot.type)&&residentRoad(x,y)))&&!solidFoot(lot,...p);')
 edit('  if(!allowed(cell,site))return nodes;',"""  if(allowed===playDry){
    nodes.site=site;
    if(!playDry(goal,site))return nodes;
    allowed=(p,b)=>getBuildingAt(...p)===b||playDry(p,b);
  }
  if(!allowed(cell,site))return nodes;""")
 edit('  return [...route.points,goal.slice()];','  const points=[...route.points,goal.slice()];\n  return nodes.site?routedPlayLeg([actor.x,actor.y],points,nodes.site):points;')
 edit('  return walkPlotLeg(m.actor,[p],dt);',"""  if(clearPlaySegment(pointOf(m.actor),p,m.venue.site)){m.detour=null;return walkPlotLeg(m.actor,[p],dt);}
  if(!m.detour||m.detour.goal[0]!==p[0]||m.detour.goal[1]!==p[1]){
    const points=playDetour(pointOf(m.actor),p,m.venue.site);
    if(!points)return false;
    m.detour={goal:p.slice(),points};
  }
  return walkPlotLeg(m.actor,m.detour.points,dt);""")
 i=s.index('function companionLayout(b)');j=s.index('function safeStepTo',i)
 t=s[i:j].replace('worldOffset(c,','rotatePlayOffset(b,').replace('-.38,-.13','-.45,-.24').replace('mixPoint(c,end,.30)','mixPoint(c,end,.50)')
 s=s[:i]+t+s[j:]
 # Use the edge beside the leaf pile, keeping the boat's water course intact.
 edit('const cast=add(w,d,-.78),launch=',"const cast=add(w,d,-.62),launch=")
 edit('if(m.points.some(p=>!playDry(p,m.venue.site)))', "if(m.points.some(p=>!playDry(p,m.venue.site))||(m.points.length&&!clearPlaySegment(pointOf(m.actor),m.points[0],m.venue.site)))")
 edit("hidden:rotatePlayOffset(b,-.45,-.24)", "hidden:stumpHidingPoint(b)")
 edit("  if(b.type==='echoStage')depth=", """  if(part.key.startsWith('screen'))(objects.occluders??=[]).push({b,part,d:depth});
  if(b.type==='echoStage')depth=""")

 edit("if(b.type==='echoStage')depth=b.x+b.y+.04;", "if(b.type==='echoStage'){const m=buildingOf(b);depth=b.x+b.y+(m.w+m.h)/2;(objects.occluders??=[]).push({b,m,r:plotImageRect(b,m),d:depth});}")
 edit('  for(const part of playParts(b)){\n    if(companionScenes', """  for(const part of playParts(b)){
    if(!part.key.startsWith('screen')&&!part.key.startsWith('stage'))
      (objects.occluders??=[]).push({b,prop:part,d:part.point[0]+part.point[1]+1.013});
    if(companionScenes""")
 # Road-only graph callers which enumerate directions directly must also test the edge.
 if compact:
  edit('if(n.has(d)||!residentRoad(s,l))continue;const f={p:[s,l],door:i.door','if(n.has(d)||!residentRoad(s,l)||!streetEdge(...i.p,s,l))continue;const f={p:[s,l],door:i.door')
  edit('if(!tileIsFree191(i,s)){n.path=[];continue}const l=i-n.x','if(!tileIsFree191(i,s)||!streetEdge(n.x,n.y,i,s)){n.path=[];continue}const l=i-n.x')
  edit("if(K[e.type])return townLocalPoint(e,.35+.16*(t%3),e.type==='catLedge'?.39:.74);","if(K[e.type])return accessibleShopSeat(e,t,e.type==='catLedge'?.39:.74);")
 else:
  edit('if(roads.has(key)||!residentRoad(x,y))continue;', 'if(roads.has(key)||!residentRoad(x,y)||!streetEdge(...node.p,x,y))continue;')
  edit('if(!tileIsFree191(nx,ny)){a.path=[];continue;}', 'if(!tileIsFree191(nx,ny)||!streetEdge(a.x,a.y,nx,ny)){a.path=[];continue;}')
  edit("if(villageAdditions75[site.type])return townLocalPoint(site,.35+.16*(slot%3),site.type==='catLedge'?.39:.74);","if(villageAdditions75[site.type])return accessibleShopSeat(site,slot,site.type==='catLedge'?.39:.74);")
 if compact:
  edit("roadOrnament(n.type)&&isPath(e,t)};canBuild", "roadOrnament(n.type)&&isPath(e,t)&&!solidFoot(n,e,t)};canBuild")
  edit('function neighbors(e,t){return[[e+1,t],[e-1,t],[e,t+1],[e,t-1]].filter(e=>isWalkable(e[0],e[1]))}', 'function neighbors(e,t){return[[e+1,t],[e-1,t],[e,t+1],[e,t-1]].filter(p=>isWalkable(...p)&&streetEdge(e,t,...p))}')
  edit('y.push({depth:t.x+t.y+(t.type===',"""if(t.type!=='worldtree'&&t.type!=='monsterGarden')(y.occluders??=[]).push({b:t,m:l,r:d,d:t.x+t.y+(l.w+l.h)/2});y.push({depth:t.x+t.y+(t.type===""")
  edit('companionActorDepth(u,w),draw:', 'outsidePlotDepth(u,companionActorDepth(u,w),y.occluders||[],h),draw:')
 else:
  edit('roadOrnament(building.type)&&isPath(x,y));','roadOrnament(building.type)&&isPath(x,y)&&!solidFoot(building,x,y));')
  edit('.filter(p=>isWalkable(p[0],p[1]))}', '.filter(p=>isWalkable(...p)&&streetEdge(x,y,...p))}')
  edit("objects.push({depth:b.x+b.y+(b.type==='monsterGarden'", """if(b.type!=='worldtree'&&b.type!=='monsterGarden')(objects.occluders??=[]).push({b,m,r,d:b.x+b.y+(m.w+m.h)/2});
    objects.push({depth:b.x+b.y+(b.type==='monsterGarden'""")
  edit('companionActorDepth(o,depth),draw:', 'outsidePlotDepth(o,companionActorDepth(o,depth),objects.occluders||[],visit),draw:')
 return s.replace("1.26.31 確認版","1.26.32 確認版")

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description='もんすたー日和 お届け確認版に重なり修正を適用')
 parser.add_argument('input',type=Path)
 parser.add_argument('output',type=Path)
 parser.add_argument('--compact',action='store_true')
 args=parser.parse_args()
 args.output.write_text(fix(args.input.read_text(),args.compact))
