// UI labels only. Keep the original raw species rarity, stats and save values.
const monsterTiers79={
 N:['ノーマル','#4d5a57','#edf0ed'],
 UC:['アンコモン','#176947','#e0f5e8'],
 R:['レア','#23588c','#e4efff'],
 SR:['スーパーレア','#81540d','#fff1cc'],
 UR:['ウルトラレア','#704391','#f2e8ff']
};
const monsterTierIds79={'ふつう':'N','めずらしい':'UC','レア':'R','とてもレア':'SR','SR（スーパーレア）':'SR','UR（ウルトラレア）':'UR'};
const monsterTier79=v=>Object.hasOwn(monsterTierIds79,v)?monsterTierIds79[v]:'';
function monsterTierLabel79(v){return monsterTiers79[v]?monsterTiers79[v][0]+'（'+v+'）':''}
function monsterTierBadge79(value,full=false){
 const id=monsterTier79(value);if(!id)return '';
 const name=monsterTierLabel79(id);
 return '<span class="monster-tier79" data-tier="'+id+'" title="'+name+'" aria-label="'+name+'">'+(full?name:id)+'</span>';
}
