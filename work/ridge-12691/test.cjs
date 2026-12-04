const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
for(const file of ['out/web.html','out/compact-dev.html']){
 const s=fs.readFileSync(file,'utf8');
 for(const m of s.matchAll(/<script(?:\s[^>]+)?>([\s\S]*?)<\/script>/gi)) if(m[1].trim()) new vm.Script(m[1]);
 assert(s.includes('DLCお楽しみに') && s.includes('drawLockedTown90('));
 assert(!s.includes('window.testShot') && !s.includes('window.readyTown') && !s.includes('FLAT_ART'));
 assert(s.includes(fs.readFileSync('silhouette.txt','utf8')));
 assert(s.includes('1.26.91') && !s.includes('1.26.90'));
 const clip=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
 const code=clip(' function looping(){',' function follow(b){');
 const stage=clip(' function begin(b,manual){',' function skipNow(){');
 const verify=vm.runInNewContext(`
 let state={adventure:{bossLoop:null},battle:null},Se=state;
 const jump={},root={},restore={},back={},document={hidden:false},ready=true,backgroundStepping12651=false;
 let ticket=0,S,shown,autoHide=false,lastMiniKey,lastMiniPaint,scenePhase,screen,lastInput,lastPaint,scrolls=0;
 const mobile={matches:false},panel={scrollIntoView(){scrolls++}},hideLoopJourney12554=b=>b?.repeatRaid===true;
 ${code}
 const belowTown86={onScreen:()=>false,looping,syncWatch,watch,follow:watch,goToTown(){}};
 const allowed=()=>true, unavailable=false,duck=b=>!!b.bossRun12552,encounterArea=()=>({boss:0,biome:'竹'}),ENEMIES=[{name:'boss'}];
 const crewParty=()=>[],who=()=>{},stageLabel=n=>String(n),paintNow=()=>{},resize=()=>{},_e=ENEMIES;
 ${stage}
 state.battle={stage:5,boss:true,bossRun12552:{}};
 state.adventure.bossLoop=5;begin(state.battle,false);
 const boss=!root.hidden&&restore.hidden&&jump.hidden&&scrolls===0;
 watch();restore.onclick();const noFarmingJump=scrolls===0;
 state.battle=null;syncWatch();const between=jump.hidden;
 state.adventure.bossLoop=null;state.battle={stage:6};begin(state.battle,true);
 const manual=!root.hidden&&!restore.hidden&&!jump.hidden&&scrolls===1;
 state.battle={stage:7};begin(state.battle,false);
 const auto=!root.hidden&&!restore.hidden&&scrolls===1;
 state.battle={stage:10,boss:true};begin(state.battle,true);state.battle.bossRun12552={};
 restore.onclick();const stale=scrolls===2;setView();
 const converted=!root.hidden&&restore.hidden&&jump.hidden;
 state.battle={raid:true,repeatRaid:false,raidRun12551:{}};syncWatch();watch();
 const raid=jump.hidden&&scrolls===2;
 state.battle=null;syncWatch();const finished=!jump.hidden;
 JSON.stringify({boss,noFarmingJump,between,manual,auto,stale,converted,raid,finished})
 `);
 assert.deepEqual(Object.entries(JSON.parse(verify)).filter(([,v])=>!v),[]);
 console.log(file, '9 checks pass');
}
