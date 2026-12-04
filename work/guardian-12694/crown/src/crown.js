// Third raid. Keep old species and equipment IDs stable.
const crownCub=SPECIES.length,crownEnemy=ENEMIES.length;
SPECIES.push({id:'crownCub',name:'樹冠の守護獣（幼体）',emoji:'🐾',color:'#bb843b',dark:'#473020',light:'#fff2d9',accent:'#b9965a',
  large:false,earn:8,rarity:'SR（スーパーレア）',wildEnemy:crownEnemy,hatchFame:4});
KIND_ELEMENTS[crownCub]='草';
const crownKind=SPECIES.length;
const crown={name:'樹冠の守護獣',icon:'🌳',biome:'木漏れ日の拝殿',element:'草',hp:27700,atk:916,boss:true,allyId:crownKind};
SPECIES.push({id:'crown',name:crown.name,emoji:'🌳',color:'#679252',dark:'#403128',light:'#fff1d9',accent:'#d7a149',
  large:true,earn:11,rarity:'UR（ウルトラレア）',wildEnemy:crownEnemy,hatchFame:5});
KIND_ELEMENTS[crownKind]=crown.element;
ENEMIES.push(crown);
enemyAtlasAreas.set('crown',{label:'レイド　木漏れ日の拝殿',biome:crown.biome,boss:crownEnemy,ids:new Set([crownEnemy])});
const crownRelics=[
 {id:-3,art:'stone',name:'根守りの石紋',icon:'🌱',rarity:'SSR',rate:.05},
 {id:-4,art:'branch',name:'世界樹の金枝冠',icon:'👑',rarity:'UR',rate:.01}
];
for(const r of crownRelics) TREASURE_ITEMS[r.id]={...r,raid:'crown',source:'レイド「樹冠の守護獣」討伐（'+(r.rate*100)+'%）'};
const crownCells=__CROWN_CELLS__,crownFrames=new Map(),crownHall=new Image();
crownHall.src='__CROWN_HALL__';
function crownFrame(key){
  if(crownFrames.has(key))return crownFrames.get(key);
  const side=(key==='stone'||key==='branch')?64:/[0-3]$/.test(key)?96:192;
  const bytes=inflateCharacter12523(Uint8Array.from(atob(crownCells[key]),c=>c.charCodeAt(0)));
  const canvas=pixelSprite(side,side,g=>{
    const image=g.createImageData(side,side);image.data.set(bytes);g.putImageData(image,0,0);
  });
  characterPixels12523.set(canvas,bytes);
  crownFrames.set(key,canvas);return canvas;
}
function crownOpen(){return state.regalRaid?.clears>0&&state.adventure.stage>75}
function crownProgress(){return state.crownRaid??={clears:0,seenIntro:false,normalEggs:0,shinyEggs:0,last:''}}
function placeCrownEggs(){
  const p=state.crownRaid;
  if(!p||state.pendingExploreEgg)return;
  while(state.eggs.length<EGG_LIMIT&&(p.shinyEggs>0||p.normalEggs>0)){
    const shiny=p.shinyEggs>0;
    if(shiny)p.shinyEggs--;else p.normalEggs--;
    state.eggs.push({id:state.nextId++,kind:crownCub,shiny,time:0,need:15,source139:'crown',name:shiny?SPECIAL_EGG_NAME139:'樹冠の守護獣のたまご'});
  }
}
function rollCrownDrops(known,draw=Math.random){
  const r=draw();
  return {egg:r<1/1500?'shiny':r<1/1500+.10?'egg':null,ssr:draw()<.05,ur:draw()<.01,pattern:!known&&draw()<.01};
}
const crownGoals={any:'手動で止めるまで',ssr:'SSR 根守りの石紋',ur:'UR 世界樹の金枝冠',pattern:'UR 樹冠のまもりの型紙',egg:'通常のたまご',shiny:'色違いのたまご（1/1500）'};
function startCrown(repeat=false,target='any',run=null){
  const party=crewParty();
  if(!crownOpen()||state.battle||!party.length||state.adventure.auto||state.adventure.bossLoop)return;
  const p=crownProgress();
  if(repeat&&(!p.clears||!Object.hasOwn(crownGoals,target)||target==='pattern'&&hasEquipmentBlueprint12513('crownSeal')))return;
  if(repeat&&!run)run={target,wins:0,loot:{}};
  autoEquipParty12512(party,true);
  const hp=battlePartyHealth(party);
  const b=state.battle={raid:'crown',stage:null,boss:true,repeatRaid:repeat,raidRun12551:run,round:0,ourMax:hp,ourHp:hp,
    skills:[],status:'',log:'樹冠の守護獣が静かに身構えた。',foes:[{index:crownEnemy,name:crown.name,icon:crown.icon,maxHp:crown.hp,hp:crown.hp,atk:crown.atk,boss:true}]};
  if(!state.catalog.enemies.includes(crownEnemy))state.catalog.enemies.push(crownEnemy);
  if(!repeat&&!p.clears&&!p.seenIntro){beginBossJournal(b);if(bossJournalScene?.battle===b){p.seenIntro=true;save(true)}}
  if(bossJournalScene?.battle!==b)stageLens75?.begin(b,false);
  
  battleElapsed199=0;showBattleOutcome(null);save(true);renderUI(true);
  if(!repeat&&mobileMedia12521?.matches&&document.body.dataset.mob12521==='menu'){
    const menu=$('mobileMenu12521'),view=menu.querySelector('.crown-live');
    if(view){
      const top=menu.querySelector('header').getBoundingClientRect().bottom+12;
      const y=view.getBoundingClientRect().top;
      if(y<top||y+view.clientWidth*.6>menu.getBoundingClientRect().bottom)menu.scrollTop+=y-top;
    }
  }
}
function finishCrown(b,won){
  if(b!==state.battle)return;
  const p=crownProgress(),run=b.raidRun12551,first=won&&!p.clears,awards=[];
  state.battle=null;
  let hit=false;
  if(won){
    const drops=rollCrownDrops(hasEquipmentBlueprint12513('crownSeal'));
    p.clears++;
    for(const [i,k] of ['ssr','ur'].entries()){
      if(!drops[k])continue;
      const r=crownRelics[i];recordTreasure(r.id);awards.push(r.rarity+' '+r.name);
    }
    if(drops.pattern){
      unlockEquipmentBlueprint12513('crownSeal',true);
      awards.push('UR 樹冠のまもりの型紙');
    }
    if(drops.egg){
      const shiny=drops.egg==='shiny';
      if(shiny)p.shinyEggs++;else p.normalEggs++;
      placeCrownEggs();awards.push((shiny?'色違いの':'')+'樹冠の守護獣のたまご');
    }
    if(run){
      run.wins++;
      for(const key of [drops.egg,...['ssr','ur','pattern'].filter(key=>drops[key])]){
        if(!key)continue;
        run.loot[key]=(run.loot[key]||0)+1;
        if(key===run.target)hit=true;
      }
    }
  }
  p.last=won?(first?'初討伐！':'討伐成功！')+' '+(awards.join(' ／ ')||'今回はドロップなし。'):'敗北。編成と装備を整えて再挑戦しよう。';
  stageLens75?.finish(b,won,awards);showBattleOutcome(won?'CLEAR':'LOSE','crown');
  message('🌳 樹冠の守護獣 '+p.last,won?'success':'error');
  const more=won&&b.repeatRaid&&!hit;
  if(run)p.result={...run,loot:{...run.loot},end:!won?'敗北':hit?'目当てを獲得':more?'周回を中断':'手動停止'};
  if(hit)recordImportantNews12558('goal','樹冠の守護獣：'+(run.target==='pattern'?'樹冠のまもりの型紙':crownGoals[run.target])+'を獲得して周回終了！');
  const saved=save(true);
  if(!saved){if(run)p.result.end='保存できず停止';p.last+=' 保存できませんでした。再保存してください。'}
  if(more&&saved)startCrown(true,run.target,run);
  else renderUI(true);
}

