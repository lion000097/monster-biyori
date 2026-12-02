const assert=require('node:assert/strict'), fs=require('node:fs'),http=require('node:http');
const {chromium}=require('playwright');
const source=fs.readFileSync(process.argv[2]||'preview.html','utf8');
const key='if(document.hidden)backgroundVisibility12651();';
const rawHook=`window.QV={
 wipe(){
  document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  state.starterGuide='done';renderStarterGuide();
  state.buildings=[];state.staff=[];state.monsters=[];state.guests=[];
  state.clearedScenery=Array.from({length:110},(_,i)=>keyXY(i%11,Math.floor(i/11)));
  state.paths=[];state.removedDefaultPaths=[...DEFAULT_PATH_KEYS];state.clearedPonds=[...DEFAULT_POND_KEYS];
  state.ponds=[];state.bridges=[];state.zones=[0];state.stoneTiles={};state.hour=12;
 },
 run(){
  this.wipe();
  state.paths=[...Array.from({length:8},(_,i)=>[i+1,2]),[1,3],[8,3],[1,4],[8,4]].map(([x,y])=>keyXY(x,y));
  const direct=pathTo(1,4,8,4),paved=guestRoadRoute12664(1,4,8,4);
  const allPaved=paved.every(p=>residentRoad(...p));
  state.paths.push('0,2');
  const gate=visitorEntry101([8,4],true,3);
  const inside={x:8,y:4,entrySide:3,entered211:true};
  beginReturn212(inside);
  const departure=inside.route212.slice();
  let complete=false;
  for(let i=0;i<100&&!complete;i++)complete=walkGuest212(inside,.3);
  const returning={x:8,y:4,entrySide:3,entered211:true};
  beginReturn212(returning);
  state.ponds=['8,3'];state.paths=state.paths.filter(p=>p!=='8,3');
  let rerouteComplete=false,avoidsCut=false;
  for(let i=0;i<160&&!rerouteComplete;i++){
    rerouteComplete=walkGuest212(returning,.3);
    if(i===0)avoidsCut=!returning.route212.some(p=>p[0]===8&&p[1]===3);
  }
  state.ponds=[];state.paths=state.paths.filter(p=>p!=='4,2').concat('8,3');
  const gap=guestRoadRoute12664(1,4,8,4),gapCount=gap.filter(p=>!residentRoad(...p)).length;
  state.paths=[];
  const grass=guestRoadRoute12664(1,4,8,4);
  const offroad=visitorEntry101([8,4],true,3);
  this.wipe();
  const bridge={type:'archBridge',x:3,y:5,axis:'x'};
  state.bridges=[bridge];state.paths=['0,5','1,5','2,5','6,5','7,5','8,5'];
  state.ponds=Array.from({length:10},(_,i)=>keyXY(4,i)).concat(['3,5','5,5']);
  const connected=guestRoadRoute12664(1,5,8,5);
  const bridgeRoad=connected.every(p=>residentRoad(...p));
  state.paths=state.paths.filter(k=>k!=='6,5');
  const cut=guestRoadRoute12664(1,5,8,5);
  this.wipe();
  const shop={type:'shop',id:999,x:5,y:4,w:2,h:2,facing:0,level:1};
  state.buildings=[shop];state.paths=Array.from({length:7},(_,i)=>keyXY(i,6));
  state.nextVisitorSide=3;state.villageLv=4;state.coins=10000;state.fame=0;state.economy.income=0;state.shopStats211.customers=15;
  state.materialStock211=MATERIALS211.map((_,i)=>i===0?50:0);state.stock=50;
  const rand=Math.random;Math.random=()=>0;
  try{visitTick(false);}finally{Math.random=rand;}
  const guest=state.guests[0];
  if(!guest)throw Error('no new visitor');
  const shopRoute=guest.shopPath200.slice(),shopGoal=[guest.shopX200,guest.shopY200];
  const shopRoad=shopRoute.every(p=>residentRoad(...p));
  let receipt=false;
  for(let i=0;i<160;i++){
    animateGuest212(guest,.25);
    if(guest.checkedOut211){receipt=true;break;}
    if(guest.gone212)break;
  }
  return {direct,paved,allPaved,gate,departure,complete,rerouteComplete,avoidsCut,gapCount,grass,offroad,connected,bridgeRoad,cut,shopRoute,shopRoad,shopGoal,receipt,earned:state.economy.income,correctDoor:entranceRoads(shop).some(p=>keyXY(...p)===keyXY(...shopGoal))};
 }
};`;
const compact=source.includes('const s_$43=ma,');
const hook=compact?rawHook.replace(/\b(state|DEFAULT_PATH_KEYS|DEFAULT_POND_KEYS|MATERIALS211)\b/g,key=>({state:'Se',DEFAULT_PATH_KEYS:'la',DEFAULT_POND_KEYS:'ca',MATERIALS211:'Ai'})[key]):rawHook;
assert.equal(source.split(key).length,2);
const html=source.replaceAll('requestAnimationFrame(animate)','0').replace(key,hook+key);
(async()=>{
 const srv=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(html);});
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const b=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
  const page=await b.newPage({viewport:{width:1366,height:850}}),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:'+srv.address().port,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.QV);
  const out=await page.evaluate(()=>QV.run());
  assert.equal(out.direct.length,7);
  assert.ok(out.paved.length>out.direct.length&&out.allPaved&&out.paved.at(-1)[0]===8);
  assert.equal(out.gate.side,3);assert.deepEqual(out.gate.path[0],[0,2]);
  assert.deepEqual(out.departure.at(-1),[out.gate.x,out.gate.y]);
  assert.equal(out.complete,true);assert.ok(out.rerouteComplete&&out.avoidsCut);assert.equal(out.gapCount,1);
  assert.equal(out.grass.length,7);assert.equal(out.offroad.side,3);
  assert.ok(out.connected.some(p=>p[0]===4&&p[1]===5)&&out.bridgeRoad);
  assert.deepEqual(out.cut,[]);
  assert.ok(out.shopRoute.length&&out.shopRoad&&out.receipt&&out.earned>0&&out.correctDoor,JSON.stringify(out));
  assert.deepEqual(errors,[]);
  console.log('Connected road preferred over grass shortcut; grass fallback; gate and exit; correct bridge axis, disconnected bridge not used; actual shop entry, visit and sale',JSON.stringify(out));
 }finally{await b.close();srv.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
