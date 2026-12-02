const {chromium,devices}=require('playwright');
const assert=require('node:assert/strict'), fs=require('node:fs'),http=require('node:http');
const src=fs.readFileSync(process.argv[2]||'candidate.html','utf8'),key='if(document.hidden)backgroundVisibility12651();';
assert.equal(src.split(key).length,2);
const sourceForEdition=src;
const hook=(sourceForEdition.includes('const s_$43=ma,') ? `window.CLEARQA={
 init(coins=1000, protection=false){
  document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  stopTerrainEditing();Se.starterGuide='done';renderStarterGuide();stopWalkCamera();
  Se.buildings=[];Se.monsters=[];Se.staff=[];Se.guests=[];
  Se.bridges=[];Se.paths=protection?['3,13']:[];Se.ponds=[];
  Se.clearedPonds=[...ca];Se.removedDefaultPaths=[...la];
  Se.stoneTiles={};Se.clearedScenery=[];Se.zones=ve.map((_,i)=>i);
  Se.coins=coins;Se.villageXp=0;Se.economy.expense=0;Se.villageLv=4;
  Qc=null;Le='build';_='terrain';
  Be=1.75;Ge=4.5-U/(2*Be);Ce=12.5-V/(2*Be);
  renderUI(true);drawWorld(performance.now());
 },
 coords(x,y){
  const p=projectGround(x+.5,y+.5),r=D.getBoundingClientRect(),o=mapScreenOrigin();
  return {x:r.left+(o.x+p.x*Be)*r.width/(U*P),y:r.top+(o.y+p.y*Be)*r.height/(V*P)};
 },
 status(){
  drawWorld(performance.now());
  const s=$('terrainRowStatus12527');
  return {coins:Se.coins,xp:Se.villageXp,expense:Se.economy.expense,cleared:Se.clearedScenery.slice().sort(),
  undo:Qc?.label||null,cur:!!Ee,drag:pa,preview:s.hidden?null:s.textContent};
 },
 saveFailure(on){
  if(on){window.previousClearTestSave=save;save=()=>false;}else save=window.previousClearTestSave;
 },
 stand(x,y){
  Se.monsters=[makeMonster(100,0,x,y)];
 },
 leave(){Se.monsters=[];},
 plan(...xy){return sceneryClearPlan12661({x:xy[0],y:xy[1]},{x:xy[2],y:xy[3]});},
 zones(){Se.zones=Se.zones.filter(z=>z!==zoneId(5,11));},
};` : `window.CLEARQA={
 init(coins=1000, protection=false){
  document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  stopTerrainEditing();state.starterGuide='done';renderStarterGuide();stopWalkCamera();
  state.buildings=[];state.monsters=[];state.staff=[];state.guests=[];
  state.bridges=[];state.paths=protection?['3,13']:[];state.ponds=[];
  state.clearedPonds=[...DEFAULT_POND_KEYS];state.removedDefaultPaths=[...DEFAULT_PATH_KEYS];
  state.stoneTiles={};state.clearedScenery=[];state.zones=ZONES.map((_,i)=>i);
  state.coins=coins;state.villageXp=0;state.economy.expense=0;state.villageLv=4;
  mapUndo1258=null;tab='build';facilityRole='terrain';
  zoom=1.75;cameraX=4.5-VW/(2*zoom);cameraY=12.5-VH/(2*zoom);
  renderUI(true);drawWorld(performance.now());
 },
 coords(x,y){
  const p=projectGround(x+.5,y+.5),r=canvas.getBoundingClientRect(),o=mapScreenOrigin();
  return {x:r.left+(o.x+p.x*zoom)*r.width/(VW*T),y:r.top+(o.y+p.y*zoom)*r.height/(VH*T)};
 },
 status(){
  drawWorld(performance.now());
  const s=$('terrainRowStatus12527');
  return {coins:state.coins,xp:state.villageXp,expense:state.economy.expense,cleared:state.clearedScenery.slice().sort(),
  undo:mapUndo1258?.label||null,cur:!!clearMode,drag:terrainDragging,preview:s.hidden?null:s.textContent};
 },
 saveFailure(on){
  if(on){window.previousClearTestSave=save;save=()=>false;}else save=window.previousClearTestSave;
 },
 stand(x,y){
  state.monsters=[makeMonster(100,0,x,y)];
 },
 leave(){state.monsters=[];},
 plan(...xy){return sceneryClearPlan12661({x:xy[0],y:xy[1]},{x:xy[2],y:xy[3]});},
 zones(){state.zones=state.zones.filter(z=>z!==zoneId(5,11));},
};`);
const html=src.replaceAll('requestAnimationFrame(animate)','0').replace(key,hook+key);
(async()=>{
 const srv=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(html)});
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const b=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 const url='http://127.0.0.1:'+srv.address().port;
 const create=async opts=>{const page=await b.newPage(opts), errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(url,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>window.CLEARQA);return [page,errors];};
 const [p,errors]=await create({viewport:{width:1366,height:900}});
 const mode=page=>page.locator('[data-v16-action=terrainClear]').click();
 const undo=page=>page.locator('#mapTerrainUndo12658').click();
 const data=page=>page.evaluate(()=>CLEARQA.status());
 const pos=(page,x,y)=>page.evaluate(([x,y])=>CLEARQA.coords(x,y),[x,y]);
 const setup=async(page,coins=1000,protect=false)=>{
  await page.evaluate(([c,k])=>CLEARQA.init(c,k),[coins,protect]);const dock=page.locator('[data-mobile-dock12521=build]');
  if(await dock.isVisible()){
   await dock.click();
   await page.locator('[data-facility-role=terrain]').click();
  }
  await mode(page);await page.locator('canvas#game').scrollIntoViewIfNeeded();
 };
 const drag=async(page,start,end,preview)=>{
  const a=await pos(page,...start),z=await pos(page,...end);
  await page.mouse.move(a.x,a.y);await page.mouse.down();await page.mouse.move(z.x,z.y,{steps:7});
  if(preview)await preview();
  await page.mouse.up();
 };
 const rectangle=[[2,11],[6,13]];
 await setup(p);
 await drag(p,...rectangle,async()=>{
   const t=await data(p);assert.deepEqual(t.cleared,[]);assert.match(t.preview,/木 2本・石 2個.*110G.*離すと確定/);assert.equal(t.coins,1000);
 });
 let t=await data(p);
 assert.deepEqual(t.cleared,['2,11','3,13','5,11','6,13']);assert.equal(t.coins,890);assert.equal(t.expense,110);assert.ok(Math.abs(t.xp-7.8)<1e-8);assert.equal(t.cur,true);
 await p.evaluate(()=>CLEARQA.stand(2,11));await undo(p);assert.deepEqual((await data(p)).cleared,t.cleared);
 await p.evaluate(()=>CLEARQA.leave());await undo(p);t=await data(p);
 assert.deepEqual(t.cleared,[]);assert.equal(t.coins,1000);assert.equal(t.expense,0);assert.equal(t.xp,0);
 console.log('desktop drag: preview without charge, four objects, original cost and XP, conditional atomic undo');

 await setup(p,100);await drag(p,...rectangle);assert.deepEqual((await data(p)).cleared,[]);assert.equal((await data(p)).coins,100);
 await setup(p,1000,true);await drag(p,...rectangle.toReversed());t=await data(p);
 assert.deepEqual(t.cleared,['2,11','5,11','6,13']);assert.equal(t.coins,925);
 await p.evaluate(()=>CLEARQA.zones());
 assert.deepEqual((await p.evaluate(()=>CLEARQA.plan(2,11,6,13))).cells,[]);
 console.log('insufficient funds, reverse drag, road and locked terrain protection');

 await setup(p);
 const point=await pos(p,2,11);
 p.once('dialog',d=>d.dismiss());await p.mouse.click(point.x,point.y);assert.deepEqual((await data(p)).cleared,[]);
 p.once('dialog',d=>d.accept());await p.mouse.click(point.x,point.y);t=await data(p);assert.deepEqual(t.cleared,['2,11']);assert.equal(t.coins,965);
 await drag(p,[4,11],[6,13]);assert.deepEqual((await data(p)).cleared,['2,11','5,11','6,13']);
 await undo(p);assert.deepEqual((await data(p)).cleared,['2,11']);await undo(p);assert.deepEqual((await data(p)).cleared,[]);
 console.log('single click unchanged, cancel confirmation, two free undo actions');

 await setup(p);await p.evaluate(()=>CLEARQA.saveFailure(true));await drag(p,...rectangle);t=await data(p);
 assert.deepEqual([t.coins,t.expense,t.xp,t.undo,t.cleared],[1000,0,0,null,[]]);
 await p.evaluate(()=>CLEARQA.saveFailure(false));await drag(p,...rectangle);
 await p.evaluate(()=>CLEARQA.saveFailure(true));await undo(p);t=await data(p);assert.equal(t.cleared.length,4);assert.equal(t.coins,890);
 await p.evaluate(()=>CLEARQA.saveFailure(false));await undo(p);assert.deepEqual((await data(p)).cleared,[]);
 const a=await pos(p,2,11);await p.mouse.move(a.x,a.y);await p.mouse.down();await p.mouse.move(0,0);await p.mouse.up();assert.equal((await data(p)).drag,false);assert.deepEqual((await data(p)).cleared,[]);
 await p.locator('#mapTerrainCancel12657').click();assert.equal((await data(p)).cur,false);
 await p.locator('[data-v16-action=terrain][data-id=road]').click();
 await drag(p,[3,11],[4,11]);
 assert.match((await data(p)).undo,/道の設置/);await undo(p);assert.equal((await data(p)).undo,null);
 console.log('save failures roll back both ways; escape off canvas cancels; road row and undo unaffected');
 assert.deepEqual(errors,[]);

 const [m,me]=await create(devices['iPhone 12 Pro']);
 await setup(m);const cdp=await m.context().newCDPSession(m);
 const a1=await pos(m,2,11),z1=await pos(m,6,13);
 const touch=(type,touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints});
 await touch('touchStart',[a1]);await touch('touchMove',[z1]);assert.match((await data(m)).preview,/110G/);
 await touch('touchEnd',[]);assert.equal((await data(m)).cleared.length,4);
 await undo(m);assert.equal((await data(m)).cleared.length,0);
 await touch('touchStart',[{...a1,id:0}]);await touch('touchMove',[{...z1,id:0}]);
 await touch('touchStart',[{...z1,id:0},{...a1,id:1}]);await touch('touchEnd',[]);
 assert.equal((await data(m)).cleared.length,0);
 console.log('iPhone-sized touch drag, undo and second-finger cancellation');
 assert.deepEqual(me,[]);
 }finally{await b.close();srv.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
