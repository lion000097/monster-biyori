const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const [sheet,objects,water,outputDir]=process.argv.slice(2);
if(!sheet||!objects||!water||!outputDir) throw Error('Supply the ground sheet, obstacle sheet, water sheet and output directory.');
const destination=path.resolve(outputDir);
fs.mkdirSync(destination,{recursive:true});
const W=512,H=256;
const mod=(n,l)=>(n%l+l)%l;
const mix=(a,b,t)=>a+(b-a)*t;
function ramp(t){t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)}
function hash(x,y,s=0){
 let n=Math.imul((x|0)+Math.imul(s+7,21701),16959743)^Math.imul((y|0)-Math.imul(s+3,25301),2246822519);
 n=Math.imul(n^(n>>>15),3266489917);return ((n^(n>>>16))>>>0)/4294967296;
}
function field(x,y,cols,rows,s){
 const px=x*cols/W,py=y*rows/H,u=Math.floor(px),v=Math.floor(py);
 const f=(a,b)=>hash(mod(a,cols),mod(b,rows),s);
 return mix(mix(f(u,v),f(u+1,v),ramp(px-u)),mix(f(u,v+1),f(u+1,v+1),ramp(px-u)),ramp(py-v));
}
const size=168;
function mirrored(i){const t=mod(i,size*2);return t<size?t:size*2-1-t}
function material(src,x,y,seed){
 const a=Math.floor(x/64),b=Math.floor(y/64),u=ramp((mod(x,64)-18)/28),v=ramp((mod(y,64)-18)/28);
 const sample=(i,j,k)=>{
  const h=hash(mod(i,8),mod(j,4),seed),jitter=hash(mod(i,8),mod(j,4),seed+1);
  const sx=mirrored(Math.floor(h*997)+(h>.5?-x:x));
  const sy=mirrored(Math.floor(jitter*985)+(jitter>.5?-y:y));
  return src[3*(sy*size+sx)+k];
 };
 return [0,1,2].map(k=>mix(mix(sample(a,b,k),sample(a+1,b,k),u),mix(sample(a,b+1,k),sample(a+1,b+1,k),u),v));
}
function seasonalBase(rgb,means,target,strength,ambient){
 return rgb.map((c,k)=>Math.max(0,Math.min(255,Math.round((target[k]+(c-means[k])*strength+ambient[k])/2)*2)));
}
const lay=[];
let total=0;
for(let j=0;j<32;j++){
 const h=j%2?32-lay[j-1].h:13+Math.floor(hash(j,0,90)*6);
 const widths=[],starts=[];
 let sum=0;
 for(let k=0;k<16;k++){
  starts.push(sum);
  const w=k%2?64-widths[k-1]:24+Math.floor(hash(j,k,91)*15);
  widths.push(w);sum+=w;
 }
 lay.push({lo:total,h,widths,starts,shift:Math.floor(hash(j,0,93)*40)});total+=h;
}
function flagstone(x,y,grain){
 const u=mod(x+.5+2*(y+.5),512),v=mod(2*(y+.5)-(x+.5),512);
 const row=lay.findIndex(r=>v<r.lo+r.h),r=lay[row];
 const across=mod(u+r.shift,512),col=r.starts.findLastIndex(s=>across>=s);
 const s=across-r.starts[col],t=v-r.lo,w=r.widths[col],h=r.h, end=w-s,base=h-t;
 const turn=hash(col,row,41),d=Math.min(s,end,t,base,(s+t)*.71-.8,(end+base)*.71-.4);
 const face=[[176,180,162],[179,180,167],[173,183,173],[184,184,165],[168,177,168],[188,187,170]][Math.floor(turn*6)];
 const variation=grain*.21+((hash(x,y,201)-.5)*2);
 let light=0;
 if(d<1.24)return [128,141,128].map(c=>c+variation);
 if(d<2.5)light=(s<2.8||t<2.7)?14:-11;
 else if((s<4.3||t<3.5)&& (s+t+turn*8)%14<9)light=8;
 else if(d<3.8&&(end<3.9||base<3.9))light=-5;
 if(turn<.12&&t>h*.35&&t<h*.74&&Math.abs(s-(w*.54+(t-h*.5)*.55))<.85)light-=12;
 return face.map(c=>c+light+variation);
}
async function buildMaterials(){
 const meta=await sharp(sheet).metadata(),half=Math.floor(meta.width/2),margin=4;
 const patches=await Promise.all([0,1].map(i=>sharp(sheet).extract({left:i?half+margin:margin,top:margin,width:half-2*margin,height:meta.height-2*margin}).resize(size,size,{kernel:'lanczos2'}).removeAlpha().raw().toBuffer()));
 const means=patches.map(p=>[0,1,2].map(k=>{let n=0;for(let i=k;i<p.length;i+=3)n+=p[i];return n/(p.length/3)}));
 const waterPatch=await sharp(water).resize(size,size,{kernel:'lanczos2'}).removeAlpha().raw().toBuffer();
 const image=Buffer.alloc(W*H*5*3);
 const paint=(layer,x,y,values)=>{const i=3*((layer*H+mod(y,H))*W+mod(x,W));for(let k=0;k<3;k++)image[i+k]=Math.max(0,Math.min(255,Math.round(values[k])))};
 const details=(x,y,code)=>{image[3*((3*H+mod(y,H))*W+mod(x,W))+2]=code};
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const grass=material(patches[0],x,y,51),sand=material(patches[1],x,y,52);
  const swale=(field(x,y,7,5,61)-.5)*7+(field(x,y,17,13,62)-.5)*4;
  const g=seasonalBase(grass,means[0],[152,190,118],.74,[swale,swale*.85,swale*.54]);
  const e=seasonalBase(sand,means[1],[213,183,132],.79,[swale*.70,swale*.68,swale*.54]);
  paint(0,x,y,g);paint(1,x,y,e);paint(2,x,y,flagstone(x,y,sand[0]-means[1][0]));
  const bank=.52*field(x,y,23,23,65)+.32*field(x,y,64,32,66)+.16*hash(x,y,67);
  const pool=.42*field(x,y,13,19,70)+.33*field(x,y,31,38,71)+.19*field(x,y,53,68,72)+.06*hash(x,y,73);
  paint(3,x,y,[255*bank,255*pool,0]);
  const ripple=material(waterPatch,x,y,103);
  const luma=Math.max(0,Math.min(255,Math.round((ripple[0]*.68+ripple[1]*.32)/2)*2));
  paint(4,x,y,[luma,luma,luma]);
 }
 // Ripple marks form small horizontal groups at irregular world-space positions.
 for(let j=0;j<125;j++){
  const x=Math.floor(hash(j,0,95)*W),y=Math.floor(hash(j,1,95)*H),w=3+Math.floor(hash(j,2,95)*9);
  for(let i=0;i<w;i++){
   if(i===w-2&&j%3===1)continue;
   details(x+i,y+(i<w*.23||i>=w*.86?0:1),i>w*.30&&i<w*.75?(j%4===0?170:140):94);
  }
  if(j%3!==0){const dx=3+Math.floor(hash(j,3,95)*7);for(let i=0;i<3+j%4;i++)details(x+dx+i,y+3,76)}
  if(j%6===0){details(x+w+3,y-2,172);details(x+w+4,y-2,120)}
 }
 for(let j=0;j<370;j++){
  const x=Math.floor(hash(j,0,104)*W),y=Math.floor(hash(j,1,104)*H);
  const count=1+(j%4===0?2:0);
  for(let k=0;k<count;k++){
   const dx=k?Math.floor(hash(j,k,110)*9)-4:0,dy=k?Math.floor(hash(j,k,111)*6)-3:0;
   const wide=1+Math.floor(hash(j,k,112)*4);
   for(let i=0;i<wide;i++){details(x+dx+i,y+dy,230);if(wide>2)details(x+dx+i+Number(i===0),y+dy+1,203)}
  }
 }
 for(let j=0;j<195;j++){
  const x=Math.floor(hash(j,0,115)*W),y=Math.floor(hash(j,1,115)*H);
  const i=3*(y*W+x),g=[image[i],image[i+1],image[i+2]];
  for(let k=0;k<2+j%3;k++){
   const dx=Math.floor(hash(j,k,116)*8),dy=Math.floor(hash(j,k,117)*4);
   paint(0,x+dx,y+dy,[g[0]+3,g[1]-5,g[2]-4]);if(k%2===0)paint(0,x+dx+1,y+dy+1,[g[0]+11,g[1]-1,g[2]+1]);
  }
 }
 await sharp(image,{raw:{width:W,height:H*5,channels:3}}).png({compressionLevel:9}).toFile(path.join(destination,'materials.png'));
}
async function buildObjects(){
 const {data,info}=await sharp(objects).ensureAlpha().raw().toBuffer({resolveWithObject:true});
 const layers=[],cw=56,ch=54,sizes=[[44,43],[37,46],[43,36],[25,21],[31,23],[32,18]];
 for(let i=0;i<6;i++){
  const col=i%3,row=Math.floor(i/3);
  const left=col*info.width/3,right=(col+1)*info.width/3,top=row*info.height/2,bottom=(row+1)*info.height/2;
  let x0=right,y0=bottom,x1=left,y1=top;
  for(let y=top;y<bottom;y++)for(let x=left;x<right;x++){
   if(data[4*(y*info.width+x)+3]<155)continue;
   x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);
  }
  const [w,h]=sizes[i];
  const part=await sharp(objects).extract({left:x0,top:y0,width:x1-x0+1,height:y1-y0+1}).resize(w,h,{fit:'contain',kernel:'lanczos2',background:{r:0,g:0,b:0,alpha:0}}).ensureAlpha().raw().toBuffer();
  for(let p=0;p<part.length;p+=4){
   if(part[p+3]<105){part.fill(0,p,p+4);continue}
   part[p+3]=255;
   if(row===0&&part[p+1]>part[p]*.91&&part[p+1]>part[p+2]*1.38){
    const [r,g,b]=part.subarray(p,p+3);part[p]=r*.79+g*.06;part[p+1]=g*.91+9;part[p+2]=b*.86+13;
   }
   for(let k=0;k<3;k++)part[p+k]=Math.min(255,Math.round(part[p+k]/5)*5);
  }
  const bytes=await sharp(part,{raw:{width:w,height:h,channels:4}}).png().toBuffer();
  layers.push({input:bytes,left:col*cw+Math.floor((cw-w)/2),top:row*ch+ch-h-2});
 }
 await sharp({create:{width:cw*3,height:ch*2,channels:4,background:{r:0,g:0,b:0,alpha:0}}}).composite(layers).png({palette:true,colours:192,dither:0,compressionLevel:9}).toFile(path.join(destination,'scenery.png'));
}
Promise.all([buildMaterials(),buildObjects()]).catch(err=>{console.error(err);process.exitCode=1});
