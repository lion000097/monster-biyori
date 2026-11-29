// Repave just the exposed entrance stone. The authored architecture and light masks stay in their original layers.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {PNG} = require('pngjs');
const [originalReview, outDir] = process.argv.slice(2);
const faces = ['down','left','up','right'];
const footprint = [[42,255],[195,189],[361,278],[360,282],[233,345],[212,353],[174,338],[129,315],[111,309],[81,289],[45,275]];
function plot(x,y) { return [(y-180)/32+(x-192)/64,(y-180)/32-(x-192)/64]; }
function project(u,v) { return [192+32*(u-v),180+16*(u+v)]; }
function turn(u,v,d) {return [[u,v],[6-v,u],[6-u,6-v],[v,6-u]][d];}
function inside(x,y,p) {
  let hit=false;
  for(let i=0,j=p.length-1;i<p.length;j=i++){
    const [a,b]=p[i],[c,d]=p[j];
    if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)hit=!hit;
  }
  return hit;
}
function noise(x,y) {
  let h=(Math.imul(x+143,73856093)^Math.imul(y+397,19349663))>>>0;
  h=Math.imul(h^(h>>>16),0x45d9f3b);
  return ((h^(h>>>16))>>>0)/4294967296;
}
function stone(rgb,delta){return rgb.map((n,k)=>n+delta*[1,.94,.82][k]);}
function court(x,y,u,v,outline,halfWidth) {
  const distance=Math.abs(u-3), gate=v>4.84 && distance<halfWidth;
  const edge=Math.min(u,v,6-u,6-v);
  const row=Math.floor(v*3.1), dh=(v*3.1-row)/3.1;
  const seam=u*1.66+(row%2===0?.14:.52),col=Math.floor(seam),dw=(seam-col)/1.66;
  const grain=noise(Math.floor(x/3),Math.floor(y/2))-.5;
  let shade=(noise(col,row)-.46)*9+grain*1.8+(noise(x,y)-.5)*1.4;
  if(dh<.031||dw<.019)shade-=16;
  else if(dh<.062||dw<.040)shade+=6.2;
  let color=stone(gate?[225,209,178]:[212,193,160],shade);
  if(edge<.17&&!gate){
    const along=Math.abs(edge-u)<1e-5||Math.abs(edge-(6-u))<1e-5?v:u;
    const depth=edge<.027?-16:edge<.052?9:edge>.13?-12:0;
    color=stone([190,168,134],depth+((along*2.45)%1<.05?-16:0)+(noise(Math.floor(along*2.45),49)-.5)*7);
  }else if(edge<.25&&!gate){
    color=stone(edge<.20?[219,199,163]:[172,153,126],grain*3);
  }else if(gate&&Math.abs(distance-(halfWidth-.04))<.04&&v>5.15){
    color=stone([191,167,133],grain*2.6);
  }
  const shadow=(inside(x,y,outline)?.12:0)+(inside(x-4,y-2,outline)?.09:0)+(inside(x-7,y-4,outline)?.04:0);
  return color.map((n,k)=>Math.min(255,3*Math.round((n+([77,67,65][k]-n)*shadow)/3)));
}
const read=name=>PNG.sync.read(execFileSync('unzip',['-p',originalReview,name],{maxBuffer:4*1024*1024}));
fs.mkdirSync(outDir,{recursive:true});
for(const [direction,face] of faces.entries()){
  const floor=read('working/native/'+face+'/paving.png'),body=read('working/native/'+face+'/architecture.png');
  const patch=new PNG({width:384,height:384});patch.data.fill(0);
  const outline=footprint.map(p=>project(...turn(...plot(...p),direction)));
  let changed=0, authored=0;
  for(let y=0;y<384;y++)for(let x=0;x<384;x++){
    const i=4*(y*384+x);
    const [u,v]=turn(...plot(x+.5,y+.5),(4-direction)%4);
    if(!floor.data[i+3]||v<=4.84||u<2||u>=4)continue;
    const old=court(x,y,u,v,outline,.87),now=court(x,y,u,v,outline,1);
    if(!old.every((c,k)=>c===floor.data[i+k]))throw Error(face+' ground registration at '+[x,y]);
    if(old.every((c,k)=>c===now[k]))continue;
    authored++;
    if(body.data[i+3])continue;
    patch.data.set([...now,255],i);changed++;
  }
  fs.writeFileSync(path.join(outDir,face+'.png'),PNG.sync.write(patch));
  console.log(face,changed,'visible ground pixels of',authored);
}
