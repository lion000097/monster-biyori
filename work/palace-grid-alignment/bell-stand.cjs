// Re-register the supporting stone and beam on both axes of the town grid.
// Use each original view's painted surfaces and transfer its three separate bells at native resolution.
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const {PNG}=require('pngjs');
const [archive,anchorsFile,out]=process.argv.slice(2);
fs.mkdirSync(out,{recursive:true});
const read=n=>PNG.sync.read(execFileSync('unzip',['-p',archive,n]));
const faces=['down','left','up','right'];
const oldPivots=JSON.parse(fs.readFileSync(anchorsFile)).bells;
const positions=[],model={};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const interpolate=(a,b,t)=>a+(b-a)*t;
function colorAt(im,x,y){const i=(clamp(Math.floor(y),0,127)*128+clamp(Math.floor(x),0,127))*4;return Array.from(im.data.subarray(i,i+4));}
function set(im,x,y,c){const i=(y*128+x)*4;for(let k=0;k<3;k++)im.data[i+k]=clamp(Math.round(c[k]),0,255);im.data[i+3]=255;}
function blank(){const p=new PNG({width:128,height:128});p.data.fill(0);return p;}
function paste(dst,src,dx,dy){
  for(let y=0;y<128;y++)for(let x=0;x<128;x++){
    const i=(y*128+x)*4;if(!src.data[i+3])continue;
    const tx=x+dx,ty=y+dy;if(tx<0||tx>=128||ty<0||ty>=128)throw Error('bell outside native frame');
    src.data.copy(dst.data,(ty*128+tx)*4,i,i+4);
  }
}
const save=(n,img)=>fs.writeFileSync(path.join(out,n+'.png'),PNG.sync.write(img));
for(const [f,face] of faces.entries()){
  const sign=f%2?1:-1;
  const frame=blank(),source=read(face+'-frame.png');
  const project=(u,v,z)=>[64+u+v,96+sign*(u-v)/2-z];
  function quad(points,paint){
    const [a,b,,d]=points, ax=b[0]-a[0],ay=b[1]-a[1],bx=d[0]-a[0],by=d[1]-a[1];
    const det=ax*by-ay*bx,xx=points.map(v=>v[0]),yy=points.map(v=>v[1]);
    for(let y=Math.floor(Math.min(...yy));y<Math.ceil(Math.max(...yy));y++)for(let x=Math.floor(Math.min(...xx));x<Math.ceil(Math.max(...xx));x++){
      const px=x+.5-a[0],py=y+.5-a[1],s=(px*by-py*bx)/det,t=(ax*py-ay*px)/det;
      if(s<-.00001||s>1.00001||t<-.00001||t>1.00001)continue;
      set(frame,x,y,paint(s,t,x,y));
    }
  }
  const raw=(p,x,y)=>colorAt(source,p[0]+x*p[2],p[1]+y*p[3]);
  const nearest=sign<0?0:1,postX=nearest?94:34;
  const postTop=nearest?(f===3?72:75):74;
  // Baked face-specific palettes from the painted stone; keep their small-scale grain.
  const chips={lit:[postX-5,postTop+12,4.3,11],shade:[postX+1,postTop+11,3,10],top:[postX-5,postTop+2,8,1.8]};
  const colors={lit:[235,207,168],shade:[199,156,126],top:[249,224,182]};
  const tweak=(rgb,n)=>rgb.map((v,k)=>v+n*[1,.90,.73][k]);
  function material(name,s,t,x,y,kind){
    const col=raw(chips[name],s,t);
    const ref=colors[name],use=col[3]&&col[0]>160&&col[1]>104&&col[2]<col[0]*.95;
    const rgb=ref.map((v,i)=>use?v*.32+col[i]*.68:v);
    const noise=((x*19+y*27+(x*y)%17)%23-11)*.3;
    let bevel=0;
    if(name==='top')bevel=s<.06||t<.07?4:s>.94||t>.93?-9:1;
    else bevel=t<.10?-12:t>.92?5:s<.13?5:s>.91?-10:0;
    if(kind==='sole')bevel-=name==='top'?2:11;
    if(kind==='collar')bevel+=name==='top'?4:3;
    return tweak(rgb,noise+bevel);
  }
  const bottomAt=x=>{for(let y=127;y>=0;y--)if(colorAt(source,x,y)[3])return y+.6;};
  const slope=Math.abs((bottomAt(79)-bottomAt(49))/30);
  const depths=[];
  for(let x=47;x<82;x++)depths.push(bottomAt(x)-sign*slope*(x+.5-64)-5*(slope+.4));
  const depth=depths.sort((a,b)=>a-b)[Math.floor(depths.length/2)];
  function stoneSurface(u,v,z,fallback){
    const su=u*36/31.75,sv=v*5/7;
    const sx=64+su+sv,sy=depth+sign*(slope*su-.40*sv)-z;
    const c=colorAt(source,sx,sy);
    return c[3]&&c[0]>c[2]*1.1&&c[0]>80?c:fallback;
  }
  function box(u0,u1,v0,v1,z0,z1,kind){
    const p=(u,v,z)=>project(u,v,z);
    const frontU=sign>0?u1:u0,frontV=sign>0?v0:v1;
    const sides=[
      {name:sign>0?'shade':'lit',points:[p(frontU,v0,z0),p(frontU,v1,z0),p(frontU,v1,z1),p(frontU,v0,z1)]},
      {name:sign>0?'lit':'shade',points:[p(u0,frontV,z0),p(u1,frontV,z0),p(u1,frontV,z1),p(u0,frontV,z1)]},
      {name:'top',points:[p(u0,v0,z1),p(u1,v0,z1),p(u1,v1,z1),p(u0,v1,z1)]}
    ];
    for(const {name,points} of sides)quad(points,(s,t,x,y)=>{
      if(kind!=='beam'){
        const z=name==='top'?z1:interpolate(z0,z1,t);
        const u=name==='top'?interpolate(u0,u1,s):points[0][0]===p(frontU,v0,z0)[0]&&points[1][0]===p(frontU,v1,z0)[0]?frontU:interpolate(u0,u1,s);
        const v=name==='top'?interpolate(v0,v1,t):u===frontU?interpolate(v0,v1,s):frontV;
        const col=stoneSurface(u,v,z,material(name,s,t,x,y,kind));
        return tweak(col.slice(0,3),name==='top'?0:(z<.9?-22:0));
      }
      // Pick actual navy-purple beam colours from the same view, without the hanging cups.
      const sx=interpolate(44,83,s),navy=[];
      for(let yy=59;yy<90;yy++){
        const c=colorAt(source,sx,yy);if(c[3]&&c[2]>c[0]*1.42&&c[2]>c[1]*1.25)navy.push(yy);
      }
      const top=navy[0]??69,bottom=navy[navy.length-1]??75;
      const pigment=colorAt(source,sx,top+(bottom-top)*(name==='top'?.10+.17*t:.96-.56*t));
      const palettes={top:[71,66,137],lit:[40,40,91],shade:[31,28,69]};
      const valid=pigment[3]&&pigment[2]>pigment[0]*1.25;
      const c=palettes[name].map((v,i)=>valid?pigment[i]*.57+v*.43:v);
      return tweak(c,name==='top'?(t<.2?13:-1):(t<.22?-8:1));
    });
  }
  // Copy the stone post with its hand-painted cap, shadow, footing and bronze pin.
  // Its vertical axis is independent of the ground projection. Each post moves as one piece.
  function post(u){
    const oldX=u<0?34:94, target=project(u,0,5);
    const oldFoot=depth+sign*slope*(oldX-64)-4.9;
    const dx=Math.round(target[0]-oldX),dy=Math.round(target[1]-oldFoot);
    for(let x=oldX-10;x<oldX+11;x++)for(let y=54;y<=Math.ceil(oldFoot+3.0);y++){
      const c=colorAt(source,x,y),side=Math.abs(x+.5-oldX);
      if(!c[3]||c[2]>c[0]*1.12||y+.5>oldFoot+2.8-side*.28)continue;
      if(y>oldFoot-7&&side>8.8)continue;
      if(y<oldFoot-7&&side>8.2)continue;
      set(frame,x+dx,y+dy,c);
    }
  }
  box(-31.75,31.75,-7,7,0,3,'sole');
  box(-31.4,31.4,-6.7,6.7,2.98,5.0,'collar');
  const near=sign*27.3,far=-near;
  post(far);
  box(-27.4,27.4,-2.05,2.05,26.1,30.8,'beam');
  post(near);
  const pivots=[-17,0,17].map(u=>project(u,0,26.4).map(Math.round));
  positions.push(pivots);
  model[face]={center:[64,96],slab:[[-31.75,-7],[31.75,-7],[31.75,7],[-31.75,7]].map(([u,v])=>project(u,v,0)),beam:[project(-27.4,0,30.8),project(27.4,0,30.8)],hinges:pivots};
  const rest=blank();paste(rest,frame,0,0);
  for(let i=0;i<3;i++){
    const bell=blank(),old=oldPivots[f][i],p=pivots[i];
    paste(bell,read(face+'-bell-'+i+'.png'),p[0]-old[0],p[1]-old[1]);
    save(face+'-bell-'+i,bell);paste(rest,bell,0,0);
  }
  save(face+'-frame',frame);save(face,rest);
}
fs.writeFileSync(path.join(out,'hinges.json'),JSON.stringify(positions)+'\n');
fs.writeFileSync(path.join(out,'stand.json'),JSON.stringify(model,null,2)+'\n');
