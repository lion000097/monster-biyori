// Keep the four portraits shared across the loot panel, incubator and hatch sequence.
const guardianShells97 = __EGGS__;
const shellCache97 = new Map();
function eggKey97(kind,shiny=false){
  if(kind===regalCub)return shiny?1:0;
  if(kind===crownCub)return shiny?3:2;
  return -1;
}
function eggSprite97(key){
  if(key<0||key==null)return null;
  if(!shellCache97.has(key)){
    const rgba=decodeCharacterPng12523(guardianShells97[key],64,80,4);
    shellCache97.set(key,pixelSprite(64,80,g=>{
      const pixels=g.createImageData(64,80);pixels.data.set(rgba);g.putImageData(pixels,0,0);
    }));
  }
  return shellCache97.get(key);
}
function eggBadge97(key){
  return '<span aria-hidden="true" class="guardian-egg97" data-shell97="'+key+'"></span>';
}
function eggName97(key){
  return (key%2?'色違いの':'')+(key<2?'レガル':'シルヴァ')+'のたまご';
}
guardianShells97.forEach((url,i)=>document.documentElement.style.setProperty('--shell97-'+i,'url("'+url+'")'));
