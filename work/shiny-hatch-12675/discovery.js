// The queue belongs to the ranch save. Rendering and acknowledging it never award items.
const rareDiscovery = (() => {
  let owner, card, stage, picture, heading, name, rank, ornament, count, scene, saveOwner;
  const width = 256, height = 116, cx = width / 2;
  const progress = (time, from, to) => Math.max(0, Math.min(1, (time-from)/(to-from)));

  function info(kind, id) {
    if (kind === 'pattern') {
      if (!bossEquipment12513.includes(id)) return null;
      const gear = equipmentInfo12512[id];
      return {name:gear.name+'の型紙', rarity:gear.rarity};
    }
    if (!Number.isSafeInteger(id)) return null;
    if (kind === 'treasure') return TREASURE_ITEMS[id];
    const mat = kind === 'material' && MATERIALS211[id];
    return mat ? {name:mat[1], rarity:mat[3]} : null;
  }
  function eligible(kind, id) {
    const rarity = info(kind, id)?.rarity;
    return rarity === 'SSR' || rarity === 'UR';
  }
  // Only the visible scene owns its queue until completion. An egg can arrive mid-treasure.
  function pending() {
    if (scene) return scene.queue;
    return owner?.hatchQueue?.length ? owner.hatchQueue : owner?.rareDiscoveryQueue || [];
  }
  function recordHatch(monster) {
    bindRanch();
    (owner.hatchQueue ??= []).push({kind:'hatch',id:monster.kind,actor:monster.id,
      nickname:monster.name,day:owner.day});
    saveAfterAwards();
  }
  function covered(actor) {
    return owner?.hatchQueue?.some(row => row.actor === actor &&
      !(scene?.first === row && scene.revealed));
  }
  function bindRanch() {
    if (owner === state) return;
    stop();
    owner = state;
    if (owner && 'hatchQueue' in owner) {
      const rows = Array.isArray(owner.hatchQueue) ? owner.hatchQueue : [];
      const seen = new Set();
      owner.hatchQueue = rows.filter(row => {
        if (row?.kind !== 'hatch' || !Number.isSafeInteger(row.id) || !SPECIES[row.id] ||
            !owner.catalog?.shinies?.includes(row.id) || !Number.isSafeInteger(row.actor) ||
            seen.has(row.actor) || typeof row.nickname !== 'string' ||
            !Number.isSafeInteger(row.day) || row.day < 1) return false;
        seen.add(row.actor);
        return true;
      });
    }
    if (owner && 'rareDiscoveryQueue' in owner) {
      const rows = Array.isArray(owner.rareDiscoveryQueue) ? owner.rareDiscoveryQueue : [];
      const unique = new Set();
      owner.rareDiscoveryQueue = rows.filter(row => {
        if (!row || !eligible(row.kind,row.id)) return false;
        const registered = row.kind === 'pattern' ? hasEquipmentBlueprint12513(row.id) :
          (row.kind === 'treasure' ? owner.treasures : owner.materialSeen211)?.includes(row.id);
        const key = row.kind + '/' + row.id;
        if (!registered || unique.has(key)) return false;
        unique.add(key);
        return true;
      }).map(({kind,id}) => ({kind,id}));
    }
    update();
  }
  function record(kind, id) {
    if (!eligible(kind,id)) return;
    bindRanch();
    (owner.rareDiscoveryQueue ??= []).push({kind,id});
    saveAfterAwards();
  }
  function saveAfterAwards() {
    // The caller may still have a boss clear or an expedition to settle this turn.
    if (saveOwner === owner) return;
    const ranch = saveOwner = owner;
    queueMicrotask(() => {
      if (saveOwner === ranch) saveOwner = null;
      if (state !== ranch) return;
      save(true);
      update();
    });
  }
  function blocked() { return document.hidden || !!document.querySelector('dialog[open]'); }
  function stop() {
    if (scene) cancelAnimationFrame(scene.frame);
    scene?.sound?.disconnect();
    scene?.inflow?.layer.remove();
    scene?.sample?.remove();
    scene?.explanation?.remove();
    scene = null;
    if (stage) stage.hidden = true;
  }
  function update() {
    if (owner !== state) { bindRanch(); return; }
    if (!card && !pending().length) return;
    if (!card) mount();
    const suppressed = blocked();
    if (suppressed) stop();
    const size = pending().length;
    card.hidden = suppressed || !size;
    card.toggleAttribute('data-playing',!!scene);
    count.hidden = size < 2;
    const hatching = pending()[0]?.kind === 'hatch';
    const title = hatching ? 'たまごがかえった！' : 'レア発見！';
    if (card.dataset.kind !== (hatching ? 'hatch' : 'discovery')) {
      card.dataset.kind = hatching ? 'hatch' : 'discovery';
      card.querySelector('strong').firstChild.nodeValue = title;
    }
    const amount = size > 1 ? size + (hatching ? '匹' : '件') : '';
    count.textContent = amount;
    const label = title + (amount ? ' '+amount : '') + '　タップして見る';
    if (card.getAttribute('aria-label') !== label) card.setAttribute('aria-label', label);
  }
  function mount() {
    card = document.createElement('button');
    card.type = 'button'; card.id = 'rareDiscoveryCard'; card.hidden = true;
    card.innerHTML = '<canvas width="24" height="24" aria-hidden="true"></canvas><span><strong>レア発見！<span class="rare-count" hidden></span></strong><small>タップして見る</small></span>';
    count = card.querySelector('.rare-count');
    const icon = card.querySelector('canvas').getContext('2d');
    // A brass north star in the same ink, deep blue and edge light as the palace.
    const tile = (col,x,y,w,h) => {icon.fillStyle=col;icon.fillRect(x,y,w,h);};
    tile('#493828',4,1,16,22); tile('#493828',1,4,22,16);
    tile('#b3854f',3,4,18,16); tile('#eac485',5,2,14,20);
    tile('#253b49',4,5,16,14); tile('#284758',6,4,12,16);
    tile('#58737b',5,6,2,2); tile('#b89860',17,16,2,2);
    for(let i=-7;i<=7;i++) {
      const arm = Math.abs(i)<2 ? 4-Math.abs(i) : Math.abs(i)<4 ? 1 : 0;
      tile(i<1?'#ffe6a5':'#e1a857',11-arm,11+i,arm*2+1,1);
    }
    tile('#deb575',4,11,15,1);tile('#fff3c3',10,10,4,3);tile('#fffbea',11,9,1,4);
    const eggIcon = document.createElement('canvas');
    eggIcon.width = 64; eggIcon.height = 80;
    eggIcon.className = 'hatch-icon';
    eggIcon.setAttribute('aria-hidden','true');
    eggIcon.getContext('2d').drawImage(eggshell().whole,0,0);
    card.prepend(eggIcon);
    document.querySelector('.world-title').after(card);
    stage = document.createElement('section');
    stage.id = 'rareDiscoveryStage'; stage.hidden = true;
    stage.setAttribute('role','status');stage.setAttribute('aria-live','polite');stage.setAttribute('aria-atomic','true');
    stage.innerHTML = '<div class="rare-sheet"><div class="rare-heading"></div><canvas class="rare-picture" width="256" height="116" aria-hidden="true"></canvas><div class="rare-caption"><span class="rare-ornament" aria-hidden="true">✧</span><span class="rare-rank" hidden></span><strong hidden></strong></div></div>';
    document.querySelector('#game').parentElement.append(stage);
    heading = stage.querySelector('.rare-heading'); name = stage.querySelector('strong');
    rank = stage.querySelector('.rare-rank'); ornament = stage.querySelector('.rare-ornament');
    picture = stage.querySelector('.rare-picture').getContext('2d');
    card.addEventListener('click', play);
    card.addEventListener('keydown',e=>{if(e.repeat && (e.key==='Enter' || e.key===' ')) e.preventDefault();});
    // Watch only dialog lifecycles. The town rebuilds its menus frequently.
    const opens = new MutationObserver(update);
    const watch = el => opens.observe(el,{attributes:true,attributeFilter:['open']});
    document.querySelectorAll('dialog').forEach(watch);
    new MutationObserver(mutations => {
      let changed = false;
      for (const m of mutations) {
        for (const el of m.addedNodes) if (el.nodeName === 'DIALOG') {watch(el);changed = true;}
        for (const el of m.removedNodes) if (el.nodeName === 'DIALOG') changed = true;
      }
      if (changed) update();
    }).observe(document.body,{childList:true});
    document.addEventListener('visibilitychange',update);
    window.addEventListener('pagehide',()=>{stop();});
    window.addEventListener('pageshow',update);
  }

  function spark(g,x,y,r,color) {
    x=Math.round(x); y=Math.round(y); g.fillStyle=color;
    g.fillRect(x-r,y,2*r+1,1);g.fillRect(x,y-r,1,2*r+1);
    if(r>=4)g.fillRect(x-1,y-1,3,3);
  }
  function materialBackdrop() {
    const back = document.createElement('canvas');
    back.width = width; back.height = height;
    const g = back.getContext('2d');
    g.fillStyle = '#32483f'; g.fillRect(0,0,width,height);
    g.save(); g.translate(0,30);g.scale(width/400,86/106);g.imageSmoothingEnabled=false;
    drawAdventureBackground(g,1,64); g.restore();
    const dusk=g.createLinearGradient(0,0,0,height);
    const sky = '26,58,48';
    dusk.addColorStop(0,'rgb('+sky+')'); dusk.addColorStop(.32,'rgba('+sky+',.96)');
    dusk.addColorStop(.71,'rgba('+sky+',.79)');dusk.addColorStop(1,'rgba('+sky+',.57)');
    g.fillStyle=dusk;g.fillRect(0,0,width,height);
    for(let i=0;i<20;i++) {
      const x=(i*89+13)%width,y=8+(i*i*7+i*13)%87;
      g.fillStyle=i%5?'#dbc49263':'#fff1bf99';g.fillRect(x,y,1,1);
    }
    for(const x of [5,width-6]) for(const y of [5,height-6]) {
      const dx=x<width/2?1:-1,dy=y<height/2?1:-1;
      for(let i=0;i<10;i++){
        g.fillStyle=i<6?'#d3b479':'#a28b64';g.fillRect(x+i*dx,y,1,1);g.fillRect(x,y+i*dy,1,1);
      }
      g.fillStyle='#e6c990';g.fillRect(x+3*dx,y+3*dy,2,2);
    }
    return back;
  }
  function glow(g,x,y,r,rgb,intensity) {
    if(intensity<=0)return;
    const halo=g.createRadialGradient(x,y,1,x,y,r);
    halo.addColorStop(0,'rgba('+rgb+','+intensity+')');halo.addColorStop(.46,'rgba('+rgb+','+intensity*.52+')');halo.addColorStop(1,'rgba('+rgb+',0)');
    g.fillStyle=halo;g.fillRect(x-r,y-r,2*r,2*r);
  }
  // <treasure-scene>
  // <hatch-scene>
  // <pattern-scene>
  function showCaption(s) {
    name.textContent=s.item.name;rank.textContent=s.item.rarity;
    ornament.hidden=true;name.hidden=false;rank.hidden=false;
  }
  function paintMaterial(s,t) {
    const g=picture, reveal=progress(t,s.reveal,s.reveal+260);
    g.globalAlpha=1;g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    if(reveal<=0)return;
    const cy=63+Math.round((1-reveal)*9);
    g.save();g.globalAlpha=reveal;
    glow(g,cx,cy,45,'177,222,176',.64);
    for(let i=0;i<5;i++){
      const a=i*2.399+1,r=29+i%3*4,rise=s.reduced?0:Math.sin(t/510+i)*3;
      spark(g,cx+Math.cos(a)*r,cy+Math.sin(a)*r*.55+rise,i%4===0?2:1,'#e1efbd');
    }
    const sheet=exhibitMaterialSheet75,cell=sheet.naturalWidth/6;
    if(cell)g.drawImage(sheet,s.id%6*cell,Math.floor(s.id/6)*cell,cell,cell,cx-25,cy-25,50,50);
    g.restore();
    if(name.hidden)showCaption(s);
  }
  function play() {
    bindRanch();
    const first=pending()[0];
    if(!first||scene||blocked())return;
    const {kind,id}=first, hatch=kind==='hatch', material=kind==='material';
    const item=hatch ? {name:SPECIES[id].name,rarity:'色違い'} : info(kind,id);
    const ur=item.rarity==='UR', pattern=kind==='pattern';
    const s={kind,id,item,ur,owner,first,queue:pending(),frame:0,last:-Infinity,start:performance.now(),
      duration:material?1450:ur?3650:2690,open:ur?2100:1340,reveal:material?40:ur?2300:1510,
      reduced:matchMedia('(prefers-reduced-motion: reduce)').matches};
    if(hatch) {
      s.open=3040;
      s.reveal=s.open+65;
      s.duration=5550;
      s.back=hatchBackdrop();
    } else if(pattern) {
      s.open=2690;
      s.reveal=s.open+1320;
      s.duration=6320;
      s.back=patternBackdrop();
    } else s.back=material?materialBackdrop():treasureBackdrop(s);
    picture.canvas.width=s.back.width;picture.canvas.height=s.back.height;scene=s;
    stage.dataset.kind=kind;stage.dataset.rank=hatch?'':item.rarity;
    heading.textContent=pattern?'装備の型紙を発見！':hatch?'たまごがかえった！':material?'レア素材発見':'お宝発見';
    name.hidden=true;rank.hidden=true;name.textContent='';rank.textContent='';ornament.hidden=false;
    stage.querySelector('.hatch-nickname')?.remove();
    stage.hidden=false;update();
    if(!material && !s.reduced){
      s.inflow=createInflow();
      startSceneSound(s);
    }
    function step(now) {
      if(scene!==s)return;
      if(state!==s.owner||document.hidden){stop();update();return;}
      const t=now-s.start;
      if(t>=s.duration){
        if(!blocked() && pending()[0]===s.first){
          if (hatch) finishHatch(s);
          else {
            pending().shift();
            if(!save(true))pending().unshift(s.first);
          }
        }
        stop();update();return;
      }
      if(now-s.last>=1000/30 && (!s.reduced || s.last===-Infinity)){
        const time=s.reduced?s.duration-180:t;
        if(pattern)paintPattern(s,time);
        else if(hatch)paintHatch(s,time);
        else if(material)paintMaterial(s,time);
        else paintTreasure(s,time);
        s.last=now;
      }
      s.frame=requestAnimationFrame(step);
    }
    step(s.start);
  }
  return {record,recordHatch,bindRanch,covered,eggshell};
})();
const renderBeforeRareDiscovery = renderUI;
renderUI = function(...args) {
  const result = renderBeforeRareDiscovery(...args);
  rareDiscovery.bindRanch();
  return result;
};