function crownPanel(){
  const body=$('tabBody');
  let root=body.querySelector('.crown-panel');
  if(!root){
    root=document.createElement('section');root.className='yuguru-panel regal-panel crown-panel';
    root.innerHTML=`<div class="yuguru-hero"><div class="yuguru-title"><span>伝説級レイド　・　草属性</span><h2>木漏れ日の拝殿<br><strong>樹冠の守護獣</strong></h2><small>UR　ウルトラレア</small></div><canvas width="192" height="192" aria-label="樹冠の守護獣"></canvas></div>
      <div class="yuguru-body"><p>世界樹の根が石に宿り、枝冠が芽吹く。胸の紋が灯ると、大技「根脈のうねり」を放つ。</p>
      <div class="yuguru-recommend"><strong>推奨 Lv.135 × 3匹</strong><br>レア（R）3匹・全員SSR装備。HP・攻撃・防御の個体値は各100が目安です。推奨未満でも挑戦できます。</div>
      <p data-lineup></p><button type="button" class="small-button secondary" data-raid-action="party">出撃編成を見る</button>
      <canvas class="crown-live" width="640" height="360" hidden aria-label="進行中のレイド映像"></canvas><p data-status role="status"></p><div data-raid-health hidden><div class="fight-row"><span>樹冠の守護獣 HP</span><b></b></div><progress></progress><div class="fight-row"><span>味方 HP</span><b></b></div><progress class="ally-hp"></progress></div>
      <button type="button" class="wide-button" data-crown="fight">樹冠の守護獣に挑戦</button>
      <div data-loop hidden><p><label>周回の終了条件 <select class="staff-select" id="crownGoal">${Object.entries(crownGoals).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')}</select></label></p>
      <button type="button" class="wide-button secondary" data-crown="repeat">樹冠の守護獣を周回</button></div>
      <p data-summary></p><p data-raid-result></p>
      <h3>討伐報酬　<small>初勝利・再戦・周回共通</small></h3>
      <div class="regal-drops"><div><span>SSR 根守りの石紋</span><b>5%</b></div><div><span>UR 世界樹の金枝冠</span><b>1%</b></div><div><span data-pattern></span><b>1%</b></div><div><span>通常のたまご</span><b>10%</b></div><div><span>色違いのたまご</span><b>1/1500</b></div></div>
      <p>たまごからSRの幼体が孵ります。通常色は石紋、色違いは金枝冠を入手すると、Lv不問で進化。お宝は消費しません。<br>たまごは1勝につきどちらか1個まで。お宝2種と型紙はそれぞれ別抽選。型紙習得後はクラフト工房で繰り返し作れます。</p><p data-eggs></p><button type="button" class="small-button secondary" data-crown-relics>進化用のお宝を図鑑で見る</button></div>`;
    root.querySelector('canvas').getContext('2d').drawImage(crownFrame('battle'),0,0);
    body.replaceChildren(root);
  }
  const q=sel=>root.querySelector(sel),p=state.crownRaid||{},b=state.battle,live=b?.raid==='crown',party=crewParty(),known=hasEquipmentBlueprint12513('crownSeal');
  const busy=state.adventure.auto||state.adventure.bossLoop,ready=crownOpen()&&!b&&party.length&&!busy;
  const put=(sel,line)=>{const el=q(sel);if(el.textContent!==line)el.textContent=line};
  put('[data-lineup]','現在の編成　'+(party.map(m=>m.name+' Lv.'+m.lv).join(' ／ ')||'仲間がいません'));
  put('[data-status]',!crownOpen()?'解放条件　'+(state.regalRaid?.clears?'✓':'□')+' レガル初討伐　'+(state.adventure.stage>75?'✓':'□')+' 冒険15-5クリア':live?'第'+b.round+'ラウンド　'+b.log+(state.speed===0?'（一時停止中）':''):b?'冒険の戦闘中です。':busy?'自動出発・ボス周回を止めると挑戦できます。':'討伐 '+(p.clears||0)+'回');
  root.classList.toggle('is-live',live);q('.crown-live').hidden=!live;
  q('[data-raid-health]').hidden=!live;
  if(live)[[b.foes[0].hp,b.foes[0].maxHp],[b.ourHp,b.ourMax]].forEach(([v,m],i)=>{
    const bar=root.querySelectorAll('progress')[i];bar.max=m;bar.value=v;
    root.querySelectorAll('[data-raid-health] b')[i].textContent=Math.ceil(v)+' / '+m;
  });
  q('[data-crown=fight]').disabled=!ready;
  q('[data-loop]').hidden=!p.clears;
  const goal=q('#crownGoal'),pattern=goal.querySelector('[value=pattern]');
  pattern.disabled=pattern.hidden=known;
  if(known&&goal.value==='pattern')goal.value='any';
  goal.disabled=!ready;
  q('[data-crown=repeat]').disabled=!ready&&!b?.repeatRaid;
  put('[data-crown=repeat]',b?.repeatRaid?'この戦闘で周回を終了':'樹冠の守護獣を周回');
  const run=live?b.raidRun12551:p.result;
  const items=run?Object.entries(run.loot).map(([k,n])=>(k==='pattern'?'樹冠のまもりの型紙':crownGoals[k])+' ×'+n):[];
  put('[data-summary]',run?(run.end||'周回中')+'　今回 '+run.wins+'勝 ／ '+(items.join('・')||'ドロップなし'):'');
  put('[data-raid-result]',p.last||'');
  put('[data-pattern]','UR 樹冠のまもりの型紙');
  put('[data-pattern] + b',known?'習得済み':'1%');
  put('[data-eggs]',p.normalEggs||p.shinyEggs?'孵化枠の空き待ち　通常 '+p.normalEggs+'個 ／ 色違い '+p.shinyEggs+'個':'');
  for(const button of document.querySelectorAll('.tab'))button.classList.toggle('on',button.dataset.tab===tab);
}
document.addEventListener('click',e=>{
  if(e.target.closest('[data-crown-relics]')){
    tab='treasure';renderUI(true);
    requestAnimationFrame(()=>document.querySelector('[data-treasure-index="-3"]')?.closest('.treasure-card')?.scrollIntoView({block:'center'}));
    return;
  }
  const btn=e.target.closest('[data-crown]');
  if(!btn||btn.disabled)return;
  if(btn.dataset.crown==='fight')startCrown();
  else if(state.battle?.raid==='crown'&&state.battle.repeatRaid){state.battle.repeatRaid=false;save(true);renderUI(true)}
  else startCrown(true,$('crownGoal')?.value);
});

// Mirror the existing scene in the raid card without a focus, scroll or panel change.
function visibleCrownView(){
 const c=document.querySelector('.crown-live:not([hidden])');if(!c)return null;
 const r=c.getBoundingClientRect();return r.width&&r.top<innerHeight&&r.bottom>0?c:null;
}
function copyCrownView(source,c=visibleCrownView()){
 if(!c||!source?.width)return;
 const sy=source.height>source.width*1.3?Math.floor(source.height*.09):0;
 const sh=sy?Math.floor(source.height*.57):source.height;
 const h=Math.round(sh*640/source.width);if(c.height!==h)c.height=h;
 c.getContext('2d').drawImage(source,0,sy,source.width,sh,0,0,640,h);
}
