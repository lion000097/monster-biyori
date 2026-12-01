// The compact placement panel is view-only, never part of a ranch save.
const mobileBuildBar12646=$('mobileBuildBar12646'), mobileBuildDrawer12646=$('mobileMenu12521');
const mobileBuildPlace12646=mobileBuildBar12646.querySelector('[data-mobplace12646]');
const mobileBuildHint12646=mobileBuildBar12646.querySelector('output');
let mobileBuildOrigin12646=null;
const mobileCompactChoice12646=()=>!!(MEDIA?.matches&&mobileBuildOrigin12646&&
  mobileBuildOrigin12646.ranch===STATE&&BUILD===mobileBuildOrigin12646.type);
const mobileCompact12646=()=>mobileCompactChoice12646()&&PANE==='map';
function mobileBuildPaint12646(){
  const active=mobileCompact12646();
  document.body.toggleAttribute('data-mobile-build12646',active);
  mobileBuildBar12646.hidden=!active;
  if(!active)return;
  const armed=entranceTapMatches1258(TAP,entranceTapIdentity1258());
  mobileBuildPlace12646.disabled=!armed;
  for(const key of mobileBuildBar12646.querySelectorAll('[data-mobface12646]'))
    key.setAttribute('aria-pressed',String(+key.dataset.mobface12646===FACING));
  const detail=armed?$('facingRoadStatus').textContent.split(' · ')[0]:'地図で置く場所をタップ';
  if(mobileBuildHint12646.textContent!==detail)mobileBuildHint12646.textContent=detail;
}
const mobilePaneBase12646=mobileSetPane12521;
mobileSetPane12521=function(...args){mobilePaneBase12646(...args);mobileBuildPaint12646();};
const mobileEntranceBase12646=syncEntranceRoadPicker1258;
syncEntranceRoadPicker1258=function(...args){mobileEntranceBase12646(...args);mobileBuildPaint12646();};
const mobileTouchCommitBase12646=entranceTouchCommit1258;
entranceTouchCommit1258=function(event){const placeNow=mobileTouchCommitBase12646(event);mobileBuildPaint12646();return placeNow;};
const mobilePaintUiBase12646=renderUI;
renderUI=function(...args){
  if(mobileBuildOrigin12646&&(mobileBuildOrigin12646.ranch!==STATE||mobileBuildOrigin12646.type!==BUILD))
    mobileBuildOrigin12646=null;
  return mobilePaintUiBase12646(...args);
};
document.addEventListener('click',event=>{
  if(!MEDIA?.matches||PANE!=='menu'||!(event.target instanceof Element))return;
  const choice=event.target.closest('[data-action="build"][data-id]');
  if(!choice||choice.disabled||!mobileBuildDrawer12646.contains(choice)||
     !STATE||GUIDE.has(STATE.starterGuide)||choice.dataset.id===BUILD)return;
  mobileBuildOrigin12646={ranch:STATE,type:choice.dataset.id,drawer:mobileBuildDrawer12646.scrollTop,
    list:$('tabBody').scrollTop};
},true);
mobileBuildBar12646.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if(!button||!mobileCompact12646())return;
  if(button.hasAttribute('data-mobcancel12646')){
    const origin=mobileBuildOrigin12646;
    mobileBuildOrigin12646=null;
    $('buildMode').querySelector('[data-action="cancelBuild"]')?.click();
    mobileSetPane12521('menu');
    // Reopening happens before restoring scroll, so a hidden drawer cannot clamp it to zero.
    mobileBuildDrawer12646.scrollTop=origin.drawer;
    $('tabBody').scrollTop=origin.list;
    mobileBuildDrawer12646.querySelector('.tab[data-tab="build"]')?.focus({preventScroll:true});
    return;
  }
  if(button.hasAttribute('data-mobplace12646')){
    if(!entranceTapMatches1258(TAP,entranceTapIdentity1258()))return;
    const {x,y}=TAP;
    if(!unlocked(x,y)){toast('施設は解放済みの土地にしか置けないよ','error');return;}
    place(BUILD,x,y);
    mobileBuildPaint12646();
    return;
  }
  if(button.hasAttribute('data-mobface12646')){
    const mark=TAP, direction=+button.dataset.mobface12646;
    setFacilityFacing(facingSelection(),direction);
    if(mark&&BUILD===mark.type)TAP={...entranceTapIdentity1258(),x:mark.x,y:mark.y};
    syncEntranceRoadPicker1258();
  }
});
// The mobile news drawer hides the full battle canvas. Only paint it when the
// player can actually see it or when its pixels feed the visible map journey.
const battleVisibleBase12646=drawBattle;
drawBattle=function(now){
  if(MEDIA?.matches&&PANE!=='news'&&
     (PANE!=='map'||$('journeyMap12554').hidden))return;
  return battleVisibleBase12646(now);
};
// Keep the camera responsive: a pinch can deliver several updates per frame
// and none needs to rebuild the facilities drawer or the resource HUD.
let mobileZoomRefresh12646=0;
function finishCameraZoom12646(){
  if(!MEDIA?.matches){renderUI(false);return;}
  clearTimeout(mobileZoomRefresh12646);
  mobileZoomRefresh12646=setTimeout(()=>{mobileZoomRefresh12646=0;if(STATE&&(PANE==='map'||PANE==='tools'))renderUI(false);},140);
}
