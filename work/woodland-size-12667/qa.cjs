const {chromium}=require('playwright'), fs=require('fs'),http=require('http'),assert=require('node:assert/strict');
const types=['mossySapling','twinBirches','roundBerryTree','woodlandBellTree','windsweptPine','fireflyHollowTree'];
const filenames=['base.html','game.html'];
const compact=process.argv.includes('--compact');
const hook=`window.qaTree={
 get(type,face){
  const image=gardenMapFrame({type},face,true);
  const buf=image.getContext('2d').getImageData(0,0,64,64).data;
  let l=64,t=64,r=0,b=0, rgb=new Set();
  for(let i=0;i<4096;i++) if(buf[i*4+3]){
   if(buf[i*4+3]!==255)throw Error('Unexpected alpha');
   rgb.add(buf.slice(i*4,i*4+3).join(','));
   l=Math.min(l,i%64);r=Math.max(r,i%64+1);t=Math.min(t,i>>6);b=Math.max(b,(i>>6)+1)
  }
  const c=B[type], loaded=state.buildings.find(b=>b.type===type);
  return {l,t,r,b,contact:[...buf.slice(46*64*4,51*64*4)],png:image.toDataURL().split(',')[1],rgb:[...rgb],c:[c.w,c.h,c.unlock,c.cost],loaded:!!loaded}
 },
 ready(){return facilitySheetReady},
 seed(ids){
   state.speed=0;state.hour=13; state.path={}; state.ranchPace1313=true;
   const add=ids.map((type,i)=>({type,x:10+(i%3)*2,y:7+Math.floor(i/3)*3,facing:0,level:1,id:700+i}));
   state.buildings.push(...add);
   save(true);
   return add;
 },
 shots(hour){
   state.speed=0;state.hour=hour;zoom=1.55;
   cameraX=12-VW/(2*zoom); cameraY=8.5-VH/(2*zoom);
   drawWorld(performance.now());
   return canvas.toDataURL().split(',')[1]
 }
};`;
(async()=>{
 const server=http.createServer((req,res)=>{let f=req.url.slice(1);if(!filenames.includes(f)){res.statusCode=404;return res.end()};let h=fs.readFileSync(f,'utf8'); const i=h.lastIndexOf('})();');const hTest=compact ? hook.replace(/\b(state|B|facilitySheetReady|zoom|cameraX|cameraY|VW|VH|canvas)\b/g,k=>({state:'Se',B:'Q',facilitySheetReady:'Il',zoom:'Be',cameraX:'Ge',cameraY:'Ce',VW:'U',VH:'V',canvas:'D'}[k])) : hook;h=h.slice(0,i)+hTest+h.slice(i); res.setHeader('Content-Type','text/html; charset=utf-8');res.end(h)}).listen(0,'127.0.0.1');
 const browser=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 const errors=[], results={}; let page=await browser.newPage({viewport:{width:1400,height:900}});page.on('pageerror',e=>errors.push(e.message)); 
 try{
 for(const f of filenames){
  const href='http://127.0.0.1:'+server.address().port+'/'+f;
  await page.goto(href,{waitUntil:'domcontentloaded'}); await page.waitForFunction(()=>window.qaTree?.ready(),{},{timeout:25000});
  if(f==='base.html'){console.log(await page.evaluate(t=>qaTree.seed(t),types));}
  else for(const t of types) assert((await page.evaluate(t=>qaTree.get(t,0),t)).loaded,'save missing '+t);
  results[f]={};
  for(const [i,t] of types.entries()) for(let face=0;face<4;face++){
   const d=await page.evaluate(([t,face])=>qaTree.get(t,face),[t,face]);
   fs.writeFileSync(f+'-'+i+'-'+face+'.png',Buffer.from(d.png,'base64')); delete d.png;results[f][t+':'+face]=d;
  }
  for(const h of [13,21])fs.writeFileSync(f+'-town-'+h+'.png',Buffer.from(await page.evaluate(h=>qaTree.shots(h),h),'base64'));
 }
 for(const [key,n] of Object.entries(results['game.html'])){
   const a=results['base.html'][key];
   console.log(key, a.r-a.l,a.b-a.t,'→',n.r-n.l,n.b-n.t);
   assert(n.r-n.l>=a.r-a.l+6 && n.b-n.t>=a.b-a.t+4);
   assert(n.l>=2&&n.r<=63&&n.t>=1&&n.b===a.b);
   assert.deepEqual(n.c,a.c);
   assert.deepEqual(n.contact,a.contact);
   assert(n.rgb.every(x=>a.rgb.includes(x)));
 }
 assert.deepEqual(errors,[]); fs.writeFileSync('results.json',JSON.stringify(results,null,2));
 }finally{await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
