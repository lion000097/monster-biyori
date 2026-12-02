const fs=require('node:fs'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium,devices}=require('playwright');
const key='if(document.hidden)backgroundVisibility12651();';
function testSource(s){
 const compact=s.includes('const s_$43=ma,');
 const [state,B,tab,role,saveKey]=compact?['Se','Q','Le','_','F']:['state','B','tab','facilityRole','SAVE_KEY'];
 const hook=`window.herbQA={
  catalog(){
   ${state}.villageLv=12;${state}.starterGuide='done';renderStarterGuide();
   ${tab}='build';${role}='all';renderUI(true);
   return {
    catalog:Object.hasOwn(${B},'herbPlot'),
    role:Object.values(facilityRoles).some(r=>r.types?.includes('herbPlot')),
    discovery:treeUnlockGroups91(8).flatMap(g=>g.types).includes('herbPlot'),
    requirements:Array.from({length:29},(_,i)=>i+2).some(l=>treeRequirements193(l).some(r=>r.type==='herbPlot')),
    latest:updateCatalogEntries().includes('herbPlot')
   };
  },
  fixture(){
   const before=structuredClone(${state});
   before.coins=1400;before.food=321;before.magic=43;before.villageLv=12;before.worldTreeLevel=12;
   before.speed=0;before.savedAt=Date.now();
   const entry=(id,x,paid)=>({id,type:'herbPlot',x,y:4,w:2,h:2,facing:0,level:1,...(paid?{constructionPaid:paid}:{})});
   before.buildings.push(entry(8701,3,780),entry(8702,6));
   before.nextId=9000;
   before.paths=[...new Set([...before.paths,'3,6','6,6'])];
   return before;
  },
  importData(data){
   if(!installSave138(JSON.stringify(data),'テスト'))throw new Error('import failed');
   ${tab}='build';renderUI(true);
   return this.read();
  },
  oldData(data){localStorage.setItem(${saveKey},JSON.stringify(data));},
  read(){
   const s=${state};
   return {coins:s.coins,food:s.food,magic:s.magic,level:s.villageLv,herbs:s.buildings.filter(b=>b.type==='herbPlot').length,
   others:s.buildings.filter(b=>b.type!=='herbPlot').map(b=>[b.id,b.type]).sort(),
   roads:['3,6','6,6'].map(p=>s.paths.includes(p))};
  }
 };`;
 assert.equal(s.split(key).length,2);
 return s.replaceAll('requestAnimationFrame(animate)','0').replace(key,hook+key);
}
(async()=>{
 const contents=process.argv.slice(2).map(f=>testSource(fs.readFileSync(f,'utf8')));
 const rv=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(contents[Number(q.url.slice(1))])});
 await new Promise(r=>rv.listen(0,'127.0.0.1',r));
 const b=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
  for(const [i,blob] of contents.entries()){
   const baseline=i===0;
   const c=await b.newContext(i===2?devices['iPhone 12 Pro']:{viewport:{width:1366,height:850}});
   const p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.goto('http://127.0.0.1:'+rv.address().port+'/'+i,{waitUntil:'domcontentloaded'});
   await p.waitForFunction(()=>window.herbQA);
   const cat=await p.evaluate(()=>herbQA.catalog());
   assert.deepEqual(cat,{catalog:baseline,role:baseline,discovery:baseline,requirements:false,latest:false});
   assert.equal(await p.locator('[data-action=build][data-id=herbPlot]').count(),Number(baseline));
   if(baseline){console.log('Base: offered in build and unlock lists, not a World Tree requirement');await c.close();continue;}
   // Main installation method used by ordinary file imports and backup restore.
   const old=await p.evaluate(()=>herbQA.fixture());const x=await p.evaluate(data=>herbQA.importData(data),old);
   assert.equal(x.herbs,0);assert.equal(x.coins,3030);
   assert.equal(x.food,321);assert.equal(x.magic,43);assert.equal(x.level,12);
   assert.deepEqual(x.roads,[true,true]);
   assert.deepEqual(x.others,old.buildings.filter(b=>b.type!=='herbPlot').map(b=>[b.id,b.type]).sort());
   await p.reload({waitUntil:'domcontentloaded'});
   await p.waitForFunction(()=>window.herbQA);
   assert.deepEqual(await p.evaluate(()=>herbQA.read()),x,'refunded only once, reload preserves other save data');
   // A player updating an old locally saved ranch uses normal startup load.
   await p.evaluate(data=>herbQA.oldData(data),old);
   await p.reload({waitUntil:'domcontentloaded'});
   await p.waitForFunction(()=>window.herbQA);
   assert.deepEqual(await p.evaluate(()=>herbQA.read()),x);
   assert.deepEqual(errors,[]);
   console.log(i===2?'Launcher payload/mobile layout':'Browser','old ranch and imported backup removed two plots; reimbursed 780+850 G; map roads and other buildings unchanged');
   await c.close();
  }
 }finally{await b.close();rv.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
