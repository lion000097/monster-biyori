const terrainModeLabel12657=Object.freeze({
  road:'道を置く',stone:'石のタイル',brick:'レンガのタイル',white:'宮殿の白いタイル',
  pond:'池を置く',roadErase:'道消し',pondErase:'池うめ',clear:'整地'
});
function renderMapTerrainMode12657(){
  const bar=$('mapTerrainMode12657'),out=$('mapTerrainLabel12657');
  const mode=clearMode?'clear':terrainMode;
  const label=terrainModeLabel12657[mode]||bridgeNames[mode];
  bar.hidden=!label;
  if(!label)return;
  bar.toggleAttribute('data-removal',['roadErase','pondErase','bridgeErase','clear'].includes(mode));
  const text=label+'モード中'+(mode==='clear'?'（木35G・石20G）':'');
  if(out.textContent!==text)out.textContent=text;
}
