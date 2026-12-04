// A little disagreement on the road. All times are visible milliseconds.
const spatLength19=6500;
function spatPose19(ms,index,dir,side){
 const pulse=(at,len)=>Math.sin(Math.PI*clamp((ms-at)/len,0,1));
 const beat=ms-(index?570:0);
 const huff=pulse(200+570*index,300)+pulse(1320+570*index,280);
 const pout=ms>2410+index*155&&ms<3480+index*470;
 const bow=pulse(3940+index*320,490);
 const jump=pulse(4810+index*165,395)+.58*pulse(5280+index*150,335);
 const dx=side*Math.round(huff*4-3*pulse(2390+index*160,360)+bow*2+jump*3);
 const dy=Math.round(-huff*6-8*jump-3*pulse(2390+index*160,300));
 let face,age;
 if(ms<2350){
  if(beat>=0){face='huff19';age=beat}
  else {face='startle';age=ms}
 }else if(ms<3480){face='glance';age=ms-2350}
 else if(ms<4720){face=index?'puzzled':'nod';age=ms-3480}
 else{face=index?'fond':'joy';age=ms-4720-index*120}
 return {facing:pout?(dir+2)%4:dir,frame:0,dx,dy,age,face,side,ms};
}
function spatSpeech19(x,top,p){
 const {face,age,side,ms}=p;
 if(age<0)return;
 ctx.save();
 ctx.globalAlpha*=clamp((spatLength19-ms)/270,0,1);
 if(face==='huff19'){
  const beat=age%1120;
  paintTownFaceAt(x+Math.sin(beat/37)*1.3,top-3,face,Math.min(1270,age),false,31);
  const u=clamp((beat-210)/480,0,1);
  if(u>0&&u<1){
   ctx.save();ctx.globalAlpha*=1-u;ctx.fillStyle='#fff7e8';
   for(let i=0;i<3;i++){
    const r=1+Math.round((i+1)*(1-u*.5));
    const px=Math.round(x-side*(15+u*13+i*3)),py=Math.round(top-10-u*10-i*3);
    ctx.fillRect(px-r,py-r+1,2*r+1,2*r-1);ctx.fillRect(px-r+1,py-r,2*r-1,2*r+1);
   }
   ctx.restore();
  }
 }else paintTownFaceAt(x,top-3,face,age,true,29);
 if(ms>4790){
  const u=clamp((ms-4790)/1510,0,1),sz=1+Math.round(Math.sin(Math.PI*u));
  const px=Math.round(x+side*14),py=Math.round(top-21-u*18);
  ctx.globalAlpha*=Math.min(1,u*8,(1-u)*6);
  const rows=['0110110','1221221','1322221','1222221','0122210','0012100','0001000'];
  rows.forEach((row,i)=>{for(let j=0;j<7;j++){let k=+row[j];if(k){ctx.fillStyle=['','#9e395c','#ff7590','#fff3df'][k];ctx.fillRect(px+(j-3)*sz,py+i*sz,sz,sz)}}});
 }
 ctx.restore();
}
