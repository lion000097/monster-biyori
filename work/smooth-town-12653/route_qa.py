"""Cross-check reachability against the historic full flood, with all bridge states."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,tempfile
web,launcher,fixture=map(Path,sys.argv[1:4])
f=json.loads(fixture.read_text())
f.update(speed=0,starterGuide='done',sceneCamera81=False,buildingUpdateDelivery={})
hook=r"""
window.qaRoute12653=()=>{
 const start=performance.now();
 const buildingCount=state.buildings.length;
 if(buildingCount<500)throw Error('crowded fixture not loaded');
 const lots=state.buildings.filter(b=>['bakery','breadMarket','traderTent','tradePost','clinic','herbPlot','freight','milk','shop','musicHall','musicMaker','home','restaurant','starTerrace'].includes(b.type));
 const old=(a,b)=>{
   const doors=entranceRoads(a);if(!doors.length)return false;
   const reachable=townStreetRoutes(doors,128);
   return entranceRoads(b).some(([x,y])=>reachable.has(keyXY(x,y)));
 };
 const sample=lots.filter((_,i)=>i%2===0).slice(0,18);
 let cases=0,reachable=0,blocked=0;
 const check=()=>townGrid.run(()=>{
   for(const a of sample)for(const b of sample){
     const wanted=old(a,b),now=ranchStreetRoute124Safe75(a,b);
     if(wanted!==now)throw Error(JSON.stringify({a:a.id,b:b.id,wanted,now}));
     cases++;
     if(now)reachable++;else blocked++;
   }
 },[]);
 check();
 const oldLayout=[state.bridges,state.paths,state.removedDefaultPaths];
 state.bridges=[];try{
   check();
   state.paths=[];state.removedDefaultPaths=Array.from(DEFAULT_PATH_KEYS);
   check();
 }finally{[state.bridges,state.paths,state.removedDefaultPaths]=oldLayout;}
 if(!(reachable&&blocked))throw Error('missing positive or negative controls');
 return {cases,reachable,blocked,ms:performance.now()-start};
};
"""
with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
 raw=web.read_text();k='claimSave12556();\nconst didLoad=load();'
 assert raw.count(k)==1
 test=Path(d)/'game.html';test.write_text(raw.replace(k,hook+'\n'+k))
 b=pw.chromium.launch(executable_path=sys.argv[4],args=['--no-sandbox','--disable-dev-shm-usage'])
 for file,mob in [(test,False),(launcher,True)]:
  c=b.new_context(**(pw.devices['iPhone 12 Pro'] if mob else {}),offline=True)
  c.add_init_script('localStorage.setItem("monster_biyori_guarded_save_v1",'+json.dumps(json.dumps(f))+')')
  p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
  p.goto(file.resolve().as_uri(),wait_until='load',timeout=90000)
  p.wait_for_function("document.title.includes('1.26.53') && document.querySelector('#ranchName')?.textContent.trim().length>0",timeout=90000)
  if not mob:
   p.wait_for_function('Boolean(window.qaRoute12653)',timeout=90000)
   print('Route equivalence:',p.evaluate('()=>qaRoute12653()'),flush=True)
  else:
   p.wait_for_timeout(1500)
   assert p.locator('#game').is_visible()
   if p.locator('dialog.facility-celebration91:visible').count():p.keyboard.press('Escape')
   p.locator('[data-mobile-dock12521="build"]').tap()
   assert p.locator('#mobileMenu12521').is_visible()
   print('Offline launcher with the busy old save: boot and build menu OK',flush=True)
  assert not errs,errs
  c.close()
 b.close()
