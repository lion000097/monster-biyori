const playSavedActs=new Set(['木の実に鼻を寄せている','大きな木の実を押している','転がる木の実を追いかけている','反対側から木の実を押し返している','仲間が押し返すのを見ている','葉っぱの舟を水に下ろしている','向こう岸の葉っぱを見ている','葉っぱ舟の行方を見ている','葉っぱ舟について岸沿いを歩いている','流れてきた葉っぱ舟に気づいた','遊び終わっておさんぽに戻る',...Object.values(companionActs),...Object.values(playDecor).map(o=>o.name+'へ向かう')]);
function bankLosesWater(mode,changed){
  if(!changed.length||!(mode==='pondErase'||mode==='road'||pavingPrices[mode]))return false;
  const removed=new Set(changed);
  return state.buildings.some(b=>{
    if(!playDecor[b.type]?.waterSide)return false;
    const wet=bankEdge(b).map(e=>e.w).filter(p=>isBoatWater(...p));
    return wet.length>0&&wet.every(p=>removed.has(keyXY(...p)));
  });
}
