const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const root=__dirname;
const file=f=>fs.readFileSync(path.join(root,f),'utf8');
const marker='if(didLoad&&maySave12556()&&localStorage.getItem(SAVE_KEY)===null)save(true);';
const fixture=file('fixture.js')+'\n'+file('checks-in-game.js');
const [baseline,candidate,oldSaveSource]=process.argv.slice(2);
if(!baseline||!candidate)throw Error('Provide the baseline and candidate HTML paths. An earlier HTML for a save compatibility test is optional.');
const sources=oldSaveSource?[baseline,candidate,oldSaveSource]:[baseline,candidate];
const pages=sources.map(f=>fs.readFileSync(f,'utf8').replace(marker,()=>marker+'\n'+fixture));
async function main(){
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH || chromium.executablePath(),headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const errors=[];
 async function open(n,save){
  const context=await browser.newContext({viewport:{width:1300,height:900}});
  const page=await context.newPage();page.on('pageerror',e=>errors.push(String(e)));
  await page.addInitScript(start=>{
    let n=82455168;Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);
    window.requestAnimationFrame=()=>0;window.confirm=()=>true;
    if(start)localStorage.setItem(start.key,start.value);
  },save??null);
  await page.route('http://town-review.test/**',r=>r.request().url().endsWith('/game.html')?r.fulfill({body:pages[n],contentType:'text/html; charset=utf-8'}):r.fulfill({status:204}));
  await page.goto('http://town-review.test/game.html',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>typeof window.reviewScene==='function',null,{timeout:45000,polling:75});
  return {page,context};
 }
 try{
  const first=await open(pages.length>2?2:0,null);await first.page.evaluate(()=>{window.reviewScene()});
  const snapshot=await first.page.evaluate(()=>window.reviewExport());await first.context.close();
  const results=[];
  for(const n of [0,1]){
    const {page,context}=await open(n,snapshot);
    const result=await page.evaluate(()=>window.reviewChecks());
    results.push(result);await context.close();
  }
  const [a,b]=results;
  assert.equal(a.loaded,true);assert.equal(b.loaded,true);
  assert.equal(a.pure,true);assert.equal(b.pure,true);
  for(const field of ['initial','tiles','outcomes','removed','stateAfter'])assert.deepEqual(a[field],b[field],field);
  assert.deepEqual(b.removed.map(r=>r.slice(0,3)),[['stone',20,null],['tree',35,null]]);
  assert.deepEqual(b.outcomes.map(o=>o.cost),[0,0,0,300,0]);
  assert.equal(b.waterfrontSamples,64);assert.equal(b.thresholdSamples,192);assert.equal(b.seasonSamples,12);assert.equal(b.joins.masks,768);
  assert.equal(b.joins.failed,0,JSON.stringify(b.joins.failures));
  assert.deepEqual(errors,[]);
  const report={base:'1.25.99',source:'2be3ce4a38de0a8f529952622c140eb0fb97057a',oldSaveVersion:(pages[2]??pages[0]).match(/<title>[^<]*?Ver\.([\d.]+)/)[1],
   baselineSaveLoaded:true,identicalLogicalCells:b.tiles.length,renderKeptState:b.pure,
   rowEdits:b.outcomes.map(o=>({action:o.mode,tiles:o.cells.length,cost:o.cost})),clear:b.removed,
   masks:b.joins.masks,seamSamples:b.joins.samples,seamFailures:b.joins.failed,seasonBiomeSamples:b.seasonSamples,
   thresholdSamples:b.thresholdSamples,waterfrontSamples:b.waterfrontSamples,errors,oldSaveSha:crypto.createHash('sha256').update(snapshot.value).digest('hex')};
  console.log(report);
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
