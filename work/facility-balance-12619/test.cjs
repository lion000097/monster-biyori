const {chromium}=require('/opt/codex/cua_node/lib/node_modules/playwright');
const assert=require('node:assert/strict'),fs=require('fs');
const launcher=process.argv.includes('--launcher');
const base=fs.readFileSync(launcher?'launcher-src.html':'game.html','utf8');
const candidate=fs.readFileSync(launcher?'next-lsrc.html':'next-web.html','utf8');
const a=launcher?'claimSave12556();const Tu=load();':'claimSave12556();\nconst didLoad=load();';
assert(base.includes(a)&&candidate.includes(a));
let inject=`window.qaLandmark={
 ids:()=>state.buildings.filter(b=>['tower','palace','guild212','expeditionOffice','treasureMuseum213','postOffice','spring'].includes(b.type)).map(({id,type,x,y,w,h,level})=>({id,type,x,y,w,h,level})),
 seed:(n,p)=>{
  state.speed=0;state.coins=2e7;state.villageLv=30;state.worldTreeLevel=30;
  state.zones=ZONES.map((z,i)=>i);
  state.buildings=state.buildings.filter(b=>!['tower','palace','guild212','expeditionOffice','treasureMuseum213','postOffice','spring'].includes(b.type));
  for(let i=0;i<n;i++)state.buildings.push({id:state.nextId++,type:'tower',x:2+i*6,y:17,w:4,h:4,level:i===0?30:i+1,facing:0,constructionPaid:2185});
  for(let i=0;i<p;i++)state.buildings.push({id:state.nextId++,type:'palace',x:6+i*8,y:30,w:6,h:6,level:i+3,facing:0,constructionPaid:8160});
  renderUI(true);return save(true);
 },
 compare:()=>['tower','palace','school'].map(type=>({type,cap:[6,7,9,10,17,20,30].map(l=>facilityCountCap193(type,l)),
   price:costUpgrade({type,level:1}),old:standardUpgradeCost({type,level:1})})),
 requirements:()=>Array.from({length:29},(_,i)=>i+2).flatMap(l=>treeRequirements193(l).filter(r=>['tower','palace','guild212','expeditionOffice','treasureMuseum213','postOffice','spring'].includes(r.type)).map(r=>[l,r.type,r.count,r.minLevel,facilityCountCap193(r.type,l-1)])),
 legacyStatus:()=>treeRequirementStatus193(state.villageLv+1).filter(r=>['tower','palace','guild212','expeditionOffice','treasureMuseum213','postOffice','spring'].includes(r.type)),
 get:id=>{const b=state.buildings.find(b=>b.id===id);return {id:b.id,level:b.level,price:costUpgrade(b),invested:investedIn(b),coins:state.coins,preview:buildingUpgradePreview(b),saved:b.upgradeSavings}},
 select:id=>{selectedBuilding=id;renderUI(true);renderFacingPicker();},
 build:type=>{
  const before=state.buildings.length;
  placementFacing=0;
  for(let y=-5;y<32;y++)for(let x=-5;x<38;x++){
    const [gx,gy]=frontPoint(type,x,y,0,.5,.5).map(Math.floor);
    if(getBuildingAt(gx,gy)||!unlocked(gx,gy))continue;
    const temp=!isPath(gx,gy);if(temp)state.paths.push(keyXY(gx,gy));
    if(!canBuild(x,y,null,false,type)||!placementRoad130(type,x,y,0)){if(temp)state.paths.pop();continue;}
    place(type,x,y);return {built:state.buildings.length-before,valid:true};
  }
  return {built:0,valid:false};
 },
 move:id=>{
  const b=state.buildings.find(v=>v.id===id);
  startMoving(id);placementFacing=0;
  for(let y=-5;y<32;y++)for(let x=-5;x<38;x++){
    if(!canBuild(x,y,id,true,b.type))continue;
    const [gx,gy]=frontPoint(b.type,x,y,0,.5,.5).map(Math.floor);
    if(getBuildingAt(gx,gy)||!unlocked(gx,gy))continue;
    if(!isPath(gx,gy))state.paths.push(keyXY(gx,gy));
    if(!placementRoad130(b.type,x,y,0,b))continue;
    moveBuilding(x,y);return {moved:b.x===x&&b.y===y,w:b.w,h:b.h};
  }
  return null;
 },
 power:()=>[landmarkPower('tower'),landmarkPower('palace'),landmarkVisitSpend()],
 bulkPlan:id=>{state.villageLv=20;return treeBulkUpgradePlan1255().targets.find(t=>t.building.id===id)?.prices[0];},
 rates:()=>['tower','palace','guild212','expeditionOffice','treasureMuseum213','postOffice','spring','school'].map(type=>facilityConcentration(type)),
 boosts:()=>{
  const positions=state.buildings;
  const mk=(type,lv)=>({id:5500,type,level:lv});
  const check=()=>{
   const s=springPower(),g=guildOrderBonus(11),f=expeditionOfficeBoost(),m=museumSlots213({level:7}),p=postalCopies(11);
   return [s,g,f,m,p];
  };
  state.buildings=[...Array(3)].map(()=>mk('spring',6)).concat(mk('expeditionOffice',8));
  const fresh=check();
  state.buildings=[...Array(8)].map(()=>mk('spring',6)).concat(mk('expeditionOffice',8));
  const inherited=check();
  state.buildings=positions;
  return [fresh,inherited];
 },
 officeShared:()=>{
  const site=state.buildings.find(b=>b.type==='expeditionOffice'&&entranceRoads(b).length);
  const [x,y]=entranceRoads(site)[0];
  const old=state.staff;
  state.staff=[0,1,2].map(i=>({id:6000+i,x,y,job:'explore',path:[]}));
  state.staff.forEach(referIdleCitizen);
  const result=state.staff.map(w=>w.jobTarget211?.id===site.id && w.jobTarget211?.referralJob==='explore');
  state.staff=old;
  return result;
 },
 observables:()=>[state.fame,state.coins],
 tick:()=>tick(true)
};`;
if(launcher){const bindings={state:'Se',ZONES:'ve',selectedBuilding:'Te',placementFacing:'Nc'};inject=inject.replace(/\b(state|ZONES|selectedBuilding|placementFacing)\b/g,k=>bindings[k]);}
(async()=>{
 const b=await chromium.launch({executablePath:'/tmp/mb-ref14/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});
 try {
 const ctx=await b.newContext({viewport:{width:1280,height:900}});
 const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 let source=base;await p.route('**/*',r=>r.request().url()==='https://ranch.test/game.html'?r.fulfill({contentType:'text/html',body:source.replace(a,inject+a)}):r.abort());
 const ready=async()=>{await p.waitForFunction(()=>window.qaLandmark);const skip=p.locator('#ranchGuideDialog[open] [data-guide-stop]');if(await skip.isVisible())await skip.click();};
 await p.goto('https://ranch.test/game.html',{timeout:60000});await ready();
 assert(await p.evaluate(()=>qaLandmark.seed(7,2)));
 const previous=await p.evaluate(()=>qaLandmark.compare());console.log('BASE',previous);
 const lots=await p.evaluate(()=>qaLandmark.ids());
 const pId=lots.find(l=>l.type==='palace'&&l.level===4).id;
 const tId=lots[0].id;
 const inherited=await p.evaluate(i=>qaLandmark.get(i),pId);
 source=candidate;await p.reload();await ready();
 assert.deepEqual(await p.evaluate(()=>qaLandmark.ids()),lots);
 const now=await p.evaluate(()=>qaLandmark.compare());console.log('CANDIDATE',now);
 assert.deepEqual(now[0].cap,[0,2,2,2,2,2,2]);assert.deepEqual(now[1].cap,[0,0,0,1,1,1,1]);
 assert.equal(now[0].price,previous[0].price);assert.equal(now[1].price,previous[1].price*3);assert.deepEqual(now[2],previous[2]);
 const req=await p.evaluate(()=>qaLandmark.requirements());assert(req.every(([l,t,n,m,c])=>n<=c));
 assert(req.some(([l,t,n,m,c])=>l===18&&t==='tower'&&n===2&&c===2));
 assert.deepEqual(await p.evaluate(()=>qaLandmark.power()),[144.5,3*Math.sqrt(6),433.5+6*Math.sqrt(6)]);
 const moved=await p.evaluate(i=>qaLandmark.move(i),tId);assert.deepEqual(moved,{moved:true,w:3,h:3});
 const palaceMove=await p.evaluate(i=>qaLandmark.move(i),pId);assert.deepEqual(palaceMove,{moved:true,w:6,h:6});
 const afterMove=await p.evaluate(()=>qaLandmark.ids());assert.equal(afterMove.length,lots.length);
 assert.deepEqual(afterMove.filter(l=>![tId,pId].includes(l.id)),lots.filter(l=>![tId,pId].includes(l.id)));
 for(const t of ['tower','palace']){assert.deepEqual(await p.evaluate(t=>qaLandmark.build(t),t),{built:0,valid:true});const card=p.locator('.build-option').filter({has:p.locator('[data-action="build"][data-id="'+t+'"]')});assert(await card.locator('[data-action="build"]').isDisabled());}
 const cost=await p.evaluate(i=>qaLandmark.get(i),pId);
 assert.equal(cost.invested,inherited.invested);assert(cost.preview.includes('観光客の基本支出'));
 assert.equal(await p.evaluate(i=>qaLandmark.bulkPlan(i),pId),cost.price);
 await p.evaluate(i=>qaLandmark.select(i),pId);
 await p.locator('[data-action="upgrade"][data-id="'+pId+'"]:visible').first().click({timeout:5000});
 const upgraded=await p.evaluate(i=>qaLandmark.get(i),pId);assert.equal(upgraded.level,cost.level+1);assert.equal(upgraded.invested,cost.invested+cost.price);assert.equal(upgraded.coins,cost.coins-cost.price);
 assert.deepEqual(await p.evaluate(()=>qaLandmark.power()),[144.5,4*Math.sqrt(6),433.5+8*Math.sqrt(6)]);
 await p.reload();await ready();assert.equal((await p.evaluate(i=>qaLandmark.get(i),pId)).invested,upgraded.invested);
 assert.equal((await p.evaluate(()=>qaLandmark.ids())).length,lots.length);
 assert(await p.evaluate(()=>qaLandmark.seed(0,0)));
 assert.deepEqual(await p.evaluate(()=>qaLandmark.rates()),[3.5,6,8,4.5,4,5,8/3,1]);
 const [fresh,priorBoost]=await p.evaluate(()=>qaLandmark.boosts());
 assert.deepEqual(fresh,priorBoost);
 assert.equal(fresh[0],48);assert.equal(fresh[1],40);assert(Math.abs(fresh[2]-.126)<.0001);assert.equal(fresh[3],15);assert.equal(fresh[4],6);
 for(const [t,seq] of [['tower',[1,1,0]],['palace',[1,0]],['guild212',[1,0]],['expeditionOffice',[1,1,0]],['treasureMuseum213',[1,1,0]],['postOffice',[1,1,0]],['spring',[1,1,1,0]]])for(const built of seq){assert.deepEqual(await p.evaluate(t=>qaLandmark.build(t),t),{built,valid:true})}
 assert.deepEqual(await p.evaluate(()=>qaLandmark.officeShared()),[true,true,true]);
 assert.deepEqual(errs,[]);
 console.log('PASS: caps, growth reachability, old save, over-cap relocation and conversion, manual + bulk quote, investment after reload, tourism bonus.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
