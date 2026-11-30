// Bake species-specific, material-specific pixel colours into the existing native cells.
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const localPlanes = require('./local-planes.cjs');
const stabilize = require('./continuity.cjs');
const A = __dirname, root = path.resolve(process.argv[2]);
const read = file => fs.readFileSync(path.join(A,file),'utf8');
const lines = file => read(file).split(/\r?\n/).map(s=>s.trim()).filter(s=>s && !s.startsWith('#'));
const parseRgb = h => [0,2,4].map(i=>parseInt(h.slice(i,i+2),16));
const ramps = Object.fromEntries(lines('ramps.txt').map(row=>{
  const [name,...colors]=row.split(/\s+/); if(colors.length!==8)throw new Error(name);return [name,colors.map(parseRgb)];
}));
const clamp = x => Math.max(0,Math.min(1,x));
const mix = (a,b,t) => a+(b-a)*t;
const smooth = x => {const t=clamp(x);return t*t*(3-2*t);};
// Per-material value contrast, highlight lift, and locally bounded relief.
// Each uses the original connected light and dark planes as its starting point.
const finish={
  fur:[1.02,.006,.037],plume:[1.08,.019,.060],scale:[1.07,.016,.052],
  skin:[1.00,.004,.021],ore:[1.16,.035,.075],stone:[1.09,.004,.053],
  glass:[1.13,.038,.048],leaf:[1.07,.016,.052],wood:[1.04,.006,.044],
  water:[1.12,.032,.040],flame:[1.04,.036,.023],shell:[1.11,.020,.066],
  petal:[1.015,.009,.032],cloth:[1.05,.005,.035]
};
const Y=rgb=>(.245*rgb[0]+.585*rgb[1]+.17*rgb[2])/255;
function lab(rgb) {
 const [r,g,b]=Array.from(rgb,v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4;});
 const l=Math.cbrt(.41222147*r+.53633254*g+.05144599*b),m=Math.cbrt(.2119035*r+.6806995*g+.107397*b),s=Math.cbrt(.08830246*r+.28171884*g+.62997870*b);
 return [.21045425*l+.79361779*m-.00407205*s,1.9779985*l-2.4285922*m+.4505937*s,.025904*l+.7827718*m-.8086758*s];
}
function material(spec) {
 const [,family,texture,bias]=spec.match(/^([a-z]+)\.([a-z]+)([+-]\d+)?$/)||[];
 if(!ramps[family]||!finish[texture])throw new Error('Unknown material '+spec);
 return {family,texture,bias:(Number(bias)||0)/100};
}
const designs=lines('designs.txt').map(row=>{
 const [k,note,entries]=row.split('|');
 const anchors=entries==='previous'?[]:entries.split(' ').map(pair=>{const [hex,mat]=pair.split('=');return {lab:lab(parseRgb(hex)),...material(mat)};});
 return {k:Number(k),note,anchors,regions:[]};
});
for (const s of lines('regions.txt')) {
 const [k,x0,y0,x1,y1,mat,bias,alpha,low,high]=s.split(/\s+/);
 designs[+k].regions.push({x0:+x0,y0:+y0,x1:+x1,y1:+y1,...material(mat),bias:+bias/100,alpha:+alpha,low:+low,high:+high});
}
function matchPaint(rgb,anchors) {
 const v=lab(rgb);
 const closest=anchors.map(m=>{
  const d=(v[0]-m.lab[0])**2+2.5*(v[1]-m.lab[1])**2+2.5*(v[2]-m.lab[2])**2;
  return {m,d};
 }).sort((a,b)=>a.d-b.d).slice(0,3);
 // A swatch the artist selected carries its exact material.
 if(closest[0].d<1e-10)return [{...closest[0].m,w:1}];
 const weights=closest.map(a=>1/(.000035+a.d)**2.6),sum=weights.reduce((a,b)=>a+b,0);
 return closest.map(({m},i)=>({...m,w:weights[i]/sum}));
}
const knots=[0,.135,.275,.42,.565,.71,.855,1];
function shade(m,v,relief) {
 const [contrast,shine,reliefAmount]=finish[m.texture];
 const dark=smooth(v/.14),light=smooth((1-v)/.12);
 const t=clamp(v+((v-.53)*(contrast-1)+m.bias+shine*smooth((v-.56)/.27)+relief*reliefAmount)*(.38+.62*dark*light));
 const level=Math.max(0,Math.min(6,knots.findIndex((x,i)=>i>0&&t<=x)-1));
 const blend=(t-knots[level])/(knots[level+1]-knots[level]),ramp=ramps[m.family];
 return ramp[level].map((v,c)=>mix(v,ramp[level+1][c],clamp(blend)));
}
function paint(source,sp,design) {
 const {side}=sp, area=side*side, stride=area*4, result=Buffer.alloc(source.length),lookup=new Map();
 for(let tile=0;tile<13;tile++) {
  const data=source.subarray(tile*stride,(tile+1)*stride),target=result.subarray(tile*stride,(tile+1)*stride);
  const vals=new Float32Array(area);let left=side,top=side,right=0,bottom=0;
  for(let i=0;i<area;i++)if(data[i*4+3]) {
   vals[i]=Y(data.subarray(i*4,i*4+3));
   const x=i%side,y=Math.floor(i/side);left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
  }
  const mirror=tile>0&&Math.floor((tile-1)/3)>=2;
  for(let i=0;i<area;i++) {
   const off=i*4;if(!data[off+3])continue;
   const x=i%side,y=Math.floor(i/side),v=vals[i],key=data.readUIntBE(off,3),src=data.subarray(off,off+3);
   let mats=lookup.get(key);if(!mats){mats=matchPaint(src,design.anchors);lookup.set(key,mats);}
   const ns=[i-1,i+1,i-side,i+side].filter((j,n)=>j>=0&&j<area&&(n>1||Math.floor(j/side)===y)&&data[j*4+3]);
   const avg=ns.length?ns.reduce((a,j)=>a+vals[j],0)/ns.length:v;
   // Relief acts on existing steps only. Large source clusters keep their solid colour.
   const relief=Math.max(-1,Math.min(1,Math.round((v-avg)*8)/2));
   const out=[0,0,0];
   for(const m of mats) {
    const col=shade(m,v,relief);for(let c=0;c<3;c++)out[c]+=col[c]*m.w;
   }
   const lx=(x-left)/Math.max(1,right-left),u=mirror?1-lx:lx,w=(y-top)/Math.max(1,bottom-top);
   for(const m of design.regions) {
    if(v<=m.low||v>=m.high||u<m.x0||u>m.x1||w<m.y0||w>m.y1)continue;
    const edge=Math.min((u-m.x0)*12,(m.x1-u)*12,(w-m.y0)*12,(m.y1-w)*12,(v-m.low)*12,(m.high-v)*12);
    const influence=m.alpha*smooth(edge),local=shade(m,v,relief);
    for(let c=0;c<3;c++)out[c]=mix(out[c],local[c],influence);
   }
   localPlanes(sp.index,u,w,tile>0&&[1,2].includes(Math.floor((tile-1)/3)),src,v,(family,texture,bias,weight)=>{
    const q=shade({family,texture,bias},v,relief);for(let c=0;c<3;c++)out[c]=mix(out[c],q[c],weight);
   });
   // Fine dark outlines and pupils stay deep, including contours of small insects.
   if(v<.19){const mul=mix(.52,1,smooth(v/.19));for(let c=0;c<3;c++)out[c]*=mul;}
   // Preserve the small high-value eye highlights bounded by a dark mark.
   if(v>.89&&ns.some(j=>vals[j]<.22)){const t=smooth((v-.89)/.10)*.72;
    const glint=[251,247,234];for(let c=0;c<3;c++)out[c]=mix(out[c],glint[c],t);}
   for(let c=0;c<3;c++)target[off+c]=Math.max(0,Math.min(255,Math.round(out[c])));
   target[off+3]=data[off+3];
  }
 }
 return result;
}
function pack(pixels,side) {
 const colors=[],index=new Map([[0,0]]);colors.push(0);const indices=new Uint16Array(pixels.length/4);
 for(let i=0;i<indices.length;i++){const o=i*4;if(!pixels[o+3])continue;
  if(pixels[o+3]!==255)throw new Error('Expected binary native alpha');
  const color=pixels.readUIntBE(o,3),key=color+1;let idx=index.get(key);
  if(idx===undefined){idx=colors.length;colors.push(color);index.set(key,idx);}
  indices[i]=idx;
 }
 const size=colors.length>256?2:1,raw=Buffer.alloc(indices.length*size);
 for(let i=0;i<indices.length;i++)if(size===2)raw.writeUInt16LE(indices[i],i*2);else raw[i]=indices[i];
 const pal=Buffer.alloc(colors.length*3);colors.forEach((c,i)=>pal.writeUIntBE(c,i*3,3));
 return [side,size,zlib.deflateSync(pal,{level:9}).toString('base64'),zlib.deflateSync(raw,{level:9}).toString('base64')];
}
const prev=JSON.parse(read('two-original-designs.json'));
const roster=JSON.parse(fs.readFileSync(path.join(path.dirname(A),'roster.json'),'utf8'));
if(roster.length!==designs.length)throw Error('Expected all designs');
const bank={};
for(const sp of roster) {
 const d=designs[sp.index];if(d.k!==sp.index)throw Error('Design order');
 const f=String(sp.index).padStart(3,'0'),raw=fs.readFileSync(path.join(root,'buffers',f+'.rgba'));
 const bytes=d.anchors.length?paint(raw,sp,d):zlib.inflateSync(Buffer.from(prev[sp.id],'base64'));
 if(d.anchors.length)stabilize(raw,bytes,sp.side);
 if(bytes.length!==raw.length)throw Error('Native cell size');
 for(let off=3;off<bytes.length;off+=4)if(raw[off]!==bytes[off])throw Error('Silhouette mismatch: '+sp.id);
 fs.writeFileSync(path.join(root,'buffers',f+'-new.rgba'),bytes);bank[sp.id]=pack(bytes,sp.side);
}
fs.writeFileSync(path.join(root,'pack','shiny-bank.json'),JSON.stringify(bank));
