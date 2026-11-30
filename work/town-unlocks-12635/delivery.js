function passUpdateParcel(dialog,advance) {
  const parcel=dialog.querySelector('.delivery-parcel');
  if(dialog.dataset.parcelOpened || !parcel?.animate || matchMedia('(prefers-reduced-motion: reduce)').matches)return false;
  if(dialog.dataset.passingParcel)return true;
  dialog.dataset.passingParcel='true';
  const button=dialog.querySelector('button'),scene=dialog.querySelector('.scene-window91');
  const parcelBox=parcel.getBoundingClientRect(),sceneBox=scene.getBoundingClientRect();
  const dx=sceneBox.left+sceneBox.width*.63-parcelBox.left-parcelBox.width/2;
  button.setAttribute('aria-busy','true');
  const motion=parcel.animate([
    {transform:'translate(0,0) rotate(0deg)',opacity:1},
    {transform:'translate('+dx*.58+'px,-20px) rotate(-6deg) scale(1.14)',offset:.55},
    {transform:'translate('+dx+'px,-5px) rotate(2deg) scale(1.06)',opacity:.9,offset:.84},
    {transform:'translate('+dx+'px,-8px) scale(.96)',opacity:0}
  ],{duration:700,easing:'ease-in-out',fill:'forwards'});
  dialog.addEventListener('close',()=>motion.cancel(),{once:true});
  motion.finished.then(()=>{
    if(!dialog.open)return;
    dialog.dataset.parcelOpened='true';button.removeAttribute('aria-busy');advance();
  },()=>{});
  return true;
}
function introduceUpdateDelivery(dialog,level,types) {
  updateDeliveryDialog=dialog;
  dialog.classList.add('update-delivery');
  dialog.addEventListener('close',()=>{if(updateDeliveryDialog===dialog)updateDeliveryDialog=null;},{once:true});
  dialog.querySelector('.ceremony-label91').textContent='しろガオのお届け便';
  dialog.querySelector('header').textContent='しろガオからのお届けもの';
  dialog.querySelector('.intro-tree91').hidden=true;
  const courier=dialog.querySelector('.courier91');
  const parcel=document.createElement('canvas');parcel.className='delivery-parcel';parcel.width=45;parcel.height=42;
  const g=parcel.getContext('2d');
  function polygon(color,points) {
    g.fillStyle=color;g.beginPath();points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill();
  }
  polygon('#563e39',[[2,15],[7,9],[16,7],[12,4],[15,0],[21,2],[24,7],[30,1],[36,2],[36,7],[31,10],[42,14],[43,31],[24,42],[3,33]]);
  polygon('#c18452',[[4,16],[23,24],[23,39],[5,32]]);
  polygon('#93604a',[[24,24],[41,16],[40,31],[24,39]]);
  polygon('#f7d99a',[[4,14],[20,6],[40,14],[23,23]]);
  polygon('#f5bf71',[[14,3],[18,3],[23,9],[18,8]]);
  polygon('#f7ce89',[[25,9],[30,4],[34,3],[32,7]]);
  polygon('#53656a',[[11,11],[15,9],[35,17],[31,20]]);
  polygon('#647e75',[[28,9],[32,11],[13,20],[9,18]]);
  polygon('#72877a',[[9,18],[14,20],[14,35],[10,34]]);
  polygon('#4d6161',[[31,20],[35,18],[35,34],[31,36]]);
  polygon('#fff0be',[[18,14],[21,12],[27,14],[24,17],[20,17]]);
  polygon('#ab6f3c',[[18,14],[21,16],[24,16],[27,14],[25,18],[20,19]]);
  courier.append(parcel);
  const greeting=dialog.querySelector('.greeting91');
  greeting.querySelector('p').textContent='アップデートで追加された施設を送るね！';
  const counts=new Map();
  for(const type of types) {
    const category=treeUnlockGroups91(__CAT__[type].unlock).find(g=>g.types.includes(type))?.label;
    if(category)counts.set(category,(counts.get(category)||0)+1);
  }
  const detail=document.createElement('span');detail.className='delivery-detail';
  detail.textContent='世界樹 Lv.'+level+'　'+[...counts].map(([label,n])=>label+' '+n+'種').join('・');
  greeting.querySelector('div').append(detail);
  dialog.querySelector('button').textContent='包みを開ける';
}
