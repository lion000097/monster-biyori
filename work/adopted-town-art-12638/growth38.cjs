const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex');
const probe=';window.__treeGrowthQA=(src,arg)=>eval("("+src+")")(arg);';
const mark=/(\}\)\(\);\s*<\/script>\s*<\/body>)/.source;
(async()=>{
 const root=path.resolve(process.argv[2]);
 const rec=JSON.parse(fs.readFileSync(path.join(root,'releases/1.26.38/checked.json')));
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 for(const compact of [false,true]){
  const ctx=await browser.newContext({offline:true,viewport:{width:1440,height:900}});
  const page=await ctx.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message)); page.on('dialog',d=>d.accept());
  const file=path.join(root,compact?'offline/game.html':'qa-web.html');
  if(compact)await page.addInitScript(({probe,mark})=>{
   const write=Document.prototype.write;
   Document.prototype.write=function(s){if(s.includes("GAME_APP_VERSION='1.26.38'")){
    window.__verifiedInner=s;s=s.replace(new RegExp(mark),probe+'$1');
   }return write.call(this,s)};
  },{probe,mark});
  else{
   const raw=fs.readFileSync(path.join(root,'game.html'),'utf8');assert.equal(sha(raw),rec.web_sha256);
   fs.writeFileSync(file,raw.replace(new RegExp(mark),probe+'$1'));
  }
  await page.goto(pathToFileURL(file).href,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>!!window.__treeGrowthQA);
  if(compact)assert.equal(sha(await page.evaluate(()=>window.__verifiedInner)),rec.launcher_expected_game_sha256);
  const names={state:'Se',placementFacing:'Nc',ZONES:'ve',MIN_X:'B',MIN_Y:'j',W:'T',H:'I'};
  function ev(fn,arg){
   let s=fn.toString();
   if(compact)s=s.replace(/\b(state|placementFacing|ZONES|MIN_X|MIN_Y|W|H)\b/g,k=>names[k]);
   return page.evaluate(([s,arg])=>window.__treeGrowthQA(s,arg),[s,arg]);
  }
  const first=await ev(()=>{
   state.speed=0;state.starterGuide='done';state.zones=ZONES.map((_,i)=>i);placementFacing=0;
   state.villageLv=2; state.worldTreeLevel=2;
   const tree=state.buildings.find(b=>b.type==='worldtree');
   state.buildings=[tree];tree.level=2;
   delete state.treeFacilityCompletion;
   const req=treeRequirements193(3);
   let i=0;
   for(const r of req)for(let c=0;c<r.count;c++){
    state.buildings.push({id:state.nextId++,type:r.type,level:r.minLevel,facing:0,x:-18+5*(i%9),y:-16+5*Math.floor(i/9)});i++;
   }
   const farm=req.find(x=>x.type==='farm');
   const firstFarm=state.buildings.find(b=>b.type==='farm');
   const level=firstFarm.level;firstFarm.level=1;
   state.villageXp=0;state.coins=1000000;state.magic=1000;
   const before={ready:treeGrowthStatus1257().ready,missing:treeGrowthStatus1257().gaps.upgrade,targets:treeBulkUpgradePlan1255().targets.length};
   save(true);const lockedWhileShort=!!state.treeFacilityCompletion;
   firstFarm.level=level;save(true);
   const saved=JSON.parse(JSON.stringify(state.treeFacilityCompletion));
   const afterFirst={ready:treeGrowthStatus1257().ready,gaps:treeGrowthStatus1257().gaps};
   delete state.treeFacilityCompletion;
   const beforeCount=state.buildings.length;
   let dest;
   outer:for(let x=MIN_X+1;x<W-5;x++)for(let y=MIN_Y+1;y<H-5;y++){
    if(getBuildingAt(x,y+2)||sceneryAt(x,y+2)||isPond(x,y+2))continue;
    if(!isPath(x,y+2))state.paths.push(x+','+(y+2));
    if(canBuild(x,y,null,false,'farm',0)){dest={x,y};break outer;}
   }
   if(!dest)throw Error('No placement candidate');
   place('farm',dest.x,dest.y);
   const built=state.buildings.find(b=>b.type==='farm'&&b.x===dest.x&&b.y===dest.y);
   const afterBuild=treeGrowthStatus1257(),pending=treeBulkUpgradePlan1255();
   return {before,lockedWhileShort,saved,afterFirst,added:state.buildings.length-beforeCount,farmNeed:farm.count,id:built?.id,addedLevel:built?.level,afterBuild,pending:pending.targets.length};
  });
  assert.deepEqual(first.before,{ready:false,missing:1,targets:1});
  assert.equal(first.lockedWhileShort,false);
  assert.equal(first.saved.goal,3);assert.equal(first.saved.counts.farm,first.farmNeed);
  assert.equal(first.afterFirst.ready,false);assert(first.afterFirst.gaps.xp>0);
  assert.equal(first.added,1);assert.equal(first.addedLevel,1);
  assert.equal(first.afterBuild.gaps.upgrade,0);assert.equal(first.pending,0);
  await page.reload({waitUntil:'domcontentloaded'});await page.waitForFunction(()=>!!window.__treeGrowthQA);
  const restored=await ev(id=>{
   const view=treeGrowthStatus1257(),cost=treeCost193(2),xp=villageThreshold(2);
   const level=state.buildings.find(b=>b.id===id)?.level;
   state.villageXp=xp;state.coins=cost.coins-1;state.magic=cost.magic-1;
   const resources=treeGrowthStatus1257().gaps;growWorldTree193();const afterRejection=state.villageLv;
   state.coins=cost.coins;state.magic=cost.magic;
   renderUI(true);const buttonReady=!document.getElementById('treeGrow').hidden;
   const write=Storage.prototype.setItem;
   try {Storage.prototype.setItem=()=>{throw Error('test: write failed')}; growWorldTree193();}
   finally{Storage.prototype.setItem=write}
   return {level,view,resources,afterRejection,buttonReady,reverse:[state.villageLv,state.treeFacilityCompletion?.goal,state.coins,state.magic],cost};
  },first.id);
  assert.equal(restored.level,1);
  assert.equal(restored.view.gaps.upgrade,0);
  assert.deepEqual(restored.resources,{xp:0,coins:1,magic:1,build:0,upgrade:0});
  assert.equal(restored.afterRejection,2);assert.equal(restored.buttonReady,true);
  assert.deepEqual(restored.reverse,[2,3,restored.cost.coins,restored.cost.magic]);
  const final=await ev(()=>{
   document.getElementById('treeGrow').click();
   const view=treeGrowthStatus1257();
   return {lv:state.villageLv,tree:state.buildings.find(b=>b.type==='worldtree').level,coins:state.coins,magic:state.magic,lock:state.treeFacilityCompletion?.goal??null,ready:view.ready};
  });
  assert.deepEqual(final,{lv:3,tree:3,coins:0,magic:0,lock:null,ready:false});
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({edition:compact?'offline-zip':'web',confirmed:true,added:first.id,final}));
  await ctx.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});

