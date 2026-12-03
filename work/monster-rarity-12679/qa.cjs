const fs=require('fs'),http=require('http'),assert=require('node:assert/strict'),{chromium}=require('playwright');
function instrument(s){
 const compact=s.includes('function addCatalogMonster(e){if(!Se.');
 const roster=compact?'J':'SPECIES',state=compact?'Se':'state';
 const offset=s.lastIndexOf('claimSave12556();');
 if(offset<0)throw Error('missing startup marker');
 const hook=`window.rarityQa=()=>{
 const ids=['mofu','koke','hoshi','tsuki','yuguru','yuguruAdult'];
 const old=${state}.monsters[0]||makeMonster(1,0,1,1);
 ${state}.catalog.friends=[];
 ${state}.monsters=ids.map((id,i)=>{
  const k=${roster}.findIndex(s=>s.id===id);
  if(k<0)throw Error(id);
  const m=makeMonster(300+i,k,old.x,old.y);
  m.lv=10;m.iv={hp:50,attack:50,defense:50};
  addCatalogMonster(m);
  return m;
 });
 ${state}.party=[];renderUI(true);
 return ${state}.monsters.map(m=>({kind:m.kind,name:${roster}[m.kind].name,rarity:${roster}[m.kind].rarity,stats:allyStats(m)}));
 };window.rarityBarn=()=>openBarn(document.querySelector('[data-tab=monster]'));
 window.testHatch79=()=>{
  const k=${roster}.findIndex(s=>s.id==='koke');
  ${state}.monsters.length=0;${state}.eggs.length=0;${state}.eggs.push({kind:k,time:1,need:1,shiny:false});hatchEggs();
  return ${state}.log.map(r=>r.msg).slice(0,5);
 };
 `;
 return s.slice(0,offset)+hook+s.slice(offset);
}
(async()=>{
 const files={'base':instrument(fs.readFileSync('web.html','utf8')),'browser':instrument(fs.readFileSync('out/web.html','utf8'))};
 const server=http.createServer((req,res)=>{
  const file=req.url.slice(1);
  if(files[file]){res.setHeader('Content-Type','text/html;charset=utf-8');res.end(files[file]);}
  else if(['game.html','town-unlocks-1.26.79.js'].includes(file)){res.setHeader('Content-Type',file.endsWith('.js')?'text/javascript':'text/html;charset=utf-8');fs.createReadStream('out/'+file).pipe(res);}
  else{res.statusCode=404;res.end();}
 }).listen(0,'127.0.0.1');await new Promise(r=>server.on('listening',r));
 const url='http://127.0.0.1:'+server.address().port;
 const b=await chromium.launch({executablePath:'./chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
 async function open(page,mobile=false){
  const c=await b.newContext({viewport:mobile?{width:390,height:844}:{width:1280,height:820},hasTouch:mobile,isMobile:mobile});
  const p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
  if(page==='game.html')await p.addInitScript(source=>{
   const w=Document.prototype.write,fn=new Function('s','return ('+source+')(s)');
   Document.prototype.write=function(...s){return w.call(this,...s.map(s=>s.includes('claimSave12556();')?fn(s):s))};
  },instrument.toString());
  await p.goto(url+'/'+page,{waitUntil:'domcontentloaded',timeout:45000});
  await p.waitForFunction(()=>window.rarityQa,{},{timeout:45000});
  const stats=await p.evaluate(()=>window.rarityQa());
  return {c,p,errors,stats};
 }
 try{
  const baseline=await open('base');const stats=baseline.stats;await baseline.c.close();
  const tests=['browser','game.html'].flatMap(k=>[false,true].map(m=>[k,m]));
  await Promise.all(tests.map(async ([k,m])=>{
   const {c,p,errors,stats:newStats}=await open(k,m);assert.deepEqual(newStats,stats);
   const click=sel=>p.locator(sel).first().evaluate(e=>e.click());
   await click('[data-tab=bestiary]');await click('[data-action=atlas][data-id=friend]');
   const sel=p.locator('[data-v137-atlas-filter]');
   const opts=await sel.locator('option').allTextContents();
   assert(opts.includes('アンコモン（UC）のみ')&&opts.includes('レア（R）のみ')&&!opts.some(x=>/めずらしい|とてもレア/.test(x)));
   const atlas=async tier=>{
    await sel.evaluate((e,t)=>{e.value='rarity:'+t;e.dispatchEvent(new Event('change',{bubbles:true}));},tier);
    return p.locator('.treasure-grid .treasure-card').evaluateAll(es=>es.filter(e=>e.style.display!=='none'&&e.querySelector('.monster-tier79')).map(e=>e.querySelector('.monster-tier79').dataset.tier));
   };
   assert.deepEqual(await atlas('UC'),['UC']);assert.deepEqual(await atlas('R'),['R']);
   assert.deepEqual(await atlas('SR'),['SR','SR']);
   assert((await p.locator('.monster-tier79[data-tier=UC]').first().evaluate(e=>getComputedStyle(e).backgroundColor))!==await p.locator('.monster-tier79[data-tier=R]').first().evaluate(e=>getComputedStyle(e).backgroundColor));
   await click('[data-tab=adventure]');const party=p.locator('[data-party-filter94=rarity]');
   const choose=async (element,t)=>element.evaluate((e,t)=>{e.value=t;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));},t);
   await choose(party,'UC');assert.deepEqual(await p.locator('[data-party-candidates94] .monster-tier79').allTextContents(),['UC']);
   await choose(party,'R');assert.deepEqual(await p.locator('[data-party-candidates94] .monster-tier79').allTextContents(),['R']);
   await choose(party,'SR');assert.deepEqual(await p.locator('[data-party-candidates94] .monster-tier79').allTextContents(),['SR','SR']);
   await p.evaluate(()=>window.rarityBarn());const barn=p.locator('#barnRarity');
   await choose(barn,'UC');assert.deepEqual(await p.locator('#barnList .barn-name .monster-tier79').allTextContents(),['UC']);
   assert.match(await p.locator('#barnList .talent-card strong').first().textContent(),/アンコモン（UC）/);
   await choose(barn,'R');assert.deepEqual(await p.locator('#barnList .barn-name .monster-tier79').allTextContents(),['R']);
   assert((await p.evaluate(()=>window.testHatch79())).some(x=>x.includes('アンコモン（UC）')));assert.deepEqual(errors,[]);
   console.log('PASS',k,m?'mobile':'desktop',stats.map(x=>x.rarity).join('/'));
   await c.close();
  }));
 }finally{await b.close();server.close();}
})().catch(e=>{console.error(e);process.exit(1);});
