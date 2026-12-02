const terrainPictures=new Map();
function terrainPreview91(id){
  if(terrainPictures.has(id))return terrainPictures.get(id);
  const source={roadErase:'road',pondErase:'pond',bridgeErase:'plankBridge',clear:'grass'}[id]||id;
  const bridge=bridgeSpecs[source];
  const sample=(x,y,kind,mask=(kind==='pond'?0:255))=>meadowTerrain?meadowTerrain.tile(x,y,'春',kind,[],mask):kind==='white'?palaceRoadTile(x,y,[]).canvas:groundArt(x,y,'春',kind);
  const out=pixelSprite(112,66,g=>{
    g.imageSmoothingEnabled=false;
    if(bridge){
      const atlas=bridgeAtlas[source+'-x'];
      const scale=source==='archBridge'?.70:.98;
      g.save();g.translate(source==='archBridge'?33:56,source==='archBridge'?18:25);g.scale(scale,scale);
      for(let i=0;i<bridge.length;i++)g.drawImage(sample(i,0,'pond',255),32*i-32,16*i);
      for(let i=0;i<=atlas.depth.length;i++)g.drawImage(atlas.image,0,i*atlas.height,atlas.width,atlas.height,-atlas.left,-atlas.top,atlas.width,atlas.height);
      g.restore();
    }else if(id==='clear'&&meadowTerrain){
      g.drawImage(sample(0,0,'grass'),22,29,74,37);g.save();g.translate(56,48);g.scale(.60,.60);meadowTerrain.drawObstacle(g,'tree',-1,0);meadowTerrain.drawObstacle(g,'stone',0,-1);g.restore();
    }else{
      g.drawImage(sample(2,2,source),6,8,100,50);
    }
    if(id.endsWith('Erase')){
      g.fillStyle='#ae584d';g.fillRect(79,41,20,12);g.fillRect(82,38,14,18);
      g.fillStyle='#fff5d6';g.fillRect(83,46,12,3);
    }
  });
  const preview={canvas:out,url:out.toDataURL()};terrainPictures.set(id,preview);return preview;
}
function terrainChoice(id){
  const spec=pavingCatalog[id],bridge=bridgeSpecs[id],isClear=id==='clear';
  const active=isClear?clearMode:terrainMode===id,lock=pavingLock(id);
  const name=spec?.name||bridgeNames[id]||terrainModeLabel12657[id];
  const label=name.replace(/^彩り木床（(.+)）$/,'$1').replace(/(レンガの|宮殿の白い)(タイル)/,'<b class="terrain-word">$1</b><wbr><b class="terrain-word">$2</b>');
  const detail=lock|| (spec?spec.price+'G / マス':bridge?bridge.length+'×1 マス':isClear?'木35G・石20G':id==='pond'||id==='road'?'無料':'');
  const action=isClear?'id="terrainClear12657" data-v16-action="terrainClear"':'data-v16-action="terrain" data-id="'+id+'"';
  return `<button type="button" class="small-button terrain-choice ${active?'primary':'secondary'}" ${action} aria-pressed="${active}" aria-label="${name}${detail?'　'+detail:''}" ${lock?'disabled':''}><img src="${terrainPreview91(id).url}" alt="" width="112" height="66"><span>${label}</span>${detail?'<small>'+detail+'</small>':''}</button>`;
}
function terrainMenu(){
  const group=(label,ids,extra='')=>`<section role="group" aria-label="${label}" class="info-card"><strong>${label}</strong><div class="terrain-choices">${ids.map(terrainChoice).join('')}</div>${extra}</section>`;
  const rotation=bridgeSpecs[terrainMode]?`<button type="button" class="small-button secondary" data-bridge-rotate>向き：${bridgeAxis==='x'?'横 ↘':'縦 ↙'}　↻</button>`:'';
  return '<div id="terrainTools12612"><p class="help">道・タイル・池はドラッグで1列に配置。整地は囲った範囲の木と石を撤去するよ。</p>'+
    group('道と池',['road','stone','brick','white','pond'])+
    group('木床タイル',['lightWood','darkWood'])+group('彩り木床',['roseWood','tealWood','honeyWood'])+
    group('橋',['archBridge','plankBridge'],'<p class="help">池に架けて両端を道につなげよう。反り橋は向きを変更、板橋はドラッグで連続設置できるよ。</p>'+rotation)+
    group('消す',['roadErase','pondErase','bridgeErase','clear'])+
    ((terrainMode||clearMode)?'<div class="facility-actions"><button type="button" class="small-button secondary" data-v16-action="terrainOff">× 解除</button></div>':'')+'</div>';
}
