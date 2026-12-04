function sealedRaid93(palace,tree=false){
 const panel=document.createElement('section');
 panel.className='sealed93 '+(tree?'crown94':palace?'palace93':'tree93');
 panel.setAttribute('aria-label','未解放のレイド '+(tree?'3':palace?'2':'1'));
 const conditions=tree?[[!!state.regalRaid?.clears,(regalOpen()?'レガル':'2体目のレイド')+'を初討伐'],[state.adventure.stage>75,'冒険15-5をクリア']]:palace?[[!!state.yuguruRaid?.clears,(firstRaidOpen93()?'ユグル':'最初のレイド')+'を初討伐'],[state.adventure.stage>65,'冒険13-5をクリア']]:[[false,'冒険10-5をクリア']];
 panel.innerHTML='<div class="veil93"><canvas width="192" height="192" aria-hidden="true"></canvas>'+lockMark93+'</div>'+
 '<div class="rules93"><strong>解放条件</strong>'+conditions.map(([met,text])=>'<div class="rule93" data-met="'+met+'"><span aria-label="'+(met?'達成':'未達成')+'">'+(met?'✓':'')+'</span>'+text+'</div>').join('')+'</div>';
 const g=panel.querySelector('canvas').getContext('2d');
 g.drawImage(tree?crownFrame('battle'):palace?regalFrame('battle'):raidSprite('adult'),0,0,192,192);
 g.globalCompositeOperation='source-in';g.fillStyle='#11182a';g.fillRect(0,0,192,192);
 return panel;
}
function renderRaidChoice(){
 const body=$('tabBody'),active=state.battle?.raid;
 if(active==='crown'||active==='yuguru'||active==='regal')raidSelection=active;
 const first=firstRaidOpen93(),second=regalOpen(),palace=raidSelection==='regal';
 const third=!!crownOpen();const key=[third,!!state.regalRaid?.clears,state.adventure.stage>75,first,second,first&&raidSelection,!!state.yuguruRaid?.clears,state.adventure.stage>65].join('.');
 const previous=body.querySelector('[data-raid-layout93]');
 if(!previous||previous.dataset.raidLayout93!==key)body.replaceChildren();
 if(!first){
   if(!body.querySelector('.locked-pair93')){
     const list=document.createElement('div');list.className='locked-pair93';list.dataset.raidLayout93=key;
     list.append(sealedRaid93(false),sealedRaid93(true),sealedRaid93(false,true));body.replaceChildren(list);
   }
 }else{
   if(raidSelection==='crown'){
     if(third)crownPanel();else if(!body.querySelector('.sealed93'))body.replaceChildren(sealedRaid93(false,true));
   }else if(palace&&!second){
     if(!body.querySelector('.sealed93'))body.replaceChildren(sealedRaid93(true));
   }else if(palace)regalPanel();else raidPanel();
   if(!body.querySelector('.raid-choice')){
     const nav=document.createElement('nav');nav.className='raid-choice';nav.dataset.raidLayout93=key;nav.setAttribute('aria-label','レイドの選択');
     nav.innerHTML='<button type="button" data-choose-raid="yuguru">ユグル</button><button type="button" data-choose-raid="regal"'+(second?'':' aria-label="2体目のレイドの解放条件を見る"')+'>'+(second?'レガル':lockMark93+' ？？？')+'</button>';
     const thirdBtn=document.createElement('button');
     thirdBtn.type='button';thirdBtn.dataset.chooseRaid='crown';
     thirdBtn.innerHTML=third?'樹冠の守護獣':lockMark93+' ？？？';
     if(!third)thirdBtn.setAttribute('aria-label','3体目のレイドの解放条件を見る');
     nav.append(thirdBtn);body.prepend(nav);
   }
   for(const el of body.querySelectorAll('[data-choose-raid]')){
    const id=el.dataset.chooseRaid;
    el.disabled=!!active&&active!==id;el.setAttribute('aria-pressed',String(id===raidSelection));
   }
 }
 for(const b of document.querySelectorAll('.tab'))b.classList.toggle('on',b.dataset.tab===tab);
}
