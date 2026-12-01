const {chromium}=require('playwright');
const path=require('path'),url=require('url'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:path.resolve('chrome-headless-shell-linux64/chrome-headless-shell'),args:['--no-sandbox']});
 try{
  const c=await b.newContext({offline:true}),p=await c.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(url.pathToFileURL(path.resolve(process.argv[2],'game.html')).href,{waitUntil:'domcontentloaded',timeout:60000});
  await p.waitForFunction(()=>document.title.includes('1.26.58')&&document.querySelector('#game')?.getContext('2d').getImageData(400,400,1,1).data[3]===255&&!!document.querySelector('#mapTerrainUndo12658'),null,{timeout:75000});
  assert.deepEqual(errors,[]);console.log('Packaged launcher decoded and rendered offline');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
