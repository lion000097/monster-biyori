const pavingCatalog = Object.freeze({
  stone: {name:'石のタイル', unlock:1, price:100, layer:2},
  brick: {name:'レンガのタイル', unlock:1, price:500, layer:5},
  white: {name:'宮殿の白いタイル', unlock:1, price:100, layer:6},
  lightWood: {name:'明るい木床', unlock:3, price:100, layer:10},
  darkWood: {name:'深色の木床', unlock:3, price:100, layer:11},
  roseWood: {name:'彩り木床（くすみ赤）', unlock:5, price:100, layer:7},
  tealWood: {name:'彩り木床（青緑）', unlock:5, price:100, layer:8},
  honeyWood: {name:'彩り木床（はちみつ色）', unlock:5, price:100, layer:9}
});
const pavingNames = Object.fromEntries(Object.entries(pavingCatalog).map(([id,s])=>[id,s.name]));
const pavingPrices=Object.freeze(Object.fromEntries(Object.entries(pavingCatalog).map(([id,s])=>[id,s.price])));
function pavingLock(mode) {
  const item=pavingCatalog[mode];
  return item && state.villageLv<item.unlock ? '世界樹Lv'+item.unlock+'で解放' : '';
}
function roadSurface(x,y){
  const value=state.stoneTiles[keyXY(x,y)];
  return value===true?'stone':typeof value==='string'&&Object.hasOwn(pavingCatalog,value)&&value!=='stone'?value:'road';
}
function storedSurface(mode){return mode==='stone'?true:Object.hasOwn(pavingCatalog,mode)?mode:false;}
// The previous garden preview stored the color choice under these three keys.
const previewWoodIds=new Map([['roseStone','roseWood'],['tealStone','tealWood'],['honeyStone','honeyWood']]);
function normalizePaving(value){
  if(value===true)return true;
  if(typeof value!=='string')return false;
  const kind=previewWoodIds.get(value)||value;
  return kind!=='stone'&&Object.hasOwn(pavingCatalog,kind)?kind:false;
}
const flowerGrassTypes=new Set(['flowerGrassBlock','grassBloomPink','grassBloomCream','grassBloomViolet']);

function pavingRGB(r,g,b){
  const channel=v=>Math.max(0,Math.min(255,Math.round(v)));
  return (0xff000000|channel(b)<<16|channel(g)<<8|channel(r))>>>0;
}
// A 256×128 repeat in projected pixels. Its staggered butt joints cross cell boundaries.
const plankTextures=new Map();
const plankPalettes={
  7:[[176,117,106],[185,129,118],[169,110,101],[188,133,122],[177,121,110]],
  8:[[104,150,141],[113,162,153],[97,143,136],[116,166,157],[105,154,145]],
  9:[[202,153,81],[211,165,93],[195,146,76],[214,169,97],[203,157,85]],
  10:[[200,166,121],[209,178,133],[193,159,116],[212,182,138],[201,170,125]],
  11:[[126,88,68],[135,97,73],[116,83,67],[138,99,76],[124,89,70]]
};
function makePlankTexture(layer){
  const data=new Uint32Array(256*128);
  const timber=plankPalettes[layer];
  const joints=[0,49,22,81,37,65,13,92,47,74,6,59,28,95,17,53];
  for(let y=0;y<128;y++)for(let x=0;x<256;x++){
    const u=(x+2*y)&255,v=(2*y-x)&255,row=v>>4,across=v&15;
    const along=(u+joints[row])&255, split=100+(row%4)*9, second=along>=split;
    const pos=second?along-split:along, span=second?256-split:split;
    const grainPhase=(row*17+Number(second)*13)&63, base=timber[(3*row+Number(second)*2+(row>>2))%timber.length];
    let depth=0;
    if(across<2||pos<2)depth=-21;
    else if(across===2||pos<4)depth=11;
    else if(across===15||pos===span-1)depth=-7;
    else {
      const t=pos+grainPhase, bend=Math.round(1.5*Math.sin(t*.046+row));
      const groove=(across+bend+row)%13;
      const band=(groove===4||groove===5)&&((t+row*3)%65)<39;
      depth=band?-13:(groove===6&&t%57<31)?7:(groove===10&&t%39<23)?-8:0;
      depth+=2*Math.sin((across+bend)*.84);
      if((row+Number(second))%3===0){
        const dx=(pos-span*.54)/17,dy=(across-8)/3.2, ring=dx*dx+dy*dy;
        if(ring>.43&&ring<1.16)depth-=9;
        if(ring<.14)depth-=15;
      }
      depth+=((x*13+y*7+(x>>2)*5)&3)-1.5;
    }
    data[y*256+x]=pavingRGB(base[0]+depth,base[1]+depth*.9,base[2]+depth*.75);
  }
  return data;
}
function plankPixel(layer,x,y){
  if(!plankTextures.has(layer))plankTextures.set(layer,makePlankTexture(layer));
  return plankTextures.get(layer)[(y&127)*256+(x&255)];
}
const fallbackPavingTiles=new Map();
function fallbackPaving(x,y,season,kind){
  const layer=pavingCatalog[kind].layer, left=(x-y)*32-32,top=(x+y)*16;
  const key=[kind,left&255,top&127].join('/');
  if(fallbackPavingTiles.has(key))return fallbackPavingTiles.get(key);
  const surface=pixelSprite(64,32,g=>{
    const data=g.createImageData(64,32),px=new Uint32Array(data.data.buffer);
    for(let j=0;j<32;j++){
      const edge=Math.abs(2*j+1-32);
      for(let i=edge;i<64-edge;i++)px[j*64+i]=plankPixel(layer,left+i,top+j);
    }
    g.putImageData(data,0,0);
  });
  if(fallbackPavingTiles.size>=160)fallbackPavingTiles.clear();
  fallbackPavingTiles.set(key,surface);return surface;
}
