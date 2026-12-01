// Track only time in this still-live game document. Never restore this clock
// from a saved date. Browsers may freeze hidden tabs entirely, so collect any
// missing elapsed time once they resume. Only one tab may own the save.
let hiddenMark12651=null, catchMark12651=null, debt12651=0, ranch12651=null, speed12651=0;
let interval12651=0, catchTimer12651=0, earnedSinceSave12651=0;
var backgroundStepping12651=false;

function resetBackground12651(){
  hiddenMark12651=catchMark12651=null;debt12651=0;ranch12651=null;speed12651=0;
  earnedSinceSave12651=0;
  if(interval12651)clearInterval(interval12651);
  if(catchTimer12651)clearTimeout(catchTimer12651);
  interval12651=catchTimer12651=0;
}

function accrueBackground12651(now=performance.now()){
  if(hiddenMark12651===null)return;
  debt12651+=Math.max(0,now-hiddenMark12651)/1000;
  hiddenMark12651=now;
}

function backgroundAllowed12651(){
  return RANCH&&ranch12651===RANCH&&speed12651>0&&speed12651===RANCH.speed
    &&!RANCH.unreadableProtect214&&!PAGEAWAY&&maySave12556();
}

function backgroundStep12651(dt){
  advanceExpeditionClock(dt);
  advanceRequestClock(dt);
  ACCUM+=dt*RANCH.speed/16;
  while(ACCUM>=1){tick(false);ACCUM-=1;}
  const speed=Math.min(4,RANCH.speed), steps=Math.ceil(speed);
  townSpeechMs+=dt*1000;
  for(let i=0;i<steps;i++)stepActors(dt*speed/steps);
  stepPostRainHops(dt*speed);
  ANIMTIME+=dt*speed*1000;
  runFastBattle199(dt);
}

function drainBackground12651(){
  if(!backgroundAllowed12651()){resetBackground12651();return;}
  const deadline=performance.now()+7;
  backgroundStepping12651=true;
  try{
    // Use the same systems and speed caps as the foreground. Yield between
    // batches; don't redraw the town or replay old toasts.
    // No layout edits occur inside this synchronous batch. Reuse the map
    // snapshot for route checks until control is yielded to the player.
    GRID.run(()=>{
      while(debt12651>.00001){
        const step=Math.min(debt12651,.1);
        debt12651-=step;earnedSinceSave12651+=step;
        backgroundStep12651(step);
        if(performance.now()>=deadline)break;
      }
    },[]);
    if(earnedSinceSave12651>=10){save(true);earnedSinceSave12651=0;}
  }finally{backgroundStepping12651=false;}
}

function catchUpVisible12651(){
  catchTimer12651=0;
  if(document.hidden||PAGEAWAY)return;
  const now=performance.now();
  if(catchMark12651!==null)debt12651+=Math.max(0,now-catchMark12651)/1000;
  catchMark12651=now;
  drainBackground12651();
  if(debt12651>.00001){catchTimer12651=setTimeout(catchUpVisible12651,0);return;}
  FRAME=performance.now();MOTION=0;
  if(earnedSinceSave12651>0&&backgroundAllowed12651())save(true);
  resetBackground12651();
  if(RANCH&&!PAGEAWAY&&!LOST){renderUI(true);updateBattleStats();}
}

function backgroundVisibility12651(){
  FRAME=performance.now();MOTION=0;
  if(!RANCH||PAGEAWAY||!maySave12556()){resetBackground12651();return;}
  if(document.hidden){
    if(hiddenMark12651!==null)return;
    if(catchTimer12651){clearTimeout(catchTimer12651);catchTimer12651=0;}
    if(catchMark12651!==null){
      debt12651+=Math.max(0,performance.now()-catchMark12651)/1000;
      catchMark12651=null;
    }
    if(ranch12651!==RANCH||speed12651!==RANCH.speed)resetBackground12651();
    ranch12651=RANCH;speed12651=RANCH.speed;
    save(true);
    if(speed12651<=0||RANCH.unreadableProtect214){resetBackground12651();return;}
    hiddenMark12651=performance.now();
    interval12651=setInterval(()=>{
      accrueBackground12651();
      drainBackground12651();
    },2000);
  }else{
    if(hiddenMark12651===null)return;
    accrueBackground12651();
    hiddenMark12651=null;
    if(interval12651)clearInterval(interval12651);
    interval12651=0;
    if(debt12651>2)$('autoLabel').textContent='⏳ タブを開いていた間の進行を反映中';
    catchUpVisible12651();
  }
}

function backgroundPageAway12651(){
  resetBackground12651();
  PAGEAWAY=true;
  save(true);
}
