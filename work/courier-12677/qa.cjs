const fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const ids=['roundFlowerBlockWhite','travelerRestPlaza','spiritChime','pickingBaskets','roundFlowerBlockBlue'];
const marker='function celebrateFacilities91(';
function instrument(s){
 const m=s.match(/if \(([A-Za-z$_][\w$]*) !== ranch \|\| !maySave12556\(\)\) return false;/);assert(m);
 return s.replace(marker,`window.courierFixture=(types)=>{const ranch=${m[1]};ranch.worldTreeLevel=ranch.villageLv=30;ranch.buildingUpdateDelivery={known:updateCatalogEntries(),pending:types};celebrateFacilities91(30,{ranch,types:[types[0],types[4],types[1],types[2],types[3]]});};window.pendingCourier=()=>${m[1]}.buildingUpdateDelivery.pending;`+marker);
}
(async()=>{
 const inputs={'before':instrument(fs.readFileSync('web.html','utf8')),'web':instrument(fs.readFileSync('out/web.html','utf8'))};
 const server=http.createServer((req,res)=>{
   const name=req.url.slice(1);
   if(inputs[name]){res.setHeader('Content-Type','text/html; charset=utf-8');res.end(inputs[name]);}
   else if(['game.html','town-unlocks-1.26.77.js'].includes(name)){res.setHeader('Content-Type',name.endsWith('.js')?'text/javascript':'text/html; charset=utf-8');fs.createReadStream(path.join('out',name)).pipe(res);}
   else {res.statusCode=404;res.end();}
 }).listen(0,'127.0.0.1');
 await new Promise(r=>server.on('listening',r));const url='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:'./chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
 async function test(kind,viewport,touch,reduce){
  const c=await browser.newContext({viewport,hasTouch:touch,isMobile:touch,reducedMotion:reduce?'reduce':'no-preference'});
  const p=await c.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
  if(kind==='game.html')await p.addInitScript(({source})=>{
    const native=Document.prototype.write;
    Document.prototype.write=function(...args){return native.call(this,...args.map(s=>s.includes('function celebrateFacilities91(')?new Function('s','return ('+source+')(s)')(s):s));};
  },{source:instrument.toString().replace('assert(m);','if(!m)throw Error("missing state");').replace('+marker',"+'function celebrateFacilities91('").replace('replace(marker,',"replace('function celebrateFacilities91(',")});
  await p.goto(url+'/'+kind,{waitUntil:'domcontentloaded',timeout:45000});await p.waitForFunction(()=>window.courierFixture,{},{timeout:45000});
  await p.evaluate(ids=>window.courierFixture(ids),ids);
  const dialog=p.locator('dialog.update-delivery[open]'),btn=dialog.locator('footer button');await btn.waitFor();
  const measure=async()=>await btn.boundingBox();
  const title=async()=>await dialog.locator('header').textContent();
  const desc=dialog.locator('.description91');
  const click=async(x,y)=>touch?await p.touchscreen.tap(x,y):await p.mouse.click(x,y);
  const rects=[await measure()];const intro=await title();
  await btn.click();await p.waitForFunction(()=>document.querySelector('dialog.update-delivery footer span')?.textContent==='1 / 5');
  rects.push(await measure());
  const b=rects[1],x=b.x+b.width-8,y=b.y+b.height/2;
  const names=[await title()];
  if(kind==='before'){
    for(let i=2;i<=5;i++){await p.waitForTimeout(700);await btn.click();rects.push(await measure());names.push(await title());}
    const shift=Math.max(...rects.slice(1).map(r=>r.y))-Math.min(...rects.slice(1).map(r=>r.y));
    assert(shift>=5,'baseline should reproduce button shift');
    console.log('baseline',viewport,shift,names);await c.close();return;
  }
  const height=await dialog.evaluate(e=>({h:e.getBoundingClientRect().height,max:e.clientHeight,scroll:e.scrollHeight}));
  const d=await desc.evaluate(e=>{const text=e.textContent;e.textContent=text.repeat(32);e.scrollTop=e.scrollHeight;return {scrolled:e.scrollTop,view:e.clientHeight};});
  assert(d.scrolled>0&&d.view>12,JSON.stringify(d));
  await click(x,y); assert.equal(await dialog.locator('footer span').textContent(),'1 / 5','premature click skips');
  for(let i=2;i<=5;i++){
    await p.waitForTimeout(reduce?310:710);await click(x,y);
    await p.waitForFunction(v=>document.querySelector('dialog.update-delivery footer span')?.textContent===v,i+' / 5',{timeout:3000});
    rects.push(await measure());names.push(await title());
    assert.equal(await desc.evaluate(e=>e.scrollTop),0);
  }
  for(const b of rects)for(const k of ['x','y','width','height'])assert(Math.abs(b[k]-rects[0][k])<.75,`${kind} ${JSON.stringify(viewport)} ${k} ${JSON.stringify(rects)}`);
  assert.equal(await btn.textContent(),'受け取る');
  assert.deepEqual(await p.evaluate(()=>window.pendingCourier()),[ids[3]]);
  await p.waitForTimeout(reduce?310:710);await click(x,y);await dialog.waitFor({state:'hidden'});
  assert.deepEqual(await p.evaluate(()=>window.pendingCourier()),[]);
  if(!touch){await p.reload({waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.pendingCourier);assert.deepEqual(await p.evaluate(()=>window.pendingCourier()),[]);}
  assert.deepEqual(errors,[]);
  console.log('PASS',kind,viewport,reduce,height,intro,names);await c.close();
 }
 try {
  await test('before',{width:320,height:700},true,false);
  await Promise.all(['web','game.html'].flatMap(k=>[
    [{width:1280,height:800},false,false],[{width:390,height:844},true,false],[{width:320,height:480},true,true],[{width:667,height:375},true,true]
   ].map(([v,t,r])=>test(k,v,t,r))));
 } finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exit(1);});
