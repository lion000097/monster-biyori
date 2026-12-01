// Store at most two terrain inverses in the existing map-edit history.
// Keep the normal single-action behavior for decoration edits.
function terrainUndoEntry12658(e){
  return !!(e&&(e.terrain||e.clearTile||e.bridge||e.plankRow));
}
function consumeMapUndo12658(){
  mapUndo1258=mapUndo1258?.previous||null;
}
function undoClear12658(e){
  const {x,y,key}=e.clearTile;
  const current=undoSurface1258(x,y);
  if(current.b||current.bridge||isPath(x,y)||isPond(x,y))
    return undoError1258('その場所は使われているため、今は元に戻せないよ');
  if(!unlocked(x,y)||!sameUndoSurface1258(e.clearTile,current,false)||!state.clearedScenery.includes(key))
    return undoError1258('地形が変わったため、整地を元に戻せません',true);
  if(occupiedUndo1258(x,y))
    return undoError1258('仲間が離れてから、もう一度試してね');
  const gold=e.gold;
  if(!Number.isSafeInteger(gold)||gold<=0||!Number.isSafeInteger(state.coins+gold)||!(state.economy?.expense>=gold))
    return undoError1258('支払い記録が変わったため、元に戻せません',true);
  if(state.villageLv!==e.treeLevel||!Number.isFinite(e.xp)||e.xp<0||state.villageXp+1e-8<e.xp)
    return undoError1258('世界樹の進み具合が変わったため、整地を元に戻せません',true);
  const old={clearedScenery:state.clearedScenery,coins:state.coins,xp:state.villageXp,expense:state.economy.expense,savedAt:state.savedAt};
  state.clearedScenery=state.clearedScenery.filter(k=>k!==key);
  if(sceneryAt(x,y)!==e.kind){
    state.clearedScenery=old.clearedScenery;
    return undoError1258('この場所には元の木や石を戻せません',true);
  }
  state.coins+=gold;state.economy.expense-=gold;state.villageXp=Math.max(0,state.villageXp-e.xp);
  if(!save(true)){
    state.clearedScenery=old.clearedScenery;state.coins=old.coins;state.economy.expense=old.expense;
    state.villageXp=old.xp;state.savedAt=old.savedAt;
    return undoError1258('保存できなかったため、整地を元に戻せませんでした');
  }
  consumeMapUndo12658();
  // A resumed traveler may have planned to cross this now-restored obstacle.
  for(const a of undoActors1258()){
    if(!a.path?.some(([u,v])=>Math.round(u)===x&&Math.round(v)===y))continue;
    a.path=[];a.jobTarget211=null;a.jobTask212=null;a.ranchTarget200=null;a.ranchGoal200=null;
  }
  undoStatus1258.textContent=e.label+'を元に戻しました（'+gold+'G返金）';
  toast(undoStatus1258.textContent,'success');renderUI(true);return true;
}
