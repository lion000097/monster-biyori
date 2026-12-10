// Only the two town sprite sheets are alive here. Time is local to this view.
function titleWalk(lit) {
 const stage=document.querySelector('#opening .stage'),canvas=stage.querySelector('canvas'),g=canvas.getContext('2d');
 const bg=stage.querySelector('img'),bird=new Image(),gao=new Image();
 bird.src='releases/1.26.116/title/walk1.png';gao.src='releases/1.26.116/title/walk40.png';
 let portrait,W,H,C,Y,dist,af,previous,elapsed=0,last=-1;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 function resize(){
  portrait=innerWidth<=innerHeight;
  W=canvas.width=portrait?704:1152;H=canvas.height=portrait?800:432;
  bg.src=portrait?'releases/1.26.116/title/garden-p.webp':'releases/1.26.116/title/garden.webp';
  const h=Math.max(innerHeight,Math.min(innerWidth*H/W,innerHeight*1.13));
  stage.style.width=Math.max(h*W/H,innerWidth)+'px';stage.style.height=h+'px';
  C=W/2;Y=portrait?424:274;dist=Math.min(portrait?96:119,Math.floor(innerWidth*H/h*.5-39));
  g.imageSmoothingEnabled=false;
 }
 function stamp(x,y,w,h,color){g.fillStyle=color;g.fillRect(Math.round(x),Math.round(y),w,h)}
 function lanterns(t){
  const x=portrait?426:747,y=portrait?294:151;
  const row=portrait?[[-31,-2],[-18,4],[-4,6],[11,1],[25,6]]:[[-42,-3],[-27,3],[-13,7],[2,4],[17,-2]];
  for(let [i,[dx,dy]] of row.entries()){
   const u=x+dx,v=y+dy;
   g.save();g.globalCompositeOperation='lighter';
   const lamp=g.createRadialGradient(u,v,1,u,v,13);
   lamp.addColorStop(0,'rgba(255,167,39,'+(.8+.12*Math.sin(t*2+i))+')');lamp.addColorStop(1,'#ff580000');
   stamp(u-13,v-13,26,26,lamp);g.restore();
   stamp(u-2,v-5,4,11,'#743d23');stamp(u-3,v-4,6,9,'#c84517');stamp(u-4,v-3,8,7,'#f05b1b');
   stamp(u-3,v-3,6,6,'#ffb322');stamp(u-2,v-3,4,6,'#fff484');stamp(u-1,v-2,2,3,'#fffde0');
  }
 }
 function hello(x,y,s,heart){
  if(s<0||s>1.37)return;
  g.save();g.translate(x,y-2);let z=Math.min(1,s*7,(1.37-s)*6);g.scale(z,z);
  g.lineWidth=2;g.strokeStyle='#503c2b';g.fillStyle='#fffbed';g.beginPath();g.roundRect(-15,-27,30,24,10);g.fill();g.stroke();
  stamp(-3,-5,7,4,'#fffbed');stamp(-2,-2,4,3,'#503c2b');stamp(-1,-4,2,4,'#fffbed');
  let bits=heart?['0110110','1111111','1111111','0111110','0011100','0001000']:['0011111','0010001','0010001','0010001','1110111','1100110'];
  bits.forEach((row,j)=>[...row].forEach((b,k)=>{if(+b)stamp(-7+2*k,-21+2*j,2,2,heart?'#ee5656':'#318364')}));
  if(heart)stamp(-4,-19,2,2,'#ffb4a3');g.restore()
 }
 // Tracks are measured in the same 32 x 16 half-tile units as projectGround.
 function sample(keys,t){
  let i=0;while(i<keys.length-2&&t>=keys[i+1][0])i++;
  const [a,x,y,f]=keys[i],[b,u,v]=keys[i+1],p=(t-a)/(b-a),n=Math.hypot(u-x,v-y)*p;
  return {x:Math.round(C+x+(u-x)*p),y:Math.round(Y+y+(v-y)*p),f,frame:x===u&&y===v?0:[1,0,2,0][Math.floor(n/(Math.hypot(32,16)*.145))%4]};
 }
 function actor(pic,pos,side,jump){
  if(!pic.naturalWidth)return;
  const {x,y,f,frame}=pos;
  g.beginPath();g.ellipse(x,y,side*.285,side*.065,0,0,Math.PI*2);g.fillStyle='#52381955';g.fill();
  g.drawImage(pic,frame*64,f*64,64,64,x-side/2,y-side+Math.round(side*.085-jump),side,side)
 }
 function paint(now){
  af=requestAnimationFrame(paint);
  if(document.hidden||document.querySelector('dialog[open]')){previous=now;return}
  if(now-last<1000/30)return;
  last=now;elapsed+=Math.min(65,now-(previous??now))*.001;previous=now;
  g.clearRect(0,0,W,H);
  if(lit())lanterns(elapsed);
  const t=elapsed%16.6,d=Math.max(65,dist),r=portrait?Math.min(113,d):137;
  const a=sample([[0,-d,-d*.5,0],[2.3,-33,-11,0],[4.42,-33,-11,0],[5.42,0,7,0],[8.35,r,r*.5,0],
    [9.05,r,r*.5,2],[12.2,13,7,2],[14.2,-49,-24,2],[14.6,-49,-24,2],[16.6,-d,-d*.5,0]],t);
  const b=sample([[0,d,-d*.5,3],[2.15,33,-14,3],[4.2,33,-14,1],[6.28,d,-d*.5,3],[7.15,d,-d*.5,3],
    [9.1,41,-20,3],[10.2,41,-20,1],[12.15,d,-d*.5,3],[13.65,d,-d*.5,3],[15.1,60,-30,1],[16.6,d,-d*.5,3]],t);
  const hop=(s,h)=>s>0&&s<.37?Math.sin(s*Math.PI/.37)*h:0;
  const sz=portrait?72:66;
  const ja=hop(t-2.48,7),jb=hop(t-3,8)+hop(t-3.39,5)+hop(t-9.25,6);
  actor(bird,b,sz-8,jb);actor(gao,a,sz,ja);
  hello(a.x,a.y-sz-ja,t-2.4,true);hello(b.x,b.y-sz+8-jb,t-2.94,false);
  if(!reduced.matches)for(let i=0;i<16;i++){
   let q=(elapsed*.115+i*.168)%1,x=C+Math.sin(i*67)*223-q*44+Math.sin(q*10+i)*12,y=Y-270+q*333;
   if(Math.abs(x-C)<138&&y>Y-130)continue;
   g.globalAlpha=Math.min(1,3*q,4*(1-q));
   if(i%3){stamp(x,y,3,2,'#fff6b1');stamp(x+1,y-1,1,4,'#fffddb')}
   else{stamp(x,y,5,2,'#90b62d');stamp(x+2,y-2,4,2,'#b4ce39')}
   g.globalAlpha=1;
  }
 }
 addEventListener('resize',resize);resize();paint(performance.now());
 return ()=>{cancelAnimationFrame(af);removeEventListener('resize',resize)};
}
