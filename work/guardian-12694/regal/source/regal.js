// Palace raid. Append after every original wild species so old save indices stay valid.
const regalCub=SPECIES.length,regalEnemy=ENEMIES.length;
SPECIES.push({id:'regalCub',name:'レガル（幼体）',emoji:'🐾',color:'#526fb2',dark:'#172655',light:'#fff2d9',accent:'#b9965a',
  large:false,earn:8,rarity:'SR（スーパーレア）',wildEnemy:regalEnemy,hatchFame:4});
KIND_ELEMENTS[regalCub]='風';
const regalKind=SPECIES.length;
const regal={name:'蒼冠の宮殿守・レガル',icon:'👑',biome:'蒼冠の広間',element:'風',hp:22900,atk:780,boss:true,allyId:regalKind};
SPECIES.push({id:'regal',name:regal.name,emoji:'👑',color:'#3f5796',dark:'#152656',light:'#fff1d9',accent:'#d7a149',
  large:true,earn:11,rarity:'UR（ウルトラレア）',wildEnemy:regalEnemy,hatchFame:5});
KIND_ELEMENTS[regalKind]=regal.element;
ENEMIES.push(regal);
enemyAtlasAreas.set('regal',{label:'レイド　蒼冠の広間',biome:regal.biome,boss:regalEnemy,ids:new Set([regalEnemy])});
const regalCells=__CELLS__,regalFrames=new Map(),regalHall=new Image();
regalHall.src='__HALL__';
function regalFrame(key){
  if(regalFrames.has(key))return regalFrames.get(key);
  const side=/[0-3]$/.test(key)?96:192;
  const bytes=inflateCharacter12523(Uint8Array.from(atob(regalCells[key]),c=>c.charCodeAt(0)));
  const canvas=pixelSprite(side,side,g=>{
    const image=g.createImageData(side,side);image.data.set(bytes);g.putImageData(image,0,0);
  });
  characterPixels12523.set(canvas,bytes);
  regalFrames.set(key,canvas);return canvas;
}
function regalOpen(){return firstRaidOpen93()&&state.yuguruRaid?.clears>0&&state.adventure.stage>65}
function regalProgress(){return state.regalRaid??={clears:0,seenIntro:false,normalEggs:0,shinyEggs:0,last:''}}
function placeRegalEggs(){
  const p=state.regalRaid;
  if(!p||state.pendingExploreEgg)return;
  while(state.eggs.length<EGG_LIMIT&&(p.shinyEggs>0||p.normalEggs>0)){
    const shiny=p.shinyEggs>0;
    if(shiny)p.shinyEggs--;else p.normalEggs--;
    state.eggs.push({id:state.nextId++,kind:regalCub,shiny,time:0,need:15,source139:'regal',name:shiny?SPECIAL_EGG_NAME139:'レガルのたまご'});
  }
}
function rollRegalDrops(known,draw=Math.random){
  const r=draw();
  return {egg:r<1/1500?'shiny':r<1/1500+.10?'egg':null,pattern:!known&&draw()<.01};
}
const regalGoals={any:'手動で止めるまで',pattern:'型紙を入手したら止める',egg:'通常のたまご',shiny:'色違いのたまご'};
function startRegal(repeat=false,target='any',run=null){
  const party=crewParty();
  if(!regalOpen()||state.battle||!party.length||state.adventure.auto||state.adventure.bossLoop)return;
  const p=regalProgress();
  if(repeat&&(!p.clears||!Object.hasOwn(regalGoals,target)||target==='pattern'&&hasEquipmentBlueprint12513('regalSeal')))return;
  if(repeat&&!run)run={target,wins:0,loot:{}};
  autoEquipParty12512(party,true);
  const hp=battlePartyHealth(party);
  const b=state.battle={raid:'regal',stage:null,boss:true,repeatRaid:repeat,raidRun12551:run,round:0,ourMax:hp,ourHp:hp,
    skills:[],status:'',log:'レガルが静かに身構えた。',foes:[{index:regalEnemy,name:regal.name,icon:regal.icon,maxHp:regal.hp,hp:regal.hp,atk:regal.atk,boss:true}]};
  if(!state.catalog.enemies.includes(regalEnemy))state.catalog.enemies.push(regalEnemy);
  if(!repeat&&!p.seenIntro){beginBossJournal(b);if(bossJournalScene?.battle===b)p.seenIntro=true}
  if(bossJournalScene?.battle!==b)stageLens75?.begin(b,false);
  if(!repeat)belowTown86.follow(b);
  battleElapsed199=0;showBattleOutcome(null);save(true);renderUI(true);
}
function finishRegal(b,won){
  if(b!==state.battle)return;
  const p=regalProgress(),run=b.raidRun12551,first=won&&!p.clears,awards=[];
  state.battle=null;
  let hit=false;
  if(won){
    const drops=rollRegalDrops(hasEquipmentBlueprint12513('regalSeal'));
    p.clears++;
    if(drops.pattern){
      unlockEquipmentBlueprint12513('regalSeal',true);
      awards.push('UR 蒼冠の守護印の型紙');
    }
    if(drops.egg){
      const shiny=drops.egg==='shiny';
      if(shiny)p.shinyEggs++;else p.normalEggs++;
      placeRegalEggs();awards.push((shiny?'色違いの':'')+'レガルのたまご');
    }
    if(run){
      run.wins++;
      for(const key of [drops.egg,drops.pattern?'pattern':null]){
        if(!key)continue;
        run.loot[key]=(run.loot[key]||0)+1;
        if(key===run.target)hit=true;
      }
    }
  }
  p.last=won?(first?'初討伐！':'討伐成功！')+' '+(awards.join(' ／ ')||'今回はドロップなし。'):'敗北。編成と装備を整えて再挑戦しよう。';
  stageLens75?.finish(b,won,awards);showBattleOutcome(won?'CLEAR':'LOSE','regal');
  message('👑 レガル '+p.last,won?'success':'error');
  const more=won&&b.repeatRaid&&!hit;
  if(run)p.result={...run,loot:{...run.loot},end:!won?'敗北':hit?'目当てを獲得':more?'周回を中断':'手動停止'};
  if(hit)recordImportantNews12558('goal','レガル：'+(run.target==='pattern'?'蒼冠の守護印の型紙':regalGoals[run.target])+'を獲得して周回終了！');
  const saved=save(true);
  if(!saved){if(run)p.result.end='保存できず停止';p.last+=' 保存できませんでした。再保存してください。'}
  if(more&&saved)startRegal(true,run.target,run);
  else renderUI(true);
}
let raidSelection='yuguru';
function firstRaidOpen93(){return state.adventure.stage>50}
const lockMark93='<svg class="lock-mark93" viewBox="0 0 28 32" aria-hidden="true" shape-rendering="crispEdges"><path fill="#342438" d="M8 1h12v2h3v4h2v7h2v16h-2v2H3v-2H1V14h2V7h2V3h3z"/><path fill="#cd8234" d="M6 14V7h2V5h2V3h8v2h2v2h2v7h-4V9h-2V7h-4v2h-2v5z"/><path fill="#fff1ae" d="M6 14V7h2V5h2V3h8v2h-8v2H8v7z"/><path fill="#f6c558" d="M3 15h22v14H3z"/><path fill="#fff3b3" d="M3 15h22v2H5v9H3z"/><path fill="#a85b2c" d="M23 17h2v12H3v-2h20z"/><path fill="#40253a" d="M12 18h4v1h1v4h-2v3h-2v-3h-2v-4h1z"/></svg>';
function sealedRaid93(palace){
 const panel=document.createElement('section');
 panel.className='sealed93 '+(palace?'palace93':'tree93');
 panel.setAttribute('aria-label','未解放のレイド '+(palace?'2':'1'));
 const conditions=palace?[[!!state.yuguruRaid?.clears,(firstRaidOpen93()?'ユグル':'最初のレイド')+'を初討伐'],[state.adventure.stage>65,'冒険13-5をクリア']]:[[false,'冒険10-5をクリア']];
 panel.innerHTML='<div class="veil93"><canvas width="192" height="192" aria-hidden="true"></canvas>'+lockMark93+'</div>'+
 '<div class="rules93"><strong>解放条件</strong>'+conditions.map(([met,text])=>'<div class="rule93" data-met="'+met+'"><span aria-label="'+(met?'達成':'未達成')+'">'+(met?'✓':'')+'</span>'+text+'</div>').join('')+'</div>';
 const g=panel.querySelector('canvas').getContext('2d');
 g.drawImage(palace?regalFrame('battle'):raidSprite('adult'),0,0,192,192);
 g.globalCompositeOperation='source-in';g.fillStyle='#11182a';g.fillRect(0,0,192,192);
 return panel;
}
function renderRaidChoice(){
 const body=$('tabBody'),active=state.battle?.raid;
 if(active==='yuguru'||active==='regal')raidSelection=active;
 const first=firstRaidOpen93(),second=regalOpen(),palace=raidSelection==='regal';
 const key=[first,second,first&&raidSelection,!!state.yuguruRaid?.clears,state.adventure.stage>65].join('.');
 const previous=body.querySelector('[data-raid-layout93]');
 if(!previous||previous.dataset.raidLayout93!==key)body.replaceChildren();
 if(!first){
   if(!body.querySelector('.locked-pair93')){
     const list=document.createElement('div');list.className='locked-pair93';list.dataset.raidLayout93=key;
     list.append(sealedRaid93(false),sealedRaid93(true));body.replaceChildren(list);
   }
 }else{
   if(palace&&!second){
     if(!body.querySelector('.sealed93'))body.replaceChildren(sealedRaid93(true));
   }else if(palace)regalPanel();else raidPanel();
   if(!body.querySelector('.raid-choice')){
     const nav=document.createElement('nav');nav.className='raid-choice';nav.dataset.raidLayout93=key;nav.setAttribute('aria-label','レイドの選択');
     nav.innerHTML='<button type="button" data-choose-raid="yuguru">ユグル</button><button type="button" data-choose-raid="regal"'+(second?'':' aria-label="未解放のレイドの解放条件を見る"')+'>'+(second?'レガル':lockMark93+' ？？？')+'</button>';
     body.prepend(nav);
   }
   for(const el of body.querySelectorAll('[data-choose-raid]')){
    const id=el.dataset.chooseRaid;
    el.disabled=!!active&&active!==id;el.setAttribute('aria-pressed',String(id===raidSelection));
   }
 }
 for(const b of document.querySelectorAll('.tab'))b.classList.toggle('on',b.dataset.tab===tab);
}
function regalPanel(){
  const body=$('tabBody');
  let root=body.querySelector('.regal-panel');
  if(!root){
    root=document.createElement('section');root.className='yuguru-panel regal-panel';
    root.innerHTML=`<div class="yuguru-hero"><div class="yuguru-title"><span>伝説級レイド　・　風属性</span><h2>蒼冠の宮殿守<br><strong>レガル</strong></h2><small>UR　ウルトラレア</small></div><canvas width="192" height="192" aria-label="レガル"></canvas></div>
      <div class="yuguru-body"><p>月明かりの下で目覚める宮殿の守り手。真鍮の角が輝くと、大技「蒼冠の咆哮」を放つ。</p>
      <div class="yuguru-recommend"><strong>推奨 Lv.115 × 3匹</strong><br>レア（R）3匹・全員SSR装備。HP・攻撃・防御の個体値は各100が目安です。</div>
      <p data-lineup></p><button type="button" class="small-button secondary" data-raid-action="party">出撃編成を見る</button>
      <p data-status role="status"></p><div data-raid-health hidden><div class="fight-row"><span>レガル HP</span><b></b></div><progress></progress><div class="fight-row"><span>味方 HP</span><b></b></div><progress class="ally-hp"></progress></div>
      <button type="button" class="wide-button" data-regal="fight">レガルに挑戦</button>
      <div data-loop hidden><p><label>周回の終了条件 <select class="staff-select" id="regalGoal">${Object.entries(regalGoals).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')}</select></label></p>
      <button type="button" class="wide-button secondary" data-regal="repeat">レガルを周回</button></div>
      <p data-summary></p><p data-raid-result></p>
      <h3>討伐報酬　<small>初勝利・再戦・周回共通</small></h3>
      <div class="regal-drops"><div><span data-pattern></span><b>1%</b></div><div><span>通常のたまご</span><b>10%</b></div><div><span>色違いのたまご</span><b>1/1500</b></div></div>
      <p>たまごからSRの幼体が孵ります。Lv.100で無料進化。<br>1勝につき、たまごはどちらか1個まで。型紙は別抽選で、習得後はクラフト工房で繰り返し作れます。</p><p data-eggs></p></div>`;
    root.querySelector('canvas').getContext('2d').drawImage(regalFrame('battle'),0,0);
    body.replaceChildren(root);
  }
  const q=sel=>root.querySelector(sel),p=state.regalRaid||{},b=state.battle,live=b?.raid==='regal',party=crewParty(),known=hasEquipmentBlueprint12513('regalSeal');
  const busy=state.adventure.auto||state.adventure.bossLoop,ready=regalOpen()&&!b&&party.length&&!busy;
  const put=(sel,line)=>{const el=q(sel);if(el.textContent!==line)el.textContent=line};
  put('[data-lineup]','現在の編成　'+(party.map(m=>m.name+' Lv.'+m.lv).join(' ／ ')||'仲間がいません'));
  put('[data-status]',!regalOpen()?'解放条件　'+(state.yuguruRaid?.clears?'✓':'□')+' ユグル初討伐　'+(state.adventure.stage>65?'✓':'□')+' 冒険13-5クリア':live?'第'+b.round+'ラウンド　'+b.log+(state.speed===0?'（一時停止中）':''):b?'冒険の戦闘中です。':busy?'自動出発・ボス周回を止めると挑戦できます。':'討伐 '+(p.clears||0)+'回');
  q('[data-raid-health]').hidden=!live;
  if(live)[[b.foes[0].hp,b.foes[0].maxHp],[b.ourHp,b.ourMax]].forEach(([v,m],i)=>{
    const bar=root.querySelectorAll('progress')[i];bar.max=m;bar.value=v;
    root.querySelectorAll('[data-raid-health] b')[i].textContent=Math.ceil(v)+' / '+m;
  });
  q('[data-regal=fight]').disabled=!ready;
  q('[data-loop]').hidden=!p.clears;
  const goal=q('#regalGoal'),pattern=goal.querySelector('[value=pattern]');
  pattern.disabled=pattern.hidden=known;
  if(known&&goal.value==='pattern')goal.value='any';
  goal.disabled=!ready;
  q('[data-regal=repeat]').disabled=!ready&&!b?.repeatRaid;
  put('[data-regal=repeat]',b?.repeatRaid?'この戦闘で周回を終了':'レガルを周回');
  const run=live?b.raidRun12551:p.result;
  const items=run?Object.entries(run.loot).map(([k,n])=>(k==='pattern'?'蒼冠の守護印の型紙':regalGoals[k])+' ×'+n):[];
  put('[data-summary]',run?(run.end||'周回中')+'　今回 '+run.wins+'勝 ／ '+(items.join('・')||'ドロップなし'):'');
  put('[data-raid-result]',p.last||'');
  put('[data-pattern]',known?'蒼冠の守護印の型紙':'UR 型紙（未入手）');
  put('.regal-drops b',known?'習得済み':'1%');
  put('[data-eggs]',p.normalEggs||p.shinyEggs?'孵化枠の空き待ち　通常 '+p.normalEggs+'個 ／ 色違い '+p.shinyEggs+'個':'');
  for(const button of document.querySelectorAll('.tab'))button.classList.toggle('on',button.dataset.tab===tab);
}
document.addEventListener('click',e=>{
  const btn=e.target.closest('[data-choose-raid],[data-regal]');
  if(!btn||btn.disabled)return;
  if(btn.dataset.chooseRaid){
    if(raidSelection===btn.dataset.chooseRaid)return;
    raidSelection=btn.dataset.chooseRaid;$('tabBody').replaceChildren();renderUI(true);$('tabBody').scrollTop=0;
  }else if(btn.dataset.regal==='fight')startRegal();
  else if(state.battle?.raid==='regal'&&state.battle.repeatRaid){state.battle.repeatRaid=false;save(true);renderUI(true)}
  else startRegal(true,$('regalGoal')?.value);
});
