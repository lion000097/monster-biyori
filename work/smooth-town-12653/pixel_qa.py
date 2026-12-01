"""Pixel-for-pixel differential of the old and new night capture on matching inputs."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,tempfile
old,new=map(Path,sys.argv[1:3]);old=old.read_text();new=new.read_text()
a=old.index('function capture(g) {'); b=old.index('function illuminate(g,count,dark) {',a)
historic=old[a:b].replace('function capture(g)', 'function historicCaptureQA(g)')
needle='  return {frame,mapFrame,place,capture,illuminate,cropPhase,install,quality:()=>quality};'
assert new.count(needle)==1
code=r"""
window.compareLightsQA=()=>{
 const stats=[];
 for(let t=0;t<6;t++){
   const w=300,h=140;
   const positions=t===0?[[10,10],[24,20]]:t===1?[[7,7],[210,78]]:t===2?[[-10,30],[5,25]]:t===3?[[25,11]]:t===4?[[110,-5],[112,5]]:[[275,110],[294,134]];
   const target=new Uint8ClampedArray(18*18*4);
   const day=target.slice();
   for(let j=0;j<target.length;j+=4){day[j]=100;day[j+1]=60;day[j+2]=30;day[j+3]=255;target[j]=205;target[j+1]=178;target[j+2]=115;target[j+3]=j%12?255:0;}
   const scale=t%2?1.42:2.5;
   const items=positions.map(([x,y])=>({glow:{w:18,h:18,day,target},x,y,scaleX:scale,scaleY:scale,
      left:Math.max(0,Math.floor(x)),top:Math.max(0,Math.floor(y)),right:Math.min(w,Math.ceil(x+18*scale)),bottom:Math.min(h,Math.ceil(y+18*scale))}));
   const data=(run)=>{
     const out=document.createElement('canvas');out.width=w;out.height=h;
     const g=out.getContext('2d',{willReadFrequently:true});
     g.fillStyle='#643c1e';g.fillRect(0,0,w,h);g.fillStyle='#d0638b';g.fillRect(items[0].left+4,items[0].top+5,14,11);
     queued.length=0;queued.push(...items);buffers.length=0;
     const count=run(g);
     g.fillStyle='rgba(10,23,64,0.27)';g.fillRect(0,0,w,h);illuminate(g,count,.27);
     return g.getImageData(0,0,w,h).data;
   };
   const a=data(historicCaptureQA),b=data(capture);
   if(a.some((c,i)=>c!==b[i]))throw Error('night pixels differ in sample '+t);
   stats.push(t);
 }
 return stats;
};
"""
with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
 path=Path(d)/'game.html';path.write_text(new.replace(needle,historic+code+'\n'+needle))
 b=pw.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(offline=True);p.goto(path.as_uri(),wait_until='load',timeout=90000)
 p.wait_for_function('Boolean(window.compareLightsQA)',timeout=90000)
 print('Exact light pixels in all six scenarios:',p.evaluate('()=>compareLightsQA()'),flush=True)
 b.close()
