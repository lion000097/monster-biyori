from pathlib import Path
import sys

def fix(s,compact=False):
    def replace(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(old[:160])
        s=s.replace(old,new)
    replace("if(b.type==='echoStage'&&areaContains(b,x,y))","if((b.type==='echoStage'||b.type==='monsterGarden')&&areaContains(b,x,y))")
    if compact:
        replace("if(t.type!=='worldtree'&&t.type!=='monsterGarden')(y.occluders","if(t.type!=='worldtree')(y.occluders")
        replace("t.x+t.y+(t.type==='monsterGarden'?.01:(l.w+l.h)/2)","t.x+t.y+(l.w+l.h)/2")
        replace("return[y,v,at(g,-.07),at(.5,-.07),at(.5,-M)]","return safeVisitApproach(e,t,[y,v,at(g,-.07),at(.5,-.07),at(.5,-M)])")
    else:
        replace("if(b.type!=='worldtree'&&b.type!=='monsterGarden')(objects.occluders","if(b.type!=='worldtree')(objects.occluders")
        replace("b.x+b.y+(b.type==='monsterGarden'?.01:(m.w+m.h)/2)","b.x+b.y+(m.w+m.h)/2")
        replace("return [edge,gate,at(reachable,-.07),at(.5,-.07),at(.5,-depth)];","return safeVisitApproach(site,door,[edge,gate,at(reachable,-.07),at(.5,-.07),at(.5,-depth)]);")
    replace("function solidFoot(b,x,y)", """// Visitors stop at the accessible edge of an ornamental object. Keep the
// waypoints on the way in so that the same clear path can be followed out.
function safeVisitApproach(site,door,points){
  if(!roadOrnament(site.type)||playDecor[site.type]||quietRules[site.type]||gardenVisitRules[site.type])return points;
  const path=[];
  let from=door;
  for(const to of points){
    const dx=to[0]-from[0],dy=to[1]-from[1],steps=Math.max(1,Math.ceil(Math.hypot(dx,dy)*24));
    for(let i=1;i<=steps;i++){
      if(!solidFoot(site,from[0]+dx*i/steps,from[1]+dy*i/steps))continue;
      if(i>1)path.push([from[0]+dx*(i-1)/steps,from[1]+dy*(i-1)/steps]);
      return path;
    }
    path.push(to);
    from=to;
  }
  return path;
}
function solidFoot(b,x,y)""")
    replace('function quietSeat(member){','function quietSeat(member,bell=null){')
    replace('member.bellIndex=Math.floor(Math.random()*bells.length);','member.bellIndex=bell??Math.floor(Math.random()*bells.length);')
    replace('function quietEnter(member,walk){\n  const seat=quietSeat(member), site=member.venue.site;', '''function visitLaneClear(site,start,points){
  let from=start;
  for(const to of points){
    const dx=to[0]-from[0],dy=to[1]-from[1];
    const steps=Math.max(1,Math.ceil(Math.hypot(dx,dy)*24));
    for(let i=1;i<=steps;i++){
      const x=from[0]+dx*i/steps,y=from[1]+dy*i/steps;
      const tx=Math.round(x),ty=Math.round(y);
      if(areaContains(site,tx,ty))continue;
      if(isPond(tx,ty)||blockedScenery(tx,ty))return false;
      const other=getBuildingAt(tx,ty);
      if(other&&(!roadOrnament(other.type)||solidFoot(other,x,y)))return false;
    }
    from=to;
  }
  return true;
}
function quietEnter(member,walk){
  const site=member.venue.site;
  let seat=quietSeat(member);''')
    replace('  walk.points=[...apron,seat];walk.out=[...apron].reverse().concat([[...member.door]]);', '''  if(site.type==='monsterBellStand'){
    const first=member.bellIndex,count=quietArtData.bells[validFacing(site.facing)].length;
    for(let i=0;!visitLaneClear(site,member.door,[...apron,seat]);){
      if(++i>=count)return false;
      seat=quietSeat(member,(first+i)%count);
    }
  }else if(!visitLaneClear(site,member.door,[...apron,seat]))return false;
  walk.points=[...apron,seat];walk.out=[...apron].reverse().concat([[...member.door]]);''')
    replace("member.seat=seat;member.walk=walk;member.phase='enter';\n}\nfunction quietTurn", "member.seat=seat;member.walk=walk;member.phase='enter';return true;\n}\nfunction quietTurn")
    if compact:
        replace('if(quietRules[t.type]){quietEnter(e,o);return true}', 'if(quietRules[t.type])return quietEnter(e,o);')
    else:
        replace('if(quietRules[site.type]){quietEnter(m,walk);return true;}', 'if(quietRules[site.type])return quietEnter(m,walk);')
    return s.replace('1.26.32 確認版','1.26.33 確認版')
if __name__=='__main__':
    src,dest=map(Path,sys.argv[1:3])
    dest.write_text(fix(src.read_text(),'--compact' in sys.argv[3:]))
