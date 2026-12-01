const {chromium,devices}=require('playwright');
const assert=require('node:assert/strict'),path=require('path');
(async()=>{
const browser=await chromium.launch({executablePath:path.resolve('chrome-headless-shell-linux64/chrome-headless-shell'),args:['--no-sandbox','--disable-dev-shm-usage']});
const base=process.env.TEST_URL||'http://127.0.0.1:8017/qa.html';
async function init(opts){
 const ctx=await browser.newContext(opts),p=await ctx.newPage(),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(base,{waitUntil:'domcontentloaded',timeout:55000});
 await p.waitForFunction(()=>window.terrainQA,null,{timeout:55000});
 await p.evaluate(()=>terrainQA.configure());
 return {p,ctx,errors};
}
const center=(p,x,y)=>p.evaluate(([x,y])=>terrainQA.center(x,y),[x,y]);
const get=(p,x,y)=>p.evaluate(([x,y])=>terrainQA.read(x,y),[x,y]);
const point=(p,x,y)=>p.evaluate(([x,y])=>terrainQA.tile(x,y),[x,y]);
const state=p=>p.evaluate(()=>terrainQA.mode());
const tool=(p,id)=>p.locator(`#terrainTools12612 [data-v16-action="terrain"][data-id="${id}"]`);
const bar=p=>p.locator('#mapTerrainMode12657');
const cancel=p=>bar(p).getByRole('button',{name:'地形の編集を解除'});
const undo=p=>p.locator('#mapTerrainUndo12658');
async function drag(p,x,y,end,y2=y){
 const a=await point(p,x,y),b=await point(p,end,y2);
 await p.mouse.move(a.x,a.y);await p.mouse.down();await p.mouse.move(b.x,b.y,{steps:5});await p.mouse.up();
}
try{
 const {p,ctx,errors}=await init({viewport:{width:1512,height:940}});
 assert.equal(await p.locator('.camera-toolbar #clearButton').count(),0);
 assert.ok(await p.locator('#terrainTools12612 [aria-label="消す"] #terrainClear12657').isVisible());
 await tool(p,'road').click();
 for(let y=5;y<=6;y++){
   await drag(p,10,y,13);
   for(let x=10;x<=13;x++)assert.equal((await get(p,x,y)).path,true,`road ${x},${y}`);
   assert.equal((await state(p)).terrain,'road');
 }
 assert.equal((await state(p)).bar,'道を置くモード中');
 await p.locator('[data-facility-role="decor"]').click();
 assert.equal((await state(p)).terrain,'road');
 await p.locator('[data-facility-role="terrain"]').click();
 await cancel(p).click();
 assert.ok((await state(p)).hidden);
 await drag(p,10,7,12);
 assert.equal((await get(p,10,7)).path,false);
 for(const [i,mode] of ['stone','brick','white'].entries()){
  await tool(p,mode).click();
  const y=7+i;
  await drag(p,10,y,11);await drag(p,13,y,14);
  for(const x of [10,11,13,14])assert.ok((await get(p,x,y)).paving,mode+` ${x},${y}`);
  assert.equal((await state(p)).terrain,mode);
 }
 await tool(p,'pond').click();
 await drag(p,11,10,13);await drag(p,11,11,13);
 assert.equal((await get(p,12,10)).pond,true);assert.equal((await get(p,12,11)).pond,true);
 assert.equal((await state(p)).terrain,'pond');
 await tool(p,'pondErase').click();
 await drag(p,11,10,13);await drag(p,11,11,13);
 assert.equal((await get(p,12,10)).pond,false);assert.equal((await get(p,12,11)).pond,false);
 assert.equal((await state(p)).terrain,'pondErase');
 await tool(p,'roadErase').click();
 await drag(p,10,5,13);await drag(p,10,6,13);
 assert.equal((await get(p,10,5)).path,false);assert.equal((await get(p,10,6)).path,false);
 assert.equal((await state(p)).terrain,'roadErase');
 const sc=await p.evaluate(()=>terrainQA.clearFixture());
 p.on('dialog',d=>d.accept());
 await p.locator('#terrainClear12657').click();
 assert.ok((await state(p)).clear);
 for(const xy of [sc.tree,sc.stone]){
   assert.ok(xy);
   await center(p,xy[0]+.5,xy[1]+.5);const q=await point(p,...xy);await p.mouse.click(q.x,q.y);
   assert.equal((await get(p,...xy)).scenery,null);
   assert.ok((await state(p)).clear);
 }
 await cancel(p).click();assert.ok((await state(p)).hidden);
 await tool(p,'road').click();await p.keyboard.press('Escape');assert.ok((await state(p)).hidden);
 // Three successful rows retain only the two newest. One click restores a whole row.
 await p.evaluate(()=>terrainQA.configure());
 await tool(p,'road').click();
 for(const y of [5,7,9])await drag(p,10,y,13);
 assert.equal((await state(p)).count,2);
 await undo(p).click();
 for(let x=10;x<=13;x++)assert.equal((await get(p,x,9)).path,false);
 assert.equal((await state(p)).terrain,'road');
 await cancel(p).click();
 assert.ok(await undo(p).isVisible());
 await undo(p).click();
 for(let x=10;x<=13;x++){assert.equal((await get(p,x,7)).path,false);assert.equal((await get(p,x,5)).path,true);}
 assert.equal((await state(p)).count,0);
 // Paving undo refunds its actual charge and restores the pre-existing road.
 const pave0=await get(p,10,5);await tool(p,'brick').click();await drag(p,10,5,12);
 assert.equal((await get(p,10,5)).coins,pave0.coins-1500);
 await undo(p).click();
 const pave1=await get(p,10,5);
 assert.equal(pave1.coins,pave0.coins);assert.equal(pave1.paving,undefined);assert.equal(pave1.path,true);
 // Mixed clearing: safe protection and exact refund, including XP.
 await p.evaluate(()=>terrainQA.configure());
 const [tree,stone]=await p.evaluate(()=>{const x=terrainQA.clearFixture();return [x.tree,x.stone]});
 const initial=await get(p,...tree);await p.locator('#terrainClear12657').click();
 for(const xy of [tree,stone]){await center(p,xy[0]+.5,xy[1]+.5);const q=await point(p,...xy);await p.mouse.click(q.x,q.y);}
 assert.equal((await get(p,...tree)).coins,initial.coins-55);assert.equal((await state(p)).count,2);
 await p.evaluate(q=>terrainQA.block(q[0],q[1],true),stone);
 await undo(p).click();
 let blocked=await get(p,...stone);
 assert.equal(blocked.scenery,null);assert.ok(blocked.building);assert.equal(blocked.coins,initial.coins-55);
 assert.equal((await state(p)).count,2);
 await p.evaluate(q=>terrainQA.block(q[0],q[1],false),stone);
 await undo(p).click();assert.equal((await get(p,...stone)).scenery,'stone');
 await undo(p).click();const restored=await get(p,...tree);
 assert.equal(restored.scenery,'tree');assert.equal(restored.coins,initial.coins);
 assert.equal(restored.expense,initial.expense);assert.ok(Math.abs(restored.xp-initial.xp)<1e-8);
 // Keep the prior placement inverse after undoing removal of the same bridge.
 await p.evaluate(()=>terrainQA.configure());
 await tool(p,'pond').click();await drag(p,12,8,12);
 await tool(p,'plankBridge').click();await drag(p,12,8,12);
 assert.equal((await get(p,12,8)).bridge,'plankBridge');
 await tool(p,'bridgeErase').click();await drag(p,12,8,12);
 assert.equal((await get(p,12,8)).bridge,undefined);
 await undo(p).click();assert.equal((await get(p,12,8)).bridge,'plankBridge');
 await undo(p).click();assert.equal((await get(p,12,8)).bridge,undefined);
 console.log('Undo: 2-action limit, whole rows, after cancel, tile refund, obstacle restoration and occupied-site safety pass');
 assert.deepEqual(errors,[]);
 console.log('Desktop: double rows for all seven terrain modes, switching, two confirmed clearings, cancel and Escape pass');
 await ctx.close();

 const mobile=await init(devices['iPhone 12 Pro']);
 const phone=mobile.p;
 await phone.locator('#terrainClear12657').tap();
 assert.ok((await state(phone)).clear);
 assert.ok(await bar(phone).isVisible());
 await phone.waitForFunction(()=>{
   const bar=document.querySelector('#mapTerrainCancel12657').getBoundingClientRect();
   const dock=document.querySelector('#mobileDock12521').getBoundingClientRect();
   return bar.top>=0&&bar.bottom<=dock.top;
 },null,{timeout:4000});
 await cancel(phone).tap();
 assert.ok((await state(phone)).hidden);
 await phone.evaluate(()=>terrainQA.openMenu());
 await tool(phone,'road').tap();
 assert.equal((await state(phone)).terrain,'road');
 await phone.waitForTimeout(450);
 await center(phone,13,8);

 const cdp=await mobile.ctx.newCDPSession(phone);
 for(const y of [7,8]){
   const a=await point(phone,11,y),b=await point(phone,14,y);
   await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[a]});
   for(let i=1;i<=4;i++)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:a.x+(b.x-a.x)*i/4,y:a.y+(b.y-a.y)*i/4}]});
   await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
   for(let x=11;x<=14;x++)assert.equal((await get(phone,x,y)).path,true,`tap ${x},${y}`);
   assert.equal((await state(phone)).terrain,'road');
 }
 await phone.waitForFunction(()=>document.querySelector('.toast-area')?.children.length===0,null,{timeout:9000});
 assert.equal((await state(phone)).count,2);
 await phone.screenshot({path:'delivery/地形Undo_スマホ確認.png'});
 await undo(phone).tap();
 assert.equal((await state(phone)).count,1);
 assert.equal((await get(phone,11,8)).path,false);
 assert.equal((await get(phone,11,7)).path,true);
 await phone.evaluate(()=>terrainQA.openMenu());
 await phone.evaluate(()=>{const drawer=document.getElementById('mobileMenu12521');drawer.scrollTop=drawer.scrollHeight;});
 await phone.waitForTimeout(200);
 await phone.locator('#mobileMenu12521').screenshot({path:'delivery/地形メニュー_整地.png'});
 await phone.locator('[data-mobile-dock12521="map"]').tap();
 await cancel(phone).tap();
 assert.ok((await state(phone)).hidden);
 assert.deepEqual(mobile.errors,[]);
 console.log('Mobile: clear tool from Terrain and inline cancel, consecutive road placement without returning to the menu pass');
 await mobile.ctx.close();
}finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
