// Paint only visible menu previews, in small batches. Offscreen lists need
// neither sprite decoding nor a canvas paint until the player scrolls to them.
const previewSelector12645='[data-postcard-season], [data-facility-art], [data-treasure-index]';
const previewWatched12645=new Map(), previewQueue12645=new Set();
let previewFrame12645=0;
const previewObserver12645=typeof IntersectionObserver==='function'?new IntersectionObserver(entries=>{
  for(const {target,isIntersecting} of entries){
    if(!previewWatched12645.has(target))continue;
    previewWatched12645.set(target,isIntersecting);
    if(isIntersecting)previewQueue12645.add(target);
    else previewQueue12645.delete(target);
  }
  requestPreviewPaint12645();
},{rootMargin:'48px'}):null;
function requestPreviewPaint12645(){
  if(!previewFrame12645&&previewQueue12645.size)previewFrame12645=requestAnimationFrame(flushPreviewPaint12645);
}
function flushPreviewPaint12645(){
  previewFrame12645=0;
  const started=performance.now();
  for(const el of previewQueue12645){
    previewQueue12645.delete(el);
    if(el.isConnected)paintPreview12645(el);
    if(performance.now()-started>=5)break;
  }
  requestPreviewPaint12645();
}
function paintPreview12645(el){
  const g=el.getContext('2d');
  g.imageSmoothingEnabled=false;
  g.clearRect(0,0,el.width,el.height);
  if(el.hasAttribute('data-postcard-season')){
    g.drawImage(postcardArt(Number(el.dataset.postcardSeason)),0,0);
    return;
  }
  const art=el.hasAttribute('data-facility-art')
    ?spriteBuildingV161(el.dataset.facilityArt,Number(el.dataset.artLevel),Number(el.dataset.artFacing))
    :spriteTreasureV161(Number(el.dataset.treasureIndex));
  g.drawImage(art,0,0,el.width,el.height);
}
function paintVillageCanvases(panel = $('tabBody')){
  for(const el of previewWatched12645.keys()){
    if(el.isConnected)continue;
    previewObserver12645?.unobserve(el);
    previewWatched12645.delete(el);
    previewQueue12645.delete(el);
  }
  for(const el of panel.querySelectorAll(previewSelector12645)){
    if(!previewObserver12645||!el.isConnected){paintPreview12645(el);continue;}
    if(previewWatched12645.has(el)){
      if(previewWatched12645.get(el))previewQueue12645.add(el);
    }else{
      previewWatched12645.set(el,false);
      previewObserver12645.observe(el);
    }
  }
  requestPreviewPaint12645();
}
