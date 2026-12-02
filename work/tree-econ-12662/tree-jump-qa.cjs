const assert=require('node:assert/strict');
const {chromium,devices}=require('playwright');
const fs=require('node:fs'),http=require('node:http');
const source=fs.readFileSync(process.argv[2]||'preview.html','utf8');
const key='if(document.hidden)backgroundVisibility12651();';
assert.equal(source.split(key).length,2);
const compact=source.includes('const s_$43=ma,');
const vars=compact?['Se','Ge','Ce','U','V','Be','Le']:['state','cameraX','cameraY','VW','VH','zoom','tab'];
const [s,cx,cy,vw,vh,z,t]=vars;
const hook=`window.TREEQA={
  reset(lv=1){
    document.querySelectorAll('dialog[open]').forEach(d=>d.close());
    ${s}.starterGuide='done';renderStarterGuide();
    const tree=${s}.buildings.find(b=>b.type==='worldtree');
    if(!tree)throw Error('missing World Tree');
    ${s}.buildings=[tree];${s}.villageLv=lv;${s}.coins=2000;${s}.magic=10;${s}.villageXp=0;
    delete ${s}.treeFacilityCompletion;
    ${t}='build';renderUI(true);
  },
  openMap(){
    const tree=${s}.buildings.find(b=>b.type==='worldtree');
    ${cx}=tree.x+3-${vw}/(2*${z});${cy}=tree.y+3-${vh}/(2*${z});limitCamera();
    selectMapBuilding(tree);
  },
  refresh(){renderUI(true);},
  activeAttribute(attribute){return document.activeElement.getAttribute(attribute);},
  value(){return JSON.stringify({coins:${s}.coins,magic:${s}.magic,xp:${s}.villageXp,buildings:${s}.buildings.map(b=>[b.id,b.type,b.x,b.y,b.level])});}
};`;
const contents=source.replaceAll('requestAnimationFrame(animate)','0').replace(key,hook+key);
(async()=>{
 const srv=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(contents);});
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try {
 for(const [label,opts] of [['PC',{viewport:{width:1366,height:900}}],['phone',devices['iPhone 12 Pro']]]){
  const p=await browser.newPage(opts), errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.goto('http://127.0.0.1:'+srv.address().port,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.TREEQA);
  await p.evaluate(()=>TREEQA.reset());
  const read=()=>p.evaluate(()=>TREEQA.value());
  const before=await read(), mobile=label==='phone';
  const hit=el=>mobile?el.tap():el.click();
  const noticeTag='data-tree-gap-jump12662', detailTag='data-tree-gap-detail12662';
  const locate=(root,type)=>p.locator(root+' ['+noticeTag+'="'+type+'"]');
  const assertJump=async (trigger,target,targetAttr,withKey=false)=>{
    if(withKey){await trigger.focus();await p.keyboard.press('Enter');}else await hit(trigger);
    const expected=await target.getAttribute(targetAttr);
    assert.equal(await p.evaluate(attr=>TREEQA.activeAttribute(attr),targetAttr),expected);
    await target.waitFor({state:'visible'});
    const bounds=await target.boundingBox(),ratio=await target.evaluate(e=>new Promise(resolve=>{
      const io=new IntersectionObserver(([v])=>{io.disconnect();resolve(v.intersectionRatio);});io.observe(e);
    }));
    assert.ok(bounds?.height>0&&ratio>.6,JSON.stringify({bounds,ratio}));
  };
  await p.evaluate(()=>TREEQA.openMap());
  const mapNotice='#mapTreeGrowthNotice1257', mapEffect='#buildingEffects', mapTarget=type=>p.locator('#buildingEffectsBody ['+detailTag+'="'+type+'"]');
  const house=locate(mapNotice,'home');
  assert.match(await house.textContent(),/こもれびハウス.*あと 2軒/);
  if(mobile)assert.ok((await house.boundingBox()).height>=44);
  assert.equal(await p.locator(mapEffect).evaluate(el=>el.open),false);
  await assertJump(house,mapTarget('home'),detailTag,!mobile);
  assert.equal(await p.locator(mapEffect).evaluate(el=>el.open),true);
  await assertJump(locate(mapNotice,'farm'),mapTarget('farm'),detailTag);
  assert.equal(await read(),before,'scroll does not change the game');
  console.log(label,'map: exact requirement, opens effects and scrolls, no game state change');
  await hit(p.locator('#buildingMenuClose'));
  if(mobile){
   await hit(p.locator('[data-mobile-dock12521=more]'));
   await hit(p.locator('[data-mobile-open12521=stats]'));
  }
  const tabTarget=type=>p.locator('#treeTargets [data-tree-target="'+type+'"]');
  await assertJump(locate('#treeGrowthNotice1257','farm'),tabTarget('farm'),'data-tree-target');
  await assertJump(locate('#treeGrowthNotice1257','home'),tabTarget('home'),'data-tree-target');
  assert.equal(await read(),before);
  console.log(label,'sidebar: exact facility visible and focused without triggering existing build/upgrade shortcut');
  if(mobile){
   await hit(p.locator('#mobileStats12521 [data-mobile-close12521]'));
   await hit(p.locator('[data-mobile-dock12521=management]'));
  }else await hit(p.locator('.tab[data-tab=management]'));
  await assertJump(locate('#managementTreeGrowth','home'),p.locator('#managementTreeGrowth ['+detailTag+'="home"]'),detailTag);
  await p.evaluate(()=>TREEQA.reset(30));
  assert.equal(await p.locator('#treeGrowthNotice1257 ['+noticeTag+']').count(),0);
  assert.match(await p.locator('#treeGrowthNotice1257').textContent(),/現在の上限/);
  console.log(label,'management jumps locally; maximum level has no shortcut');
  assert.deepEqual(errors,[]);
  await p.close();
 }
 }finally{await browser.close();srv.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
