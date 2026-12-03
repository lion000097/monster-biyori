const fs=require('fs'),{chromium}=require('playwright'),path=require('path');
(async()=>{const br=await chromium.launch({executablePath:process.env.CHROME,args:['--no-sandbox','--disable-dev-shm-usage']});
try {
for(let [variant,w,h] of [['web',1280,720],['compact-dev',390,844]]){
 const p=await br.newPage({viewport:{width:w,height:h}}),errors=[];
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(0,115))});
 const src=fs.readFileSync('out/'+variant+'.html','utf8');
 const file='out/qa-'+variant+'.html';
 let hook=`window.check83=(n,loop=false)=>{
  const ranch=state,st=n%5===0;stopStarterGuide();ranch.speed=4;ranch.adventure.auto=false;ranch.adventure.stage=loop?n+1:n;ranch.adventure.bossLoop=loop?n:null;ranch.adventure.cooldown=0;ranch.battle=null;delete ranch.adventure.bossRun12552;selectedBattleStage=loop?n:0;
  ranch.monsters.slice(0,3).forEach((m,i)=>{m.lv=115;m.kind=[40,2,1][i];m.shiny=i===0});ranch.party=ranch.monsters.slice(0,3).map(m=>m.id);startAdventure({manual:true});
  if(!S||S.stage!==n||!shown||adventureSpeed12554()!==(loop?4:1))throw Error('start '+n);
  let j=journey12554.get(S.b),states=[],seen=new Set(),fights=0,ph='',saved=false;
  if(loop&&(j||!S.loop))throw Error('loop '+n);
  for(let i=0;i<1100&&S.win===null;i++){
   const phase=S.cut>=0?'cut':j?.phase||'fight';
   if(phase!==ph){ph=phase;states.push(ph);paintNow();if(phase==='meet')fights++}
   if(S.cut>2&&!saved){paintNow();if(!S.panel||S.panel.name!==S.bossName)throw Error('intro '+n);saved=true}
   if(S.event&&!seen.has(S.b.round)){let r=S.event;seen.add(S.b.round);if(S.b.round<=3){let old=r.at;for(let t of [.55,1.37,1.60]){r.at=S.t-t;paintNow()}r.at=old}}
   runFastBattle199(.12)
  }
  if(S.win===null||saved!==(!loop&&st)||fights!==(loop?0:st?1:2)||!loop&&!states.includes('chest'))throw Error(n+' '+states+' '+S.win);
  S.outAt=performance.now()-100;paintNow();if(scenePhase!=='result')throw Error('result');
  S.outAt-=4000;draw(performance.now());if(S||!root.hidden)throw Error('close');
  ranch.speed=0;ranch.adventure.bossLoop=null;return n
 };window.checkReady83=()=>ready;`;
 if(w===390){for(let [a,b] of Object.entries({state:'Se',selectedBattleStage:'go',journey12554:'Ud'}))hook=hook.replaceAll(new RegExp('\\b'+a+'\\b','g'),b)}
 const needle='return {begin,openTurn,hit,reply,finish';
 fs.writeFileSync(file,src.replace(needle,()=>hook+needle));await p.goto('file://'+path.resolve(file),{timeout:75000,waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.checkReady83?.(),null,{timeout:45000});
 for(let i=1;i<=75;i++){await p.evaluate(i=>{check83(i);if(i%5===0)check83(i,true)},i);if(i%15===0)console.log(variant,i)}
 if(errors.length)throw Error(errors.length+' errors');console.log('PASS',variant);await p.close()
}
}finally{await br.close()}})()
