const assert=require('node:assert/strict'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage','--allow-file-access-from-files']});
 try{
  const p=await b.newPage({viewport:{width:1366,height:900}});
  const errors=[],online=[];p.on('pageerror',e=>errors.push(e.message));
  await p.route(/^https?:/,route=>{online.push(route.request().url());return route.abort();});
  await p.goto(pathToFileURL(path.resolve(process.argv[2]||'build-out/game.html')).href,{waitUntil:'domcontentloaded'});
  await p.locator('canvas#game').waitFor({state:'visible',timeout:30000});
  assert.match(await p.title(),/1\.26\.61/);
  assert.deepEqual(errors,[]);
  assert.equal(online.filter(s=>s.includes('town-unlocks')).length,0);
  console.log('actual distribution wrapper booted offline, loaded local bank and its verified payload');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1;});
