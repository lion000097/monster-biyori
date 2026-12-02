const {chromium}=require('playwright');const fs=require('fs'),http=require('http'),assert=require('node:assert/strict');
const source=fs.readFileSync(process.argv[2]||'game.html','utf8');
const sourceForEdition=source;
const hook=(sourceForEdition.includes('const s_$43=ma,') ? `let rq=null;
window.RANCHQA={
 init(facing,lv){
  od.close();Se.starterGuide='done';renderStarterGuide();
  Se.hour=11;Se.day=Array.from({length:20},(_,i)=>i+1).find(d=>weatherInfo(d).name==='晴れ')||1;Se.speed=1;stopWalkCamera();Be=2.15;
  const site={id:500,type:'ranch',x:6,y:6,level:lv,facing};
  Se.buildings=[site];Se.monsters=[];Se.staff=[];Se.guests=[];Se.paths=[];Se.ponds=[];Se.bridges=[];
  Se.clearedScenery=Array.from({length:225},(_,i)=>keyXY(i%15,Math.floor(i/15)));
  Se.clearedPonds=[...ca];Se.removedDefaultPaths=[...la];Se.stoneTiles={};
  const d=frontPoint('ranch',site.x,site.y,facing,.25,.5,buildingOf(site)).map(Math.floor);
  const road=frontPoint('ranch',site.x,site.y,facing,.25,1.5,buildingOf(site)).map(Math.floor);
  Se.paths=[keyXY(...d),keyXY(...road)];
  const m=makeMonster(100,J.findIndex(s=>s.id==='shirogao'),...d);
  Se.monsters=[m];m.produce=10;Se.materialSupplyRemainders={};m.level=5;
  m.ranchTarget200=site.id;m.ranchGoal200=d;m.path=[];
  Ge=7-U/(2*Be);Ce=7.1-V/(2*Be);
  const stock=Se.stock;rq={m,site,d,stock,first:null,awards:0};
  const old=gatherMaterial211;
  if(!window.ranchTrack){window.ranchTrack=true;gatherMaterial211=function(...args){rq.awards++;rq.first={x:args[0].x,y:args[0].y,phase:Pc.get(args[0])?.phase};return old(...args)};}
 },
 step(delta){const {m,site,d}=rq;
  stepActors(delta);
  const walk=Pc.get(m);
  drawWorld(performance.now());
  return {phase:walk?.phase,drawn:Ot.some(q=>q.monster===m),inside:areaContains(site,m.x+.5,m.y+.5),x:m.x,y:m.y,door:d,
   roof:roofRoomCue12652(m,walk),amount:Se.stock-rq.stock,awards:rq.awards,first:rq.first,target:m.ranchTarget200};
 },
 snapshot(){return D.toDataURL('image/png')}
};` : `let rq=null;
window.RANCHQA={
 init(facing,lv){
  guideDialog.close();state.starterGuide='done';renderStarterGuide();
  state.hour=11;state.day=Array.from({length:20},(_,i)=>i+1).find(d=>weatherInfo(d).name==='晴れ')||1;state.speed=1;stopWalkCamera();zoom=2.15;
  const site={id:500,type:'ranch',x:6,y:6,level:lv,facing};
  state.buildings=[site];state.monsters=[];state.staff=[];state.guests=[];state.paths=[];state.ponds=[];state.bridges=[];
  state.clearedScenery=Array.from({length:225},(_,i)=>keyXY(i%15,Math.floor(i/15)));
  state.clearedPonds=[...DEFAULT_POND_KEYS];state.removedDefaultPaths=[...DEFAULT_PATH_KEYS];state.stoneTiles={};
  const d=frontPoint('ranch',site.x,site.y,facing,.25,.5,buildingOf(site)).map(Math.floor);
  const road=frontPoint('ranch',site.x,site.y,facing,.25,1.5,buildingOf(site)).map(Math.floor);
  state.paths=[keyXY(...d),keyXY(...road)];
  const m=makeMonster(100,SPECIES.findIndex(s=>s.id==='shirogao'),...d);
  state.monsters=[m];m.produce=10;state.materialSupplyRemainders={};m.level=5;
  m.ranchTarget200=site.id;m.ranchGoal200=d;m.path=[];
  cameraX=7-VW/(2*zoom);cameraY=7.1-VH/(2*zoom);
  const stock=state.stock;rq={m,site,d,stock,first:null,awards:0};
  const old=gatherMaterial211;
  if(!window.ranchTrack){window.ranchTrack=true;gatherMaterial211=function(...args){rq.awards++;rq.first={x:args[0].x,y:args[0].y,phase:plotWalks.get(args[0])?.phase};return old(...args)};}
 },
 step(delta){const {m,site,d}=rq;
  stepActors(delta);
  const walk=plotWalks.get(m);
  drawWorld(performance.now());
  return {phase:walk?.phase,drawn:mapPickItems.some(q=>q.monster===m),inside:areaContains(site,m.x+.5,m.y+.5),x:m.x,y:m.y,door:d,
   roof:roofRoomCue12652(m,walk),amount:state.stock-rq.stock,awards:rq.awards,first:rq.first,target:m.ranchTarget200};
 },
 snapshot(){return canvas.toDataURL('image/png')}
};`);
const key='if(document.hidden)backgroundVisibility12651();';
const html=source.replaceAll('requestAnimationFrame(animate)','0').replace(key,hook+key);
(async()=>{const server=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(html)});await new Promise(r=>server.listen(0,'127.0.0.1',r));
const b=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
try{const p=await b.newPage({viewport:{width:1366,height:820}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
await p.goto('http://127.0.0.1:'+server.address().port,{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.RANCHQA);
await p.waitForTimeout(1600);
for(const level of [1,4])for(let facing=0;facing<4;facing++){
 await p.evaluate(([f,l])=>RANCHQA.init(f,l),[facing,level]);
 const data=await p.evaluate(()=>{let use=null,produce=null,done=null,first=true;for(let i=0;i<100;i++){
   const q=RANCHQA.step(.1);
   if(!use&&q.phase==='use'){use={...q,png:RANCHQA.snapshot()};}
   if(q.awards&&!produce){produce={...q,png:RANCHQA.snapshot()};}
   if(!q.target){done=q;break;}
 }return {use,produce,done}});
 assert.ok(data.use?.inside&&data.use.drawn&&!data.use.roof,JSON.stringify({...data,use:{...data.use,png:null}}));
 assert.ok(data.produce?.inside&&data.produce.awards===1&&data.produce.first.phase==='exit');
 assert.ok(data.done.awards===1&&data.done.target==null);
 assert.ok(Math.hypot(data.done.x-data.done.door[0],data.done.y-data.done.door[1])<.01);
 if(level===1)fs.writeFileSync('work-'+facing+'.png',Buffer.from(data.use.png.split(',')[1],'base64'));
 if(level===1&&facing===0)fs.writeFileSync('work-yield.png',Buffer.from(data.produce.png.split(',')[1],'base64'));
 console.log('facing',facing,'level',level,'visible; credited on the plot; exact gate return');
}
assert.deepEqual(errors,[]);
}finally{await b.close();server.close()}})().catch(e=>{console.error(e);process.exit(1)})
