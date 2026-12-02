const {chromium,devices}=require('playwright'), A=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const dir=path.resolve(process.argv[2]||'growth-view');
async function setup(context,compact){
 const st=compact?'Se':'state';
 const hook=`
 const treeFixtureInitial12669={lv:${st}.villageLv,buildings:[...${st}.buildings]};
 window.treeTest={
  map:()=>{const b=${st}.buildings.find(b=>b.type==='worldtree');guideCameraSet82(b.x+2,b.y+2,1);selectMapBuilding(b);},
  progress:()=>treeGrowthStatus1257(),
  shortages:()=>{const p=treeGrowthStatus1257();${st}.speed=0;
   ${st}.coins=p.cost.coins-17;${st}.magic=p.cost.magic-2;renderUI(true);},
  ready:()=>{const p=treeGrowthStatus1257();${st}.speed=0;${st}.villageXp=p.needed;${st}.coins=p.cost.coins;${st}.magic=p.cost.magic;
    for(const r of p.requirements){const placed=${st}.buildings.filter(b=>b.type===r.type);for(const b of placed)b.level=r.minLevel;
      for(let i=placed.length;i<r.need;i++)${st}.buildings.push({id:80000+${st}.buildings.length,type:r.type,level:r.minLevel,x:13+i,y:15,facing:0});}
    renderUI(true);},
  cap:()=>{${st}.buildings=treeFixtureInitial12669.buildings;${st}.villageLv=30;renderUI(true);}
 };`;
 if(compact){
  await context.addInitScript(({hook})=>{
   const write=Document.prototype.write;
   Document.prototype.write=function(...args){
    if(typeof args[0]==='string' && args[0].includes('function treeGrowthActions12669')){
     const at=args[0].lastIndexOf('})();</script>');
     if(at>0)args[0]=args[0].slice(0,at)+';'+hook+args[0].slice(at);
    }
    return write.apply(this,args);
   };
  },{hook});
  return pathToFileURL(path.join(dir,'game.html')).href;
 }
 const html=fs.readFileSync(path.join(dir,'web.html'),'utf8'), i=html.lastIndexOf('})();\n</script>');
 A(i>0);const fname=path.join(dir,'qa-tree-web.html');fs.writeFileSync(fname,html.slice(0,i)+';'+hook+html.slice(i));
 return pathToFileURL(fname).href;
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox']});
 try{
 for(const compact of [false,true]){
  const context=await b.newContext(compact?devices['iPhone 12 Pro']:{viewport:{width:1470,height:1000}});
  const file=await setup(context,compact);
  const p=await context.newPage(),errors=[];
  p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)});
  await p.route(/^https?:/,r=>r.abort());await p.goto(file,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.treeTest);
  await p.locator('#ranchGuideDialog [data-guide-stop]').click();
  await p.evaluate(()=>{document.querySelector('[data-speed="0"]')?.click();});
  const sidebar=p.locator('#treeGrowthNotice1257');
  const ready=p.locator('#treeGrow');
  const details=p.locator('#treeFacilityDetails12669');
  const mgmt=p.locator('#managementTreeGrowth');
  const check=async root=>{
    A.match(await root.innerText(),/あと何が足りない/);
    A.match(await root.innerText(),/成長XP・費用/);
    A.match(await root.innerText(),/現在 0 \/ 必要/);
    A.equal(await root.getByText('建てる 2軒',{exact:true}).count(),1);
    A((await root.getByText('強化 1軒',{exact:true}).count())>=1);
    A((await root.getByText('0 / 3軒',{exact:true}).count())>=1);
  };
  if(!compact){
    await check(sidebar);
    A.equal(await details.getAttribute('open'),null);
    await sidebar.locator('[data-tree-gap-jump12662="farm"]').click();
    A.equal(await details.getAttribute('open'),'');
    A.equal(await p.evaluate(()=>document.activeElement.dataset.treeTarget),'farm');
    await details.locator('summary').click();
    // Capture actual screen section, not a mock-up.
    await p.locator('.tree-summary').screenshot({path:path.join(dir,'tree-after-desktop.png'),timeout:15000});
    await p.locator('.tab[data-tab="management"]').click();
  }else await p.locator('[data-mobile-dock12521="management"]').tap();
  await mgmt.waitFor({state:'visible'});
  await check(mgmt.locator('.tree-growth-notice1257'));
  await mgmt.locator('[data-tree-gap-jump12662="farm"]').click();
  A.equal(await p.evaluate(()=>document.activeElement.dataset.treeGapDetail12662),'farm');
  if(compact)await p.locator('[data-mobile-dock12521="management"]').tap();
  await p.evaluate(()=>treeTest.map());
  const menu=p.locator('#mapTreeGrowthNotice1257');
  await menu.waitFor();
  await check(menu);
  await menu.locator('[data-tree-gap-jump12662="farm"]').click();
  A.equal(await p.locator('#buildingEffects').getAttribute('open'),'');
  A.equal(await p.evaluate(()=>document.activeElement.dataset.treeGapDetail12662),'farm');
  if(compact)await menu.locator('section').screenshot({path:path.join(dir,'tree-after-mobile.png'),timeout:15000});
  await p.evaluate(()=>treeTest.shortages());
  const rows=sidebar.locator('.tree-resources12669 li');
  A.match(await rows.filter({hasText:'おかね'}).innerText(),/あと 17 G/);
  A.match(await rows.filter({hasText:'キラキラ'}).innerText(),/あと 2/);
  await p.evaluate(()=>treeTest.ready());
  A((await p.evaluate(()=>treeTest.progress())).ready);
  A.equal(await sidebar.locator('[data-ready=true]').count(),1);
  A.equal(await sidebar.getByText('成長できるよ').count(),1);
  A.equal(await ready.getAttribute('hidden'),null);
  await p.evaluate(()=>treeTest.cap());
  A.equal(await sidebar.getByText(/成長上限/).count(),1);
  A.equal(await ready.getAttribute('hidden'),'');
  A.equal(await details.getAttribute('hidden'),'');
  A.deepEqual(errors,[]);
  console.log(JSON.stringify({view:compact?'offline-launcher-mobile':'web-desktop',sidebar:!compact,management:true,map:true,ready:true,cap:true,errors}));
  await context.close();
 }
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
