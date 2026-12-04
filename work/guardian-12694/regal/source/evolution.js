const regalEvolutionLevel=100;
function regalEvolutionPanel(m){
 if(m.kind===regalKind)return '<section class="talent-card"><strong>蒼冠の宮殿守・レガル　UR</strong><p>幼体から進化'+(state.regalDebut?.length?'。街の「レガルが進化した！」をタップすると演出が見られます。':'')+'</p></section>';
 if(m.kind!==regalCub)return '';
 return '<section class="talent-card"><strong>レガルの進化</strong><p>Lv.100で「蒼冠の宮殿守・レガル」（UR）に進化できます。<br>費用・素材は不要。Lv・個体値・装備・色違いはそのままです。</p>'+
   '<button type="button" class="small-button" data-regal-evolve="'+m.id+'" '+(m.lv>=regalEvolutionLevel?'':'disabled')+'>'+
   (m.lv>=regalEvolutionLevel?'無料で進化する':'進化まで あと'+(regalEvolutionLevel-m.lv)+'Lv')+'</button></section>';
}
function evolveRegal(id){
 const m=[...state.monsters,...state.restingMonsters].find(x=>x.id===id);
 if(m?.kind!==regalCub||m.lv<regalEvolutionLevel)return;
 const c=state.catalog,fc=c.friends.length,sc=c.shinies.length;
 const first=!('regalDebut' in state)&&!c.friends.includes(regalKind)&&!c.shinies.includes(regalKind);
 const b=state.battle,inParty=b&&crewParty().includes(m),hp=b?.ourHp,max=b?.ourMax;
 if(first)state.regalDebut=[{kind:'evolution',id:'regal',shiny:!!m.shiny}];
 m.kind=regalKind;addCatalogMonster(m);
 if(inParty){b.ourMax=battlePartyHealth(crewParty());b.ourHp=Math.min(b.ourMax,Math.round(hp*b.ourMax/max))}
 if(!save(true)){
   m.kind=regalCub;c.friends.length=fc;c.shinies.length=sc;
   if(first)delete state.regalDebut;
   if(inParty){b.ourMax=max;b.ourHp=hp}
   toast('保存できませんでした。進化前の状態に戻しました。','error');return;
 }
 if(inParty)stageLens75?.refreshRoster87(b);
 renderUI(true);if(barnView)drawBarn(true);
 rareDiscovery.refresh();
 toast(m.name+'が蒼冠の宮殿守・レガルに進化したよ！','success');
}
document.addEventListener('click',e=>{
 const button=e.target.closest('[data-regal-evolve]');
 if(button&&!button.disabled)evolveRegal(Number(button.dataset.regalEvolve));
});
