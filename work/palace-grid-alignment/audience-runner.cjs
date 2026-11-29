// Register the embroidered runner on the throne's existing ground plane. Map only the
// rug and the narrow band of limestone beside it, preserving the four independent views.
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {PNG}=require('pngjs');
const [archive,out]=process.argv.slice(2);
fs.mkdirSync(out,{recursive:true});
const read=n=>PNG.sync.read(execFileSync('unzip',['-p',archive,n]));
const faces={
  down:{input:[[91,132],[117.8,144.7],[76.5,171],[49,158.2]],step:[[91,132],[118,145.5]],run:[-47.5,23.75]},
  left:{input:[[103.5,150.7],[127.8,136.8],[81.5,113.4],[56.8,127.5]],step:[[103.5,150.5],[130.5,137]],run:[-47,-23.5]},
  up:{input:[[88.8,150],[63.5,136.2],[109.8,112.8],[135.5,126.9]],step:[[88.5,150],[61.5,136.5]],run:[47,-23.5]},
  right:{input:[[101.5,131.8],[74.1,144.1],[115.6,170.5],[142.8,158]],step:[[101.5,132],[74.5,145.5]],run:[47.5,23.75]}
};
function mix(a,b,t){return a.map((p,i)=>p+(b[i]-p)*t);}
function quadAt(p,u,v){return mix(mix(p[0],p[1],u),mix(p[3],p[2],u),v);}
function weights(x,y,p){
  const [[a,b],[c,d],[e,f]]=p,den=(d-f)*(a-e)+(e-c)*(b-f);
  const u=((d-f)*(x-e)+(e-c)*(y-f))/den, v=((f-b)*(x-e)+(a-e)*(y-f))/den;
  return [u,v,1-u-v];
}
function inFront(face,x,y){
  // Trace the masonry that occludes the rear views. The unseen run continues to the step behind it.
  if(face==='left')return x>=112||y>144||(x>=89 && y>=136 && y>=140-(x-88)*.40);
  if(face==='up')return x<=79||y>144||(x<=103 && y>=135 && y>=139-(103-x)*.40);
  return false;
}
const registrations={};
for(const [face,{input,step,run}] of Object.entries(faces)){
  const src=read(face+'.png'),dst=new PNG({width:src.width,height:src.height});src.data.copy(dst.data);
  const moved=[...step,[step[1][0]+run[0],step[1][1]+run[1]],[step[0][0]+run[0],step[0][1]+run[1]]];
  const ring=[[-.46,-.08],[1.46,-.08],[1.46,1.32],[-.46,1.32]].map(([u,v])=>quadAt(input,u,v));
  const from=[...input,...ring],to=[...moved,...ring];
  const triangles=[[0,1,2],[0,2,3]];
  for(let i=0;i<4;i++){const j=(i+1)%4;triangles.push([i,4+i,4+j],[i,4+j,j]);}
  for(const indices of triangles){
    const p=indices.map(i=>to[i]),q=indices.map(i=>from[i]);
    const xx=p.map(pt=>pt[0]),yy=p.map(pt=>pt[1]);
    for(let y=Math.max(0,Math.floor(Math.min(...yy)));y<Math.ceil(Math.max(...yy));y++){
      for(let x=Math.max(0,Math.floor(Math.min(...xx)));x<Math.ceil(Math.max(...xx));x++){
        const w=weights(x+.5,y+.5,p);
        if(w.some(v=>v<-.00001)||inFront(face,x+.5,y+.5))continue;
        const gx=(y+.5-96)/32+(x+.5-96)/64,gy=(y+.5-96)/32-(x+.5-96)/64;
        if(Math.min(gx,gy,3-gx,3-gy)<.14)continue;
        const sx=Math.floor(w.reduce((n,v,k)=>n+q[k][0]*v,0));
        const sy=Math.floor(w.reduce((n,v,k)=>n+q[k][1]*v,0));
        const i=(y*192+x)*4,j=(sy*192+sx)*4;
        src.data.copy(dst.data,i,j,j+4);
      }
    }
  }
  fs.writeFileSync(path.join(out,face+'.png'),PNG.sync.write(dst));
  if(face==='left'||face==='up'){
    const front=read(face+'-front.png');
    for(let i=0;i<front.data.length;i+=4)if(front.data[i+3])dst.data.copy(front.data,i,i,i+4);
    fs.writeFileSync(path.join(out,face+'-front.png'),PNG.sync.write(front));
  }
  registrations[face]={step,freeEdge:[moved[3],moved[2]],widthVector:[step[1][0]-step[0][0],step[1][1]-step[0][1]],lengthVector:run};
}
fs.writeFileSync(path.join(out,'runner.json'),JSON.stringify(registrations,null,2)+'\n');
