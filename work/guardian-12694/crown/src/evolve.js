function crownRelicFor(m){return crownRelics[m.shiny?1:0]}
function canEvolveCrown(m){return m.kind===crownCub && state.treasures.includes(crownRelicFor(m).id)}
function crownEvolutionPanel(m){
 if(m.kind===crownKind)return '<section class="talent-card"><strong>樹冠の守護獣　UR</strong><p>幼体から進化'+(state.crownDebut?.length?'。街の進化のお知らせをタップして演出を再生できます。':'')+'</p></section>';
 if(m.kind!==crownCub)return '';
 const r=crownRelicFor(m),ok=canEvolveCrown(m);
 return '<section class="talent-card"><strong>樹冠の守護獣への進化</strong><p>'+(m.shiny?'色違い':'通常色')+'の進化に必要なお宝<br><b>'+r.rarity+'「'+r.name+'」</b>　'+(ok?'入手済み':'未入手')+'<br>樹冠の守護獣の討伐で入手（'+(r.rate*100)+'%）。Lv制限はなく、お宝は残ります。Lv・個体値・装備・色違いを引き継ぎます。</p>'+
 '<button type="button" class="small-button" data-crown-evolve="'+m.id+'" '+(ok?'':'disabled')+'>'+(ok?'進化する':'お宝が必要です')+'</button></section>';
}
function evolveCrown(id){
 const m=[...state.monsters,...state.restingMonsters].find(x=>x.id===id);
 if(m?.kind!==crownCub||!canEvolveCrown(m))return;
 const c=state.catalog,fc=c.friends.length,sc=c.shinies.length;
 const first=!('crownDebut' in state)&&!c.friends.includes(crownKind)&&!c.shinies.includes(crownKind);
 const b=state.battle,inParty=b&&crewParty().includes(m),hp=b?.ourHp,max=b?.ourMax;
 if(first)state.crownDebut=[{kind:'evolution',id:'crown',shiny:!!m.shiny}];
 m.kind=crownKind;addCatalogMonster(m);
 if(inParty){b.ourMax=battlePartyHealth(crewParty());b.ourHp=Math.min(b.ourMax,Math.round(hp*b.ourMax/max))}
 if(!save(true)){
   m.kind=crownCub;c.friends.length=fc;c.shinies.length=sc;
   if(first)delete state.crownDebut;
   if(inParty){b.ourMax=max;b.ourHp=hp}
   toast('保存できませんでした。進化前の状態に戻しました。','error');return;
 }
 if(inParty)stageLens75?.refreshRoster87(b);
 renderUI(true);if(barnView)drawBarn(true);
 rareDiscovery.refresh();
 toast(m.name+'が樹冠の守護獣に進化したよ！','success');
}
document.addEventListener('click',e=>{
 const button=e.target.closest('[data-crown-evolve]');
 if(button&&!button.disabled)evolveCrown(Number(button.dataset.crownEvolve));
});
