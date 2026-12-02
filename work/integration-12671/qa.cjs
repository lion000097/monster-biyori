const {chromium,devices}=require('playwright');
const assert=require('node:assert/strict'), path=require('node:path'),{pathToFileURL}=require('node:url');
const {spawn}=require('node:child_process');
async function run(){
const port=8791;
const dir=path.resolve(process.argv[2]||'preview');
const server=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1','--directory',dir],{stdio:'ignore'});
const launch=process.env.CHROME||'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell';
const browser=await chromium.launch({executablePath:launch,args:['--no-sandbox']});
try{
for(const variant of ['web','launcher']){
  for(const mobile of [false,true]){
    const name=variant+'-'+(mobile?'mobile':'desktop');
    const context=await browser.newContext(mobile?devices['iPhone 12 Pro']:{viewport:{width:1440,height:900}});
    const page=await context.newPage(), errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const url=variant==='web'?'http://127.0.0.1:'+port+'/web.html':pathToFileURL(path.join(dir,'game.html')).href;
    if(variant==='launcher') await page.route(/^https?:/,r=>r.abort());
    await page.goto(url,{waitUntil:'domcontentloaded',timeout:35000});
    const g=page;
    const role=(key)=>g.locator('[data-facility-role="'+key+'"]');
    const picker=g.locator('#facilityRoles'), toggle=g.locator('#facilityRolesToggle12669'), choices=g.locator('#facilityRoleChoices12669');
    const click=loc=>mobile?loc.tap({timeout:15000}):loc.click({timeout:15000});
    const welcome=g.locator('#ranchGuideDialog');
    await welcome.waitFor({state:'visible',timeout:24000});
    let guide=false;
    if(name==='web-desktop'){
      await click(welcome.locator('#ranchGuideNext'));
      await click(g.locator('[data-tab="build"]'));
      assert.match(await g.locator('#ranchGuideTask').innerText(),/生産・加工/);
      await click(toggle);
      assert.equal(await toggle.getAttribute('data-ranch-guide-target'),'');
      await click(toggle);
      assert.equal(await role('production').getAttribute('data-ranch-guide-target'),'');
      await click(g.locator('#ranchGuideGoal [data-guide-stop]'));
      guide=true;
    }else{
      await click(welcome.locator('[data-guide-stop]'));
    }
    if(mobile)await click(g.locator('[data-mobile-dock12521="build"]'));
    await toggle.waitFor({state:'visible',timeout:20000});
    assert.equal(await toggle.getAttribute('aria-expanded'),'true',name);
    assert.equal(await choices.locator('button').count(),8);
    await click(role('production'));
    assert.equal(await role('production').getAttribute('aria-pressed'),'true');
    const options=g.locator('#tabBody .build-option');
    const list=await options.allTextContents();
    assert(list.some(x=>x.includes('素材牧場')));
    assert(list.every(x=>!x.startsWith('こもれびハウス')));
    const full=(await picker.boundingBox()).height;
    if(!mobile){await toggle.focus();await toggle.press('Enter');}
    else await click(toggle);
    assert.equal(await toggle.getAttribute('aria-expanded'),'false');
    assert.equal(await choices.isVisible(),false);
    assert.deepEqual(await options.allTextContents(),list);
    assert.equal(await g.locator('.facility-role-current12669').innerText(),'生産・加工');
    const folded=(await picker.boundingBox()).height;
    assert(full-folded>=32);
    if(!mobile){
      await toggle.press('Tab');
      assert.notEqual(await choices.evaluate(e=>e.contains(document.activeElement)),true);
      await g.locator('[data-tab="monster"]').click();
      await g.locator('[data-tab="build"]').click();
    }else{
      await click(g.locator('[data-mobile-dock12521="build"]'));
      await click(g.locator('[data-mobile-dock12521="build"]'));
    }
    assert.equal(await toggle.getAttribute('aria-expanded'),'false');
    assert.equal(await g.locator('.facility-role-current12669').innerText(),'生産・加工');
    await click(toggle);
    assert.equal(await role('production').isVisible(),true);
    assert.equal(await role('production').getAttribute('aria-pressed'),'true');
    await click(toggle);
    await click(toggle);
    await click(role('terrain'));
    const terrain=g.locator('#tabBody [data-terrain-tool], #tabBody [data-terrain-mode], #tabBody .terrain-choices').first();
    await terrain.waitFor();
    const tb=await terrain.boundingBox(), pb=await picker.boundingBox();
    assert(tb.y>=pb.y+pb.height-1);
    await click(toggle);
    assert.equal(await terrain.isVisible(),true);
    assert.equal(await g.locator('.facility-role-current12669').innerText(),'地形');
    await click(toggle);
    await click(role('all'));
    await click(toggle);
    assert.equal(await picker.evaluate(el=>getComputedStyle(el).position),'sticky');
    const setScroll=async amount=>await picker.evaluate((el,amount)=>{
      const parent=(()=>{for(let p=el.parentElement;p;p=p.parentElement)
        if(/auto|scroll/.test(getComputedStyle(p).overflowY)&&p.scrollHeight>p.clientHeight+30)return p;
        return document.scrollingElement;})();
      parent.scrollTop=amount;
      return {actual:parent.scrollTop,targetTop:Math.max(0,parent.getBoundingClientRect().top)+(parseFloat(getComputedStyle(el).top)||0)};
    },amount);
    const first=await setScroll(370);
    const fixed=await picker.boundingBox();
    const second=await setScroll(550);
    const after=await picker.boundingBox();
    assert(second.actual-first.actual>=75);
    assert(Math.abs(after.y-fixed.y)<3, JSON.stringify({first,second,fixed,after}));

    assert.deepEqual(errors,[]);
    console.log(JSON.stringify({view:name,fullPx:full,collapsedPx:folded,filterCount:list.length,keyboard:!mobile,touch:mobile,terrain:true,sticky:true,guide,errors}));
    await context.close();
  }
}
}finally{await browser.close();server.kill();}
}
run().catch(e=>{console.error(e);process.exit(1);});
