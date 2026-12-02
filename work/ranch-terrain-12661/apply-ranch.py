from pathlib import Path
import sys

def patch(s):
    def one(old,new):
        nonlocal s
        assert s.count(old)==1,old
        s=s.replace(old,new)
    one("'palace','hut','ranch',","'palace','hut',")
    one("['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(walk.site.type)","['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza','ranch'].includes(walk.site.type)")
    one("  if(site.type==='tradePost')return [edge,gate,at(reachable,-.07),at(.5,-.07),at(.5,-.88)];","""  if(site.type==='ranch'){
    // Stand on the open grass rather than inside the roof or at the road.
    // In the rear-facing view, approach along the right of the shelter.
    const apron=at(reachable,-.10);
    if(dir===2)return [edge,gate,apron,at(.88,-.12),at(.90,-.80),at(.76,-1.21)];
    const [along,offset]=[[.55,-.88],[.54,-.54],null,[.50,-.78]][dir];
    return [edge,gate,apron,at(along,-.12),at(along,offset)];
  }
  if(site.type==='tradePost')return [edge,gate,at(reachable,-.07),at(.5,-.07),at(.5,-.88)];""")
    one("  const townPose=giftGesture(o)||townMemberPose(o,size);","""  const ranchWalk=monster?plotWalks.get(o):null;
  const ranchWork=ranchWalk?.site.type==='ranch'&&ranchWalk.phase==='use'&&o.ranchTarget200===ranchWalk.site.id;
  const gathering=ranchWork?Math.sin(Math.PI*Math.min(1,ranchWalk.remaining/1.6))**2:0;
  const townPose=ranchWork?{heightScale:1-.075*gathering,dy:-Math.round(gathering*1.5),grounded:1}:giftGesture(o)||townMemberPose(o,size);""")
    one("""  const phase=stepPlotWalk(m,r,dest,dt,1.6,()=>{m.act='素材を集めている'});
  if(phase==='cancelled'){m.ranchTarget200=null;m.ranchGoal200=null;continue;}
  if(phase!=='done')continue;
  const amount=ranchYield(m,r);
  const qty=gatherMaterial211(m,amount);m.produce=0;m.ranchTarget200=null;m.ranchGoal200=null;m.act=qty>0?'素材を生産！':'素材を整理している';monsterWalkTimer139(m).harvestBubble=2;
  if(qty>0&&state.villageLv>=10&&state.villageLv<20)villageAdd(.12);
  if(qty>0)swirls.push({x:m.x*T+16,y:m.y*T,life:1,text:'📦+'+qty});""","""  const phase=stepPlotWalk(m,r,dest,dt,1.6,()=>{m.act='素材を集めている'},()=>{
    // The existing yield is granted once, at the end of work on the grass.
    const qty=gatherMaterial211(m,ranchYield(m,r));
    m.produce=0;m.act=qty>0?'素材を生産！':'素材を整理している';monsterWalkTimer139(m).harvestBubble=2;
    if(qty>0&&state.villageLv>=10&&state.villageLv<20)villageAdd(.12);
    if(qty>0)swirls.push({x:(m.x+.5)*T,y:m.y*T,life:1,text:'📦+'+qty});
  });
  if(phase==='cancelled'||phase==='done'){m.ranchTarget200=null;m.ranchGoal200=null;}""")
    return s

if __name__=='__main__':
    Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
