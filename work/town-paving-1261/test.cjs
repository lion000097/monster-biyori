const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const [oldHTML,newHTML,outDir]=process.argv.slice(2);
if(!outDir)throw Error('Supply old browser HTML, new browser HTML and output folder.');
const hooks=fs.readFileSync(path.join(__dirname,'test-hooks.js'),'utf8');
const inject=html=>{
 const mark='if(didLoad&&maySave12556()&&localStorage.getItem(SAVE_KEY)===null)save(true);';
 if(html.split(mark).length!==2)throw Error('Missing test insertion');
 return html.replace(mark,()=>mark+'\n'+hooks);
};
async function run(){
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||chromium.executablePath(),headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const sources=[oldHTML,newHTML].map(n=>inject(fs.readFileSync(n,'utf8'))),errors=[];
 async function open(id,seed,mobile){
   const context=await browser.newContext({viewport:mobile?{width:390,height:844}:{width:1260,height:940},hasTouch:!!mobile,isMobile:!!mobile});
   const page=await context.newPage();page.on('pageerror',e=>errors.push(String(e)));
   await page.addInitScript(s=>{
     let n=82455168;Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);window.requestAnimationFrame=()=>0;window.confirm=()=>true;
     if(s&&!localStorage.getItem(s.key))localStorage.setItem(s.key,s.data);
   },seed);
   await page.route('http://test.biyori/**',route=>route.request().url().endsWith('game.html')?route.fulfill({contentType:'text/html;charset=utf-8',body:sources[id]}):route.fulfill({status:204}));
   await page.goto('http://test.biyori/game.html',{waitUntil:'domcontentloaded'});await ready(page);
   return {context,page};
 }
 async function ready(page){await page.waitForFunction(()=>window.paveQA!=null,null,{polling:80,timeout:45000})}
 const summary=[];
 async function place(page,mobile,mode,to,expect){
   const button=page.locator('[data-v16-action="terrain"][data-id="'+mode+'"]').first();
   if((await page.evaluate(()=>window.paveQA.selected()))!==mode){
     if(mobile && !await button.isVisible()){
       await page.locator('[data-mobile-dock12521="build"]').click();
     }
     await button.waitFor({state:'visible',timeout:5000});
     await button.click();
     await page.waitForFunction(m=>window.paveQA.selected()===m,mode,{polling:50,timeout:3000});
   }
   await page.locator('#game').scrollIntoViewIfNeeded();
   const pts=await page.evaluate(([first,last])=>{
    window.paveQA.center((first+last)/2+.5,2.5);
    return [window.paveQA.point(first,2),window.paveQA.point(last,2)];
   },to);
   const [a,b]=pts;
   if(mobile){
    const c=await page.context().newCDPSession(page);
    await c.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[a]});
    if(a.x!==b.x)await c.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[b]});
    const tip=await page.evaluate(()=>window.paveQA.update().tip);
    await c.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await c.detach();
    if(expect)assert.match(tip,new RegExp(expect),'touch '+mode+' '+tip);
   }else{
    await page.mouse.move(a.x,a.y);await page.mouse.down();await page.mouse.move(b.x,b.y,{steps:4});
    const tip=await page.evaluate(()=>window.paveQA.update().tip);await page.mouse.up();
    if(expect)assert.match(tip,new RegExp(expect),'mouse '+mode+' '+tip);
   }
   return page.evaluate(()=>window.paveQA.counts());
 }
 try{
   const before=await open(0,null,false);await before.page.evaluate(()=>window.paveQA.seed());
   const seed=await before.page.evaluate(()=>window.paveQA.getSave()),logic=await before.page.evaluate(()=>window.paveQA.layout());await before.context.close();
   for(const mobile of [false,true]){
     const {page,context}=await open(1,seed,mobile);
     assert.equal(await page.evaluate(()=>window.paveQA.loaded),true);
     assert.deepEqual(await page.evaluate(()=>window.paveQA.layout()),logic);
     const base=await page.evaluate(()=>window.paveQA.counts());assert.equal(base.stone['10,4'],true);
     await page.evaluate(()=>window.paveQA.wallet(1499));
     let z=await place(page,mobile,'brick',[12,14],'1500G.*お金が足りません');assert.equal(z.coins,1499);assert.equal(z.stone['12,2'],undefined);
     await page.evaluate(()=>window.paveQA.wallet(2000));
     z=await place(page,mobile,'brick',[12,14],'1500G');assert.equal(z.coins,500);assert.equal(z.expense-base.expense,1500);
     for(let i=12;i<=14;i++)assert.equal(z.stone[i+',2'],'brick');
     z=await place(page,mobile,'brick',[12,14],'0G');assert.equal(z.coins,500);
     await page.locator('#undoEdit1258').evaluate(b=>b.click());
     z=await page.evaluate(()=>window.paveQA.counts());assert.equal(z.coins,2000);assert.equal(z.expense,base.expense);
     z=await place(page,mobile,'stone',[12,12],'100G');assert.equal(z.stone['12,2'],true);
     z=await place(page,mobile,'brick',[13,13],'500G');assert.equal(z.stone['13,2'],'brick');
     z=await place(page,mobile,'brick',[12,14],'1000G');assert.equal(z.coins,400);
     await page.locator('#undoEdit1258').evaluate(b=>b.click());
     z=await page.evaluate(()=>window.paveQA.counts());assert.equal(z.coins,1400);assert.equal(z.stone['12,2'],true);assert.equal(z.stone['13,2'],'brick');assert.equal(z.stone['14,2'],undefined);
     const beforeReload=z;await page.reload({waitUntil:'domcontentloaded'});await ready(page);
     assert.deepEqual(await page.evaluate(()=>window.paveQA.counts()),beforeReload);
     z=await place(page,mobile,'pond',[13,13],'0G');assert.equal(z.stone['13,2'],undefined);assert(z.ponds.includes('13,2'));
     await page.locator('#undoEdit1258').evaluate(b=>b.click());
     z=await page.evaluate(()=>window.paveQA.counts());assert.equal(z.stone['13,2'],'brick');
     z=await place(page,mobile,'roadErase',[13,13],'0G');assert.equal(z.stone['13,2'],undefined);
     await page.locator('#undoEdit1258').evaluate(b=>b.click());
     z=await place(page,mobile,'road',[13,13],'0G');assert.equal(z.stone['13,2'],undefined);
     assert.equal(await page.evaluate(()=>window.paveQA.rollbackTest()),true);
     assert.equal(await page.evaluate(()=>window.paveQA.decor()),true);
     const legacy=await page.evaluate(()=>{window.paveQA.wallet(1500);const a=window.paveQA.legacyPut('brick',13,2),v=window.paveQA.counts().coins;
       const b=window.paveQA.legacyPut('brick',13,2),v2=window.paveQA.counts().coins;const c=window.paveQA.legacyPut('stone',13,2);
       return [a.surf,b.surf,c.surf,v,v2,window.paveQA.counts().coins]});
     assert.deepEqual(legacy,['brick','brick',true,1000,1000,900]);
     summary.push({device:mobile?'390px touch':'1260px mouse',row:1500,same:0,mixed:1000,undo:true,reload:true,rollback:true,decor:true});
     if(!mobile){
       const report=await page.evaluate(()=>window.paveQA.seamChecks());summary.push(report);
       assert.deepEqual(report,{joins:12288,doors:288,shore:96});
       const data=await page.evaluate(()=>window.paveQA.picture());
       fs.writeFileSync(path.join(outDir,'map.png'),Buffer.from(data.split(',')[1],'base64'));
     }
     await context.close();
   }
   assert.deepEqual(errors,[]);console.log(JSON.stringify({cells:logic.length,summary,pageErrors:errors}));
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
