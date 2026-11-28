const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const release=process.argv[2];
if(!release)throw Error('Supply the 1.26.1 release directory.');
const dir=path.resolve(release), html=fs.readFileSync(path.join(dir,'launcher-game.html'));
async function main(){
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||chromium.executablePath(),headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 for(const mode of ['ZIP','cold-offline','cached']){
  const w=mode==='ZIP'?1250:390; const c=await b.newContext({viewport:{width:w,height:844},hasTouch:w<600});
  const page=await c.newPage(),errors=[],requests=[];page.on('pageerror',e=>errors.push(String(e)));page.on('request',r=>requests.push(r.url()));
  const url=mode==='ZIP'?pathToFileURL(path.join(dir,'launcher-game.html')).href:'https://qa.biyori.test/game.html';
  if(mode!=='ZIP')await page.route('**/*',r=>{
    const u=new URL(r.request().url()),name=u.pathname.split('/').at(-1);
    if(u.hostname==='qa.biyori.test'&&name==='game.html')return r.fulfill({body:html,contentType:'text/html;charset=utf-8'});
    if(mode==='cached'&&u.hostname==='qa.biyori.test'&&name==='town-terrain-1.26.1.js')return r.fulfill({body:fs.readFileSync(path.join(dir,name)),contentType:'text/javascript'});
    return r.abort();
  });else await page.route('https://**/*',r=>r.abort());
  await page.goto(url,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>document.title.includes('1.26.1')&&document.querySelector('[data-id="brick"]'),null,{polling:100,timeout:50000});
  const item=await page.locator('[data-id="brick"]').first().textContent();assert(item.includes('500G'),item);
  const store=()=>page.evaluate(()=>new Promise(resolve=>{
   const req=indexedDB.open('monster_biyori_town_art',1);
   req.onerror=()=>resolve([]);req.onsuccess=()=>{const db=req.result;if(!db.objectStoreNames.contains('banks')){db.close();resolve([]);return}
     const t=db.transaction('banks'),g=t.objectStore('banks').getAll();g.onsuccess=()=>{db.close();resolve(g.result.filter(x=>x?.materials).map(x=>x.materials.length))};};
  }));
  if(mode!=='cold-offline'){for(let j=0;j<50;j++){if((await store()).length)break;await new Promise(r=>setTimeout(r,100))}}
  const art=await store();
  if(mode==='ZIP'||mode==='cached')assert(art.length,'missing cached terrain bank '+mode);
  if(mode==='cached'){
    await page.unroute('**/*');
    await page.route('**/*',r=>r.request().url()===url?r.fulfill({body:html,contentType:'text/html;charset=utf-8'}):r.abort());
    await page.reload({waitUntil:'domcontentloaded'});
    await page.waitForFunction(()=>document.title.includes('1.26.1')&&document.querySelector('[data-id="brick"]'),null,{polling:100,timeout:50000});
    assert((await store()).length);
  }
  await page.locator('[data-id="brick"]').first().evaluate(el=>el.click());
  assert.match(await page.locator('#tileTag').textContent(),/500G/);
  const pixels=await page.evaluate(()=>{const el=document.querySelector('#game'),d=el.getContext('2d').getImageData(0,0,el.width,el.height).data,s=new Set();for(let i=0;i<d.length;i+=32)s.add([d[i],d[i+1],d[i+2]].join(','));return s.size});
  assert(pixels>100);
  assert.deepEqual(errors,[]);console.log(mode,'colors',pixels,'bank',art.length,'errors',errors.length);
  await c.close();
 }
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
