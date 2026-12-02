const assert=require('node:assert/strict');
const {chromium,devices}=require('playwright');
const fs=require('fs'),http=require('http');
const baseline=process.argv[2]==='baseline';
const source=fs.readFileSync(baseline?'../ranch-visible/base.html':(process.argv[2]||'candidate.html'),'utf8');
const key='if(document.hidden)backgroundVisibility12651();';
const hook=`window.FacilityQA={
 open(){document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  ${source.includes('const s_$43=ma,')?'Se':'state'}.starterGuide='done';renderStarterGuide();
  const level=Array.from({length:30},(_,i)=>i+1).find(level=>treeUnlockGroups91(level).flatMap(group=>group.types).length===5);
  if(!level)throw new Error('Missing real five-item tier');
  celebrateFacilities91(level);
  return {level,names:treeUnlockGroups91(level).flatMap(group=>group.types).map(type=>${source.includes('const s_$43=ma,')?'Q':'B'}[type].name)};
 }
};`;
assert(source.includes(key));
const html=source.replace(key,hook+key);
(async()=>{
 const server=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(html)});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{for(const [device,opts] of [['phone',devices['iPhone 12 Pro']],['desktop',{viewport:{width:1366,height:820}}],['reduced',{viewport:{width:1366,height:820},reducedMotion:'reduce'}]]){
  const c=await browser.newContext(opts),p=await c.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  await p.goto('http://127.0.0.1:'+server.address().port,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.FacilityQA);
  const {level,names}=await p.evaluate(()=>FacilityQA.open());
  const dialog=p.locator('dialog.facility-celebration91'),button=dialog.locator('button'),counter=dialog.locator('footer span');
  const keys=device==='desktop';
  const activate=()=>device==='phone'?button.tap():button.click();
  await activate();
  assert.equal(await counter.textContent(),'1 / 5');
  assert.equal(await dialog.locator('header').textContent(),names[0]+'を解放！');
  // Two input events before a new card is ready: this reproduced 1 → 3.
  await button.evaluate(button=>{button.click();button.click()});
  if(baseline){
   assert.equal(await counter.textContent(),'3 / 5');
   await button.evaluate(button=>{button.click();button.click()});
   assert.equal(await counter.textContent(),'5 / 5');
   console.log(device,'reproduced 1 → 3 → 5',level);
   await c.close();continue;
  }
  assert.equal(await counter.textContent(),'1 / 5');
  await p.waitForTimeout(1300);
  assert.equal(await counter.textContent(),'1 / 5','timers repaint artwork without moving card');
  if(keys){
   await button.focus();
   await p.keyboard.down('Enter'); // real focused-button activation
   assert.equal(await counter.textContent(),'2 / 5');
   await p.waitForTimeout(680);
   await p.keyboard.down('Enter'); // browser's repeat flag on held key
   assert.equal(await counter.textContent(),'2 / 5','held key must not skip next card');
   await p.keyboard.up('Enter');
  }
  for(let i=keys?2:1;i<5;i++){
   await p.waitForTimeout(device==='reduced'?290:690);
   if(i%2 && device==='phone'){
    // Real rapid iPhone-emulated taps. Only the first may advance.
    const box=await button.boundingBox(),x=box.x+box.width/2,y=box.y+box.height/2;
    await p.touchscreen.tap(x,y);
    await p.touchscreen.tap(x,y);
   }else await activate();
   assert.equal(await counter.textContent(),(i+1)+' / 5');
   assert.equal(await dialog.locator('header').textContent(),names[i]+'を解放！');
  }
  assert.equal(await button.textContent(),'受け取る');
  await p.waitForTimeout(device==='reduced'?290:690);
  await activate();
  await dialog.waitFor({state:'detached'});
  assert.deepEqual(errors,[]);
  console.log(device,'passed',level,names.join(' → '));
  await c.close();
 }}finally{await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)});
