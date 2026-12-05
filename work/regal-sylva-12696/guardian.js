// Negative IDs are persistent keys, separate from the stage treasure sequence.
const regalRelics=[
 {id:-5,art:'azureHorn',name:'レガルの蒼角',icon:'🔷',rarity:'SSR',rate:__SSR__},
 {id:-6,art:'starCrown',name:'宮殿の星冠',icon:'👑',rarity:'UR',rate:__UR__}
];
const raidPercent96=rate=>Number((rate*100).toFixed(4))+'%';
for(const r of regalRelics)TREASURE_ITEMS[r.id]={...r,raid:'regal',source:'レイド「蒼冠の宮殿守・レガル」討伐（'+raidPercent96(r.rate)+'）'};
function rollGuardian96(relics,known,draw){
 const roll=draw();
 return {egg:roll<1/1500?'shiny':roll<1/1500+.10?'egg':null,
   ssr:draw()<relics[0].rate,ur:draw()<relics[1].rate,pattern:!known&&draw()<.01};
}
function guardianLoot96(relics,seal){
 return `<h3>撃破ドロップ</h3><div class="yuguru-loot">${relics.map(r=>`<div><canvas width="64" height="64" data-raid-relic="${r.id}" aria-hidden="true"></canvas><span><b>${r.rarity}</b><span data-raid-relic-name></span></span></div>`).join('')}
 <div data-raid-drop="pattern">${equipmentArt12514(seal)}<span><b>UR 型紙</b><span data-drop-name></span></span></div>
 <div data-raid-drop="egg"><span class="equipment-pixel12514 yuguru-egg-art" aria-hidden="true"></span><span><b>卵</b><span data-drop-name></span><small>幼体の卵</small></span></div></div>
 <details class="loot-rates96"><summary>ドロップ率と進化条件</summary>
 <p>初勝利・再戦・周回共通<br>SSRのお宝 ${raidPercent96(relics[0].rate)}　URのお宝 ${raidPercent96(relics[1].rate)}<br>UR型紙 1%（習得前のみ）<br>通常の卵 10%　色違いの卵 1/1500</p>
 <p>卵は1勝につきどちらか1個まで。お宝2種と型紙はそれぞれ別に抽選します。型紙を習得すると工房で繰り返し製作できます。</p>
 <p>__EVODESC__</p></details>`;
}
function paintRaidRelics96(root){
 for(const canvas of root.querySelectorAll('[data-raid-relic]')){
   const id=Number(canvas.dataset.raidRelic),found=state.treasures.includes(id);
   if(canvas.dataset.discovered===String(found))continue;
   const relic=TREASURE_ITEMS[id],g=canvas.getContext('2d');
   g.clearRect(0,0,canvas.width,canvas.height);
   g.drawImage(spriteTreasureV161(id),0,0);
   if(!found){
     g.save();g.globalCompositeOperation='source-in';g.fillStyle='#393637';g.fillRect(0,0,canvas.width,canvas.height);g.restore();
   }
   canvas.parentElement.querySelector('[data-raid-relic-name]').textContent=found?relic.name:'';
   canvas.parentElement.setAttribute('aria-label',relic.rarity+' '+(found?relic.name:'未発見のお宝'));
   canvas.dataset.discovered=String(found);
 }
}
function updateGuardianLoot96(root,p,relics,seal,name,known,goal){
 paintRaidRelics96(root);
 for(const [key,found,title] of [['pattern',known,equipmentInfo12512[seal].name+'の型紙'],['egg',!!p.eggSeen,name+'のたまご']]){
   const card=root.querySelector('[data-raid-drop="'+key+'"]');
   if(card.dataset.discovered===String(found))continue;
   card.querySelector('[data-drop-name]').textContent=found?title:'';
   card.setAttribute('aria-label',found?title+(key==='pattern'?' 習得済み':''):(key==='egg'?'未入手の幼体の卵':'未習得のUR型紙'));
   card.dataset.discovered=String(found);
 }
 for(const r of relics){
   const o=goal.querySelector('[value='+r.rarity.toLowerCase()+']');
   const text=state.treasures.includes(r.id)?r.rarity+' '+r.name:r.rarity+'のお宝';
   if(o.textContent!==text)o.textContent=text;
 }
}
function restoreGuardianDrops96(){
 const oldTitle='樹冠の守護獣';
 const party=[...state.monsters,...state.restingMonsters];
 for(const m of party){
   if(m.kind===crownCub&&m.name===oldTitle+'（幼体）')m.name=SPECIES[crownCub].name;
   if(m.kind===crownKind&&m.name===oldTitle)m.name=crown.name;
 }
 for(const e of state.eggs)if(e.kind===crownCub&&e.name===oldTitle+'のたまご')e.name='シルヴァのたまご';
 if(state.battle?.raid==='crown'&&state.battle.foes?.[0]?.name===oldTitle)state.battle.foes[0].name=crown.name;
 for(const [id,create,cub,adult,names] of [['regal',regalProgress,regalCub,regalKind,['レガル']],['crown',crownProgress,crownCub,crownKind,[oldTitle,'シルヴァ']]]){
   const p=state[id+'Raid'];
   if(typeof p?.eggSeen==='boolean')continue;
   const got=s=>typeof s==='string'&&names.some(n=>s.includes(n+'のたまご'))&&/初討伐！|討伐成功！/.test(s);
   const found=!!(p?.normalEggs||p?.shinyEggs||p?.result?.loot?.egg||p?.result?.loot?.shiny||state.eggs.some(e=>e.kind===cub)
     ||[cub,adult].some(k=>state.catalog.friends.includes(k)||state.catalog.shinies.includes(k)||party.some(m=>m.kind===k))
     ||got(p?.last)||state.log.some(row=>got(row?.msg)));
   if(p||found)create().eggSeen=found;
 }
}
