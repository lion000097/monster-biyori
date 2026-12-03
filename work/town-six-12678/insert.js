// Local four-view replacement artwork. The simulation supplies the existing phase75.
const townSixPaint78=(()=>{
  const frames=__BANK__;
  const cache=new Map();
  function read(type,dir,phase=0) {
    const f=validFacing(dir),views=frames[type][f];
    if(!Object.hasOwn(views,phase))phase=0;
    const key=type+'/'+f+'/'+phase;
    if(cache.has(key))return cache.get(key);
    const [n,x,y,w,h,stream]=views[phase];
    const art=document.createElement('canvas');art.width=art.height=n;
    const g=art.getContext('2d');
    if(phase)g.drawImage(read(type,f),0,0);
    const block=phase?g.getImageData(x,y,w,h):g.createImageData(w,h);
    const data=inflateCharacter12523(Uint8Array.from(atob(stream),v=>v.charCodeAt(0)));
    if(phase){for(let k=0;k<data.length;k++)block.data[k]^=data[k];}
    else block.data.set(data);
    g.putImageData(block,x,y);cache.set(key,art);return art;
  }
  // Use the same occlusion-aware dusk compositor as the existing window lights.
  // A different phase changes only glass or lantern pixels. Ropes and paper stay dark.
  const masks=new WeakMap();
  function localized(type,f,art){
    if(type!=='spiritChime'&&type!=='traderTent')return null;
    if(masks.has(art))return masks.get(art);
    const base=read(type,f);
    if(art===base)return null;
    const p=type==='spiritChime'?3:1;
    const [,x,y,w,h]=frames[type][f][p];
    const day=art.getContext('2d').getImageData(x,y,w,h).data;
    const plain=base.getContext('2d').getImageData(x,y,w,h).data;
    const target=new Uint8ClampedArray(day.length);
    for(let j=0;j<day.length;j+=4){
      const delta=Math.max(day[j]-plain[j],day[j+1]-plain[j+1],day[j+2]-plain[j+2]);
      if(!day[j+3]||delta<=0)continue;
      if(type==='traderTent'&&y+Math.floor(j/4/w)>124)continue;
      const gain=type==='spiritChime'?.92:1;
      const coverage=Math.min(1,delta/(type==='spiritChime'?22:46));
      target[j]=day[j]*gain;target[j+1]=day[j+1]*gain;target[j+2]=day[j+2]*gain;target[j+3]=Math.round(255*coverage);
    }
    const glow={x,y,w,h,day,target};masks.set(art,glow);return glow;
  }
  return {read,localized,has:type=>Object.hasOwn(frames,type)};
})();
