"""Prefer roads for visitor gate, shopping, recovery and return travel."""
from pathlib import Path
import sys

def patch(s):
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:raise ValueError(f'bad anchor count={s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    helper=Path(__file__).with_name('visitor-routing.js').read_text()
    i=s.index('function visitorEntry101(')
    j=s.index('// Shoppers already follow shopPath200.',i)
    once(s[i:j],helper+'''function visitorEntry101(destination,returning=false,preferredSide=null){
  const gates=new Map();
  guestRoadSearch12664(destination,node=>{
    const [x,y]=node.p;
    for(let side=0;side<4;side++){
      const [dx,dy]=guestDirs12664[side];
      if(!gates.has(side)&&!unlocked(x+dx,y+dy))gates.set(side,node);
    }
    return gates.size===4||(returning&&gates.has(preferredSide));
  });
  if(!gates.size)return null;
  let side;
  if(returning)side=gates.has(preferredSide)?preferredSide:gates.keys().next().value;
  else{
    const next=Number.isInteger(state.nextVisitorSide)?state.nextVisitorSide:Math.floor(Math.random()*4);
    side=[0,1,2,3].map(n=>(n+next)%4).find(n=>gates.has(n));
    state.nextVisitorSide=(side+1)%4;
  }
  const node=gates.get(side),[gx,gy]=node.p,[dx,dy]=guestDirs12664[side],path=[];
  for(let at=node;at;at=at.previous)path.push(at.p);
  const distance=unlocked(gx+dx*2,gy+dy*2)?1:2;
  return {x:gx+dx*distance,y:gy+dy*distance,side,path};
}
''')
    once("const pos=townStop?rnd(entranceRoads(townStop)):spot?nearestPlace(12,9,spot.x,spot.y):nearestPlace(12,9,10,8);",
         "const pos=guestPreferredDoor12664(spot);")
    once("a.path=pathTo(a.x,a.y,Math.round(a.tx),Math.round(a.ty));",
         "a.path=guestRoadRoute12664(a.x,a.y,a.tx,a.ty);")
    once("g.route212=safe?pathTo(g.x,g.y,Math.round(goal[0]),Math.round(goal[1]),roadOnly):[];",
         "if(g.phase212==='leave'){beginReturn212(g);return !g.route212.length;}\n  g.route212=safe?(roadOnly?pathTo(g.x,g.y,Math.round(goal[0]),Math.round(goal[1]),true):guestRoadRoute12664(g.x,g.y,...goal)):[];")
    once("(!passable(Math.round(p[0]),Math.round(p[1]))||!bridgeEdge(g.x,g.y,...p))",
         "(!passable(Math.round(p[0]),Math.round(p[1]))||!streetEdge(g.x,g.y,...p))")
    once("  return spots;\n}\nfunction beginReturn212(g){",
         "  return spots.sort((a,b)=>Number(residentRoad(b.x,b.y))-Number(residentRoad(a.x,a.y))||a.distance-b.distance);\n}\nfunction beginReturn212(g){")
    once("pathTo(g.x,g.y,Math.round(target[0]),Math.round(target[1])):[];",
         "guestRoadRoute12664(g.x,g.y,...target):[];")
    once("const fallback=pathTo(g.x,g.y,Math.round(g.shopX200),Math.round(g.shopY200));",
         "const fallback=guestRoadRoute12664(g.x,g.y,g.shopX200,g.shopY200);")
    once("g.route212=pathTo(g.x,g.y,...target);","g.route212=guestRoadRoute12664(g.x,g.y,...target);")
    once("const route=pathTo(...start,...door);","const route=guestRoadRoute12664(...start,...door);")
    once("g.route212=g.entered211?pathTo(g.x,g.y,Math.round(goal[0]),Math.round(goal[1])):",
         "g.route212=g.entered211?guestRoadRoute12664(g.x,g.y,...goal):")
    once("g.route212=pathTo(g.x,g.y,Math.round(goal[0]),Math.round(goal[1]));",
         "g.route212=guestRoadRoute12664(g.x,g.y,...goal);")
    once("visitorEntry101=scoped(visitorEntry101);","visitorEntry101=scoped(visitorEntry101);guestRoadRoute12664=scoped(guestRoadRoute12664);")
    return s

if __name__=='__main__':
    a,b=map(Path,sys.argv[1:3]);b.write_text(patch(a.read_text()))
