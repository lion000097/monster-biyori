const {chromium,devices}=require('playwright');
const {pathToFileURL}=require('url');
const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
(async()=>{
  const b=await chromium.launch({executablePath:path.resolve('chrome-headless-shell-linux64/chrome-headless-shell'),args:['--no-sandbox','--disable-dev-shm-usage']});
  const base='http://127.0.0.1:8017/';
  try{
    for(const which of ['web','inner']){
      const ctx=await b.newContext(devices['iPhone 12 Pro']);const p=await ctx.newPage(),errors=[];
      p.on('pageerror',e=>errors.push(e.message));
      await p.goto(base+which+'-qa.html',{waitUntil:'domcontentloaded',timeout:60000});await p.waitForFunction(()=>!!window.aquaQA,null,{timeout:50000});
      const tests=await p.evaluate(()=>{aquaQA.configure();return aquaQA.verify()});
      assert.equal(tests,142);assert.deepEqual(errors,[]);
      const frame=await p.evaluate(()=>aquaQA.frame(12,8,1.25));assert.ok(frame.png.length>15000);
      // Fetch a fresh ranch so the -verify placement above cannot leak into the UI test.
      await p.close();await ctx.close();
      const fresh=await b.newContext(devices['iPhone 12 Pro']);const m=await fresh.newPage();
      m.on('pageerror',e=>errors.push(e.message));
      await m.goto(base+which+'-qa.html',{waitUntil:'domcontentloaded',timeout:60000});await m.waitForFunction(()=>!!window.aquaQA,null,{timeout:50000});
      await m.evaluate(()=>{aquaQA.configure();aquaQA.prepareUI()});
      await m.locator('[data-action="build"][data-id="pondFloatLeaf"]').tap({timeout:10000});
      assert.equal(await m.evaluate(()=>aquaQA.mode),'pondFloatLeaf');
      await m.evaluate(()=>{aquaQA.openMap();aquaQA.center(13.5,9.5,1.3)});
      const {x,y}=await m.evaluate(()=>aquaQA.tile(13,9));await m.touchscreen.tap(x,y);
      const place=m.locator('[data-mobplace12646]');
      await place.tap({timeout:10000});
      assert.ok((await m.evaluate(()=>aquaQA.reloaded())).leaf);
      await m.reload({waitUntil:'domcontentloaded',timeout:60000});await m.waitForFunction(()=>!!window.aquaQA,null,{timeout:50000});
      const saved=await m.evaluate(()=>aquaQA.reloaded());
      assert.ok(saved.leaf&&saved.water&&saved.bridge);
      assert.deepEqual(errors,[]);
      console.log(which+': 142 cases and mobile placement / reload verified');
      await fresh.close();
    }
    const c=await b.newContext({offline:true});const p=await c.newPage(),errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(pathToFileURL(path.resolve(process.argv[2],'game.html')).href,{waitUntil:'domcontentloaded',timeout:60000});
    await p.waitForFunction(()=>document.title.includes('1.26.56')&&document.querySelector('#game')?.getContext('2d').getImageData(400,400,1,1).data[3]===255,null,{timeout:75000});
    assert.deepEqual(errors,[]);
    console.log('Packed launcher from release ZIP decoded and rendered offline');
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
