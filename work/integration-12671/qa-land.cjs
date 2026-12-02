const { chromium, devices }=require('playwright');
const assert=require('node:assert/strict'), fs=require('node:fs'),p=require('node:path');
const {pathToFileURL}=require('node:url');
const dir=p.resolve(process.argv[2]||'combined-preview');
const fixture=async(name,context)=>{
 const compact=name==='compact';
 const input=fs.readFileSync(p.join(dir,compact?'compact-test-only.html':'web.html'),'utf8');
 const state=compact?'Se':'state', plots=compact?'ve':'ZONES', canvas=compact?'D':'canvas', key=compact?'F':'SAVE_KEY';
 const hook=`
 window.landTest={
  rows:()=>${plots}.map((z,id)=>({id,x:z.x,y:z.y,lv:zoneRequiredLevel(id),needed:zoneRequiredStage12669(id),label:zoneStageLabel12669(id),price:zonePrice(id)})),
  get:()=>({stage:${state}.adventure.stage,zones:[...${state}.zones],gold:${state}.coins}),
  set:(lv,stage,gold,zones)=>{Object.assign(${state},{villageLv:lv,coins:gold,zones:[...zones],starterGuide:'done',speed:0});${state}.adventure.stage=stage;${state}.adventure.clears=9000},
  issue:zonePurchaseIssue,openable:zoneOpenable,buy:unlockZone,save:()=>save(true),
  aim:id=>{const z=${plots}[id];guideCameraSet82((z.x+.5)*${compact?"G":"ZONE_W"},(z.y+.5)*${compact?"C":"ZONE_H"},1);
   const r=${canvas}.getBoundingClientRect(); const x=r.left+r.width/2, y=r.top+r.height/2;
   const pt=canvasCell({clientX:x,clientY:y});return {x,y,id:zoneId(pt.x,pt.y)};},
  readSave:()=>JSON.parse(localStorage.getItem(${key}))
 };`;
 if(compact){
  await context.addInitScript(({hook})=>{
   const write=Document.prototype.write;
   Document.prototype.write=function(...args){
    if(args.length===1&&typeof args[0]==='string'){
     const at=args[0].lastIndexOf('})();</script>');
     if(at>0&&args[0].includes('function zoneRequiredStage12669')) args[0]=args[0].slice(0,at)+';'+hook+args[0].slice(at);
    }
    return write.apply(this,args);
   };
  },{hook});
  return pathToFileURL(p.join(dir,'game.html')).href;
 }
 const at=input.lastIndexOf('})();</script>')>=0 && compact?input.lastIndexOf('})();</script>'):input.lastIndexOf('})();\n</script>');
 assert(at>0);
 const filename=p.join(dir,'qa-'+name+'.html');fs.writeFileSync(filename,input.slice(0,at)+';'+hook+input.slice(at));return pathToFileURL(filename).href;
};
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME||'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox']});
try{
 for(const name of ['web','compact']){
  const errors=[];
  const context=await browser.newContext(name==='compact'?devices['iPhone 12 Pro']:{viewport:{width:1500,height:920}});
  const page=await context.newPage();page.on('pageerror',e=>{errors.push(e.message);console.error(name,e.message)});
  let confirmCalls=[];
  page.on('dialog',async d=>{assert.equal(d.type(),'confirm');confirmCalls.push(d.message());await d.accept();});
  const url=await fixture(name,context);
  await page.goto(url,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.landTest);
  await page.locator('#ranchGuideDialog [data-guide-stop]').click();
  const rows=await page.evaluate(()=>landTest.rows());
  const expected=[0,0,0,0,5,5,5,5,15,15,15,15,25,25,25,25,35,35,35,50,50];
  const home=[0,1,4,5]; let cases=0;
  for(const row of rows){
   const neighbors=rows.filter(r=>Math.abs(r.x-row.x)+Math.abs(r.y-row.y)===1).map(r=>r.id);
   const v=await page.evaluate(({r,base})=>{
    landTest.set(r.lv,Math.max(1,r.needed),600000,base);
    const before=landTest.issue(r.id), openBefore=landTest.openable(r.id), old=landTest.get();
    if(r.needed)landTest.buy(r.id);
    const unchanged=JSON.stringify(old)===JSON.stringify(landTest.get());
    landTest.set(r.lv,r.needed+1,600000,base);
    const after=landTest.issue(r.id), openAfter=landTest.openable(r.id);
    landTest.set(r.lv,r.needed+1,0,base);const money=landTest.issue(r.id);
    landTest.set(Math.max(0,r.lv-1),r.needed+1,600000,base);const level=landTest.issue(r.id);
    landTest.set(r.lv,r.needed+1,600000,[]);const remote=landTest.issue(r.id);
    landTest.set(r.lv,1,600000,[r.id]);const owned=landTest.issue(r.id);
    return {before,openBefore,unchanged,after,openAfter,money,level,remote,owned};
   },{r:row,base:neighbors});
   assert.equal(row.needed,expected[row.lv]);assert.equal(v.openBefore,!row.needed);
   assert.equal(v.before,row.needed?'この区画は「'+row.label+'」で開拓できるよ。':'');
   assert(v.unchanged);assert.equal(v.after,'');assert(v.openAfter);
   assert.match(v.money,/G必要/);assert.match(v.level,/世界樹Lv/);assert.match(v.remote,/上下左右/);assert.match(v.owned,/解放済み/);
   cases++;
  }
  const early=rows.find(r=>r.lv===4&&home.some(id=>Math.abs(rows[id].x-r.x)+Math.abs(rows[id].y-r.y)===1));
  const late=rows.find(r=>r.lv===20);
  assert(early&&late);
  const labelExpected=['冒険 1-5 クリア','冒険 10-5 クリア'];
  for(const [idx,gated] of [early,late].entries()){
   assert.equal(gated.label,labelExpected[idx]);
   const adjacent=rows.find(r=>Math.abs(r.x-gated.x)+Math.abs(r.y-gated.y)===1).id;
   const base=idx?[...new Set([...home,adjacent])]:home;
   // Observe real canvas sign text rendered for the mapped plot.
   await page.evaluate(({r,base})=>{
    landTest.set(r.lv,r.needed,500000,base);
    const fill=CanvasRenderingContext2D.prototype.fillText;
    window.plotSigns=[];
    CanvasRenderingContext2D.prototype.fillText=function(t,...args){
      if(/^冒険 .+ クリア$/.test(t)&&!plotSigns.includes(t))plotSigns.push(t);
      return fill.call(this,t,...args);
    };
   },{base,r:gated});
   const point=await page.evaluate(id=>landTest.aim(id),gated.id);
   assert.equal(point.id,gated.id);
   await page.waitForFunction(label=>plotSigns.includes(label),gated.label);
   if(name==='web')await page.mouse.click(point.x,point.y);else await page.touchscreen.tap(point.x,point.y);
   await page.locator('#toasts').getByText('この区画は「'+gated.label+'」で開拓できるよ。',{exact:true}).last().waitFor();
   assert.equal(confirmCalls.length,idx);
   await page.evaluate(({r,base})=>landTest.set(r.lv,r.needed+1,500000,base),{base,r:gated});
   const p2=await page.evaluate(id=>landTest.aim(id),gated.id);
   if(name==='web')await page.mouse.click(p2.x,p2.y);else await page.touchscreen.tap(p2.x,p2.y);
   await page.waitForFunction(id=>landTest.get().zones.includes(id),gated.id);
   assert.equal(confirmCalls.length,idx+1);assert(confirmCalls[idx].includes(gated.label));
   const result=await page.evaluate(()=>landTest.get());
   assert.equal(result.gold,500000-gated.price);
  }
  // A save that already owns the late plot must keep it even below the new adventure gate.
  await page.evaluate(({id,h})=>{landTest.set(20,1,412345,[...h,id]);landTest.save();},{id:late.id,h:home});
  await page.reload({waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.landTest);
  const legacy=await page.evaluate(()=>landTest.get());
  assert(legacy.zones.includes(late.id));assert.equal(legacy.stage,1);assert.equal(legacy.gold,412345);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({name,cases,signAndMapChecks:["1-5","10-5"],existingSaveKept:true,errors}));
  await context.close();
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
