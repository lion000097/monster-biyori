const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex');
const probe=';window.__worldTreeMoveQA=(src,arg)=>eval("("+src+")")(arg);';
const prepare=(s)=>s.replace(/(\}\)\(\);\s*<\/script>\s*<\/body>)/,probe+'$1');
(async()=>{
const root=path.resolve(process.argv[2]), rec=JSON.parse(fs.readFileSync(path.join(root,'releases/1.26.36/checked.json')));
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
try{
 for(const compact of [false,true]){
 const ctx=await browser.newContext({offline:true,viewport:{width:1440,height:900}});
 const page=await ctx.newPage();
 const errors=[]; page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>d.accept());
 if(compact) await page.addInitScript(({probe})=>{
   const write=Document.prototype.write;
   Document.prototype.write=function(s){if(s.includes("GAME_APP_VERSION='1.26.36'")){
    window.__captureGame=s;
    s=s.replace(/(\}\)\(\);\s*<\/script>\s*<\/body>)/,probe+'$1');
   }return write.call(this,s)};
 },{probe});
 const file=path.join(root,compact?'offline/game.html':'game.html');
 if(compact)assert.equal(sha(fs.readFileSync(file)),rec.launcher_sha256);
 else {
  const raw=fs.readFileSync(file,'utf8');
  assert.equal(sha(raw),rec.web_sha256);
  const temp=path.join(root,'qa-web.html'); fs.writeFileSync(temp,prepare(raw));
 }
 await page.goto(pathToFileURL(compact?file:path.join(root,'qa-web.html')).href,{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>!!window.__worldTreeMoveQA,{},{timeout:30000});
 if(compact)assert.equal(sha(await page.evaluate(()=>window.__captureGame)),rec.launcher_expected_game_sha256);
 const names={state:'Se',ZONES:'ve',MIN_X:'B',MIN_Y:'j',W:'T',H:'I',moveMode:'Ae'};
 function ev(fn,arg){
  let s=fn.toString();
  if(compact)s=s.replace(/\b(state|ZONES|MIN_X|MIN_Y|W|H|moveMode)\b/g,k=>names[k]);
  return page.evaluate(([s,arg])=>window.__worldTreeMoveQA(s,arg),[s,arg]);
 }
 await ev(()=>{state.speed=0;state.starterGuide='done';state.zones=ZONES.map((_,i)=>i);state.coins=20000;});
 const rows=[];
 for(const kind of ['tree','stone']){
  const test=await ev(kind=>{
   const b=state.buildings.find(e=>e.type==='worldtree');
   state.buildings=[b];state.paths=[];state.ponds=[];b.facing=0;
   for(let x=MIN_X+1;x+6<W;x++)for(let y=MIN_Y+1;y+6<H;y++){
    if(Math.abs(b.x-x)<7&&Math.abs(b.y-y)<7)continue;
    if(sceneryAt(x+5,y+5)!==kind||sceneryAt(x+3,y+6)||isPond(x+3,y+6))continue;
    for(let a=0;a<6;a++)for(let c=0;c<6;c++)if(a!==5||c!==5)state.clearedScenery.push((x+a)+','+(y+c));
    state.paths.push((x+3)+','+(y+6));
    return {x,y,oldX:b.x,oldY:b.y,id:b.id,level:b.level};
   }
  },kind);
  assert(test);
  const r=await ev(({x,y,id})=>{
   const b=state.buildings.find(e=>e.id===id);
   startMoving(id);
   const blockedBefore=canMoveWorldTree195(x,y)===false&&canBuild(x,y,id,true,'worldtree')===false;
   const coins=state.coins;
   moveBuilding(x,y);
   const unchanged=[b.x,b.y,sceneryAt(x+5,y+5),!!moveMode,state.coins===coins];
   clearScenery(x+5,y+5);
   const clearValid=canMoveWorldTree195(x,y)&&canBuild(x,y,id,true,'worldtree');
   moveBuilding(x,y);
   return {blockedBefore,unchanged,clearValid,after:[b.x,b.y,b.id,b.level,sceneryAt(x+5,y+5),!!moveMode]};
  },test);
  assert.deepEqual(r,{blockedBefore:true,unchanged:[test.oldX,test.oldY,kind,true,true],clearValid:true,after:[test.x,test.y,test.id,test.level,null,false]});
  rows.push({kind,...r});
 }
 assert.match(await page.title(),/1\.26\.36/);
 assert.deepEqual(errors,[]);
 console.log(JSON.stringify({edition:compact?'offline-zip':'web',rows}));
 await ctx.close();
 }
}finally{await browser.close()}
})().catch(err=>{console.error(err);process.exit(1)});
