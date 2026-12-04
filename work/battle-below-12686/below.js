// Both the native battle and the illustrated journey share one slot below the town.
// A departure may scroll once. Repaint, resize and repeat runs never move the camera.
const belowTown86=(()=>{
 const panel=$('battlePanel'),news=$('mobileNews12521'),layout=document.querySelector('main.layout');
 const map=document.querySelector('.world-shell'),mobile=matchMedia('(max-width:780px), (max-width:960px) and (hover:none) and (pointer:coarse)');
 news.before(panel);
 const jump=document.createElement('button');
 jump.type='button';jump.className='small-button secondary';jump.textContent='戦闘を見る';
 news.querySelector('header strong').after(jump);
 const town=document.createElement('button');
 town.type='button';town.className='small-button secondary return86';town.textContent='街に戻る';
 panel.querySelector('.battle-caption').append(town);
 let ticket=0;
 function onScreen(){
  const r=panel.getBoundingClientRect(),box=mobile.matches?layout.getBoundingClientRect():{top:0,bottom:innerHeight};
  return r.bottom>box.top+36&&r.top<box.bottom-36;
 }
 function goToTown(){
  ++ticket;
  if(mobile.matches){mobileSetPane12521('map');layout.scrollTop=0}
  else window.scrollTo({top:Math.max(0,scrollY+map.getBoundingClientRect().top-90),behavior:'instant'});
 }
 function watch(){
  ++ticket;
  if(mobile.matches)mobileSetPane12521('map');
  panel.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
 }
 function follow(b){
  const id=++ticket;
  if(!b||hideLoopJourney12554(b)||b.raidRun12551||b.bossRun12552||document.hidden||backgroundStepping12651)return;
  requestAnimationFrame(()=>{
   if(id!==ticket||state.battle!==b||document.hidden||hideLoopJourney12554(b)||b.bossRun12552||b.raidRun12551)return;
   if(document.querySelector('dialog[open]:not(#bossJournal)'))return;
   watch();
  });
 }
 jump.onclick=watch;town.onclick=goToTown;
 document.querySelector('[data-mobile-dock12521="map"]').addEventListener('click',goToTown);
 return {panel,layout,watch,follow,goToTown,onScreen,mobile};
})();
