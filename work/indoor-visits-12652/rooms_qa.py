"""Test both map renderers with active entering, occupied and exiting visits."""
import argparse, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from time_qa import ROOT, context
HOOK=r"""
window.qaRooms12652=()=>{
 const check=(cond,message)=>{if(!cond)throw Error(message)};
 // Read the actual catalog and use all four projected front edges.
 const exclusions=['breadMarket','postcards','maskStall','stall','saplingKeeperHut','seedSwap','shoeRepair','umbrellaHut','freight'];
 for(const type of exclusions)check(!!CATALOG[type]&&!isRoofRoom12652(type),type+' should stay visible');
 const closed=[...enclosedRoofTypes12652].filter(x=>!!CATALOG[x]);
 for(const type of closed)for(const facing of [0,1,2,3]){
   const site={type,id:983,x:9,y:6,level:1,facing}, shape=buildingOf(site);
   const point=(offset)=>frontPoint(type,site.x,site.y,facing,.5,offset,shape).map(n=>n-.5);
   const [px,py]=point(.26);
   const actor={x:px,y:py,kind:0};const walk={site,facing,phase:'enter'};
   check(!roofRoomCue12652(actor,walk),type+' disappeared on the road '+facing);
   [actor.x,actor.y]=point(-.30);
   check(!!roofRoomCue12652(actor,walk),type+' not hidden under roof '+facing);
   walk.phase='use';check(!!roofRoomCue12652(actor,walk),type+' no cue '+facing);
   walk.phase='exit';[actor.x,actor.y]=point(.30);check(!roofRoomCue12652(actor,walk),type+' did not appear on exit '+facing);
 }
 const added=!RANCH.monsters.length;
 const actor=RANCH.monsters[0]||{id:879,kind:0,name:'test',lv:1,energy:65,happy:80};
 if(added)RANCH.monsters.push(actor);
 check(!!actor,'fixture monster');
 const old={x:actor.x,y:actor.y};
 const origDraw=drawMapActor,origBubble=drawOccupiedRoomFace;
 let body=0,bubble=0;
 const run=(type,shouldHide,kind)=>{
  const site={type,id:983,x:9,y:6,level:1,facing:0};
  const testActor=kind==='monster'?actor:kind==='citizen'?{...actor,kind:undefined,job:'sell',jobTask212:{job:'sell'},jobTarget211:{tradeDuty12543:true,id:site.id}}:{...actor,kind:undefined,job:undefined};
  const group=kind==='citizen'?RANCH.staff:kind==='guest'?RANCH.guests:RANCH.monsters;
  if(testActor!==actor)group.push(testActor);
  RANCH.buildings.push(site);
  const shape=buildingOf(site);
  const point=(offset)=>frontPoint(type,site.x,site.y,0,.5,offset,shape).map(n=>n-.5);
  const walk={site,facing:0,phase:'use',depth:site.x+site.y+(shape.w+shape.h)/2,door:[9,8]};
  WALKS.set(testActor,walk);
  [testActor.x,testActor.y]=point(-.3);body=bubble=0;
  drawMapActor=(...args)=>{if(args[0]===testActor){body++;return;}else return origDraw(...args)};
  drawOccupiedRoomFace=(...args)=>{if(args[0]===site)bubble++;return origBubble(...args)};
  drawWorld(0);
  check((shouldHide?body===0&&bubble===1:body===1&&bubble===0),type+' '+kind+' use counts '+body+' '+bubble);
  [testActor.x,testActor.y]=point(.42);walk.phase='exit';body=bubble=0;
  drawWorld(0);check(body===1&&bubble===0,type+' roof marker remained on exit '+body+' '+bubble);
  WALKS.delete(testActor);RANCH.buildings.pop();if(testActor!==actor)group.pop();
 };
 try{
   run('home',true,'monster');run('shop',true,'citizen');run('tradePost',true,'guest');
   run('rainPavilion',true,'monster');run('farm',false,'monster');
   for(const type of exclusions){run(type,false,'monster');run(type,false,'citizen');}
 }finally{Object.assign(actor,old);if(added)RANCH.monsters.pop();drawMapActor=origDraw;drawOccupiedRoomFace=origBubble;}
 return {covered:closed.length,exceptions:exclusions.length};
};
"""
def examine(engine,pw,path,launcher):
    marker='claimSave12556();const Tu=load();' if launcher else 'claimSave12556();\nconst didLoad=load();'
    data=path.read_text();assert data.count(marker)==1
    code=HOOK.replace('CATALOG','Q' if launcher else 'B').replace('RANCH','Se' if launcher else 'state').replace('WALKS','Pc' if launcher else 'plotWalks')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'game.html';p.write_text(data.replace(marker,code+'\n'+marker))
        ctx,page,errors=context(engine,pw,p,0,mobile=launcher)
        page.wait_for_function("typeof window.qaRooms12652 === \function",timeout=60000)
        print(path.name,page.evaluate('()=>window.qaRooms12652()'),flush=True)
        assert not errors,errors
        ctx.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--web',type=Path,default=ROOT/'web52.html')
    p.add_argument('--inner',type=Path,default=ROOT/'inner52.html');p.add_argument('--chrome',required=True)
    a=p.parse_args()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=a.chrome,args=['--no-sandbox','--disable-dev-shm-usage'])
        examine(b,pw,a.web,False)
        examine(b,pw,a.inner,True)
        b.close()
