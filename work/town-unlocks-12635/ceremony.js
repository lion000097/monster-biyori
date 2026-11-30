const ceremonyMasters91 = __ART__;
const ceremonyImages91 = new Map();
function ceremonyMaster91(type) {
  if (!Object.hasOwn(ceremonyMasters91,type)) return null;
  if (!ceremonyImages91.has(type)) {
    const image = new Image();
    image.src = ceremonyMasters91[type];
    ceremonyImages91.set(type,image);
  }
  return ceremonyImages91.get(type);
}
function ceremonyArt91(type,level) {
  const b={type,level,x:0,y:0,facing:0};
  const facility=smallTower(b)?compactTowerFrame(0,level,false):townFacilities1263.mapFrame(type,level,0,'ripe');
  return gardenMapFrame(b,0,true,true) || quietArt.map(b,0,true) || facility?.art ||
    (__TOWN__[type] && townMapArt(b,0,true,0)) || spriteBuildingV161(type,level,0);
}
function paintCeremonyArt91(canvas,type,level,master) {
  const source=master?.naturalWidth?master:ceremonyArt91(type,level);
  if (!source?.width || !source?.height) return false;
  let x=0,y=0,w=source.width,h=source.height;
  if (source!==master) {
    const temp=document.createElement('canvas');
    temp.width=w;temp.height=h;
    const g=temp.getContext('2d',{willReadFrequently:true});
    g.drawImage(source,0,0);
    const rgba=g.getImageData(0,0,w,h).data;
    let left=w,right=-1,top=h,bottom=-1;
    for(let row=0;row<h;row++) for(let col=0;col<w;col++) {
      if(rgba[(row*w+col)*4+3]<16) continue;
      left=Math.min(left,col);right=Math.max(right,col);
      top=Math.min(top,row);bottom=Math.max(bottom,row);
    }
    if(right<left) return false;
    x=left;y=top;w=right-left+1;h=bottom-top+1;
  }
  canvas.width=w;canvas.height=h;
  canvas.getContext('2d').drawImage(source,x,y,w,h,0,0,w,h);
  const scene=canvas.closest('.scene-window91');
  const m=buildingMeta(type);
  const wide=0.41+Math.min(6,m.w+m.h)*0.048;
  const tall=type==='worldtree'?0.68:Math.min(.76,.51+(m.w+m.h)*.04);
  const k=Math.min(scene.clientWidth*wide/w,scene.clientHeight*tall/h,source===master?1.25:1.8);
  canvas.style.width=Math.max(1,Math.round(w*k))+'px';
  canvas.dataset.master=source===master?'yes':'no';
  return true;
}
function celebrateFacilities91(level,delivery=null) {
  const groups=treeUnlockGroups91(level);
  const types=delivery?delivery.types:groups.flatMap(group=>group.types);
  const dialog=document.createElement('dialog');
  dialog.className='facility-celebration91 folio91';
  dialog.setAttribute('aria-labelledby','facility-title91');
  dialog.innerHTML='<div class="folio-head91"><div class="ceremony-label91"></div><header aria-live="polite" id="facility-title91"></header></div>'+
    '<div class="scene-window91" aria-hidden="true"><div class="intro-land91"><canvas class="intro-tree91"></canvas><div class="courier91"><img alt=""></div></div>'+
    '<div class="stage91" hidden><canvas></canvas></div><i class="scene-motes91"></i></div>'+
    '<div class="folio-paper91"><section class="greeting91"><div><small>しろガオ</small><p></p></div></section>'+
    '<p class="description91"></p><footer><span></span><button type="button"></button></footer></div>';
  const title=dialog.querySelector('header'),label=dialog.querySelector('.ceremony-label91');
  const intro=dialog.querySelector('.greeting91'),land=dialog.querySelector('.intro-land91');
  const stage=dialog.querySelector('.stage91'),building=stage.querySelector('canvas'),tree=land.querySelector('canvas');
  const description=dialog.querySelector('.description91'),count=dialog.querySelector('footer span'),button=dialog.querySelector('button');
  let index=-1,timers=[],resize=null;
  const stopPaint=()=>{timers.forEach(clearTimeout);timers=[];};
  function paint() {
    if(!dialog.open) return;
    if(index<0) {if(!delivery)paintCeremonyArt91(tree,'worldtree',level,null);return;}
    const type=types[index];paintCeremonyArt91(building,type,1,ceremonyMaster91(type));
  }
  function refresh() {
    stopPaint();
    const master=index<0?null:ceremonyMaster91(types[index]);
    const current=index;
    if(master && !master.complete)master.addEventListener('load',()=>{if(dialog.open && index===current)paint();},{once:true});
    paint();
    // Some map atlases become available shortly after loading a save.
    for(const delay of [140,480,1200])timers.push(setTimeout(paint,delay));
  }
  land.querySelector('img').src=__LION__.src;
  label.textContent='世界樹の成長';
  title.textContent='世界樹が Lv.'+level+' に成長！';
  intro.querySelector('p').textContent=types.length?'新しく置ける'+groups.map(g=>g.label).join('と')+'を'+types.length+'種類紹介するね。':'世界樹がまたひとつ大きくなったよ！';
  button.textContent=types.length?'次へ':'牧場に戻る';
  dialog.addEventListener('close',()=>{stopPaint();resize?.disconnect();dialog.remove();},{once:true});
  if(delivery)introduceUpdateDelivery(dialog,level,types);
  document.body.append(dialog);dialog.showModal();button.focus({preventScroll:true});
  if(types.length)ceremonyMaster91(types[0]);
  refresh();
  if(typeof ResizeObserver!=='undefined') {resize=new ResizeObserver(paint);resize.observe(dialog.querySelector('.scene-window91'));}
  button.onclick=()=>{
    if(delivery && index<0 && passUpdateParcel(dialog,()=>button.click()))return;
    if(delivery && index>=0 && !acknowledgeUpdateDelivery(delivery,types[index],dialog))return;
    if(++index>=types.length){dialog.close();return;}
    const type=types[index],spec=__CAT__[type];
    intro.hidden=true;land.hidden=true;stage.hidden=false;
    title.textContent=spec.name+'を解放！';
    const category=treeUnlockGroups91(spec.unlock).find(g=>g.types.includes(type))?.label||'施設';
    label.textContent=(delivery?'お届けもの':'世界樹の成長')+'　／　Lv.'+spec.unlock+'　'+category;
    description.removeAttribute('role');description.textContent=spec.desc;
    count.textContent=(index+1)+' / '+types.length;
    button.textContent=index+1===types.length?'受け取る':'次へ';
    building.width=1;building.height=1;
    refresh();
    if(index+1<types.length)ceremonyMaster91(types[index+1]);
    stage.classList.remove('reveal91');void stage.offsetWidth;stage.classList.add('reveal91');
    playTown75([392,494,587,784],.023);
  };
}
