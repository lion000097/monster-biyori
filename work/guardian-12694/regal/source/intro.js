// The same hall continues behind the fight. Light each pair from the rear to the front.
function palaceLight(g,x,y,r,color,alpha){
  if(alpha<=0)return;
  const v=g.createRadialGradient(x,y,0,x,y,r);v.addColorStop(0,color+'ef');v.addColorStop(.36,color+'87');v.addColorStop(1,color+'00');
  g.save();g.globalCompositeOperation='lighter';g.globalAlpha*=Math.min(1,alpha);g.fillStyle=v;g.fillRect(x-r,y-r,2*r,2*r);g.restore();
}
function palaceLamp(g,x,y,scale,p,t){
 g.save();g.translate(x,y);g.scale(scale,scale);
 const rect=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
 rect(-14,-4,28,5,'#352331');rect(-12,-7,24,4,'#b57741');rect(-8,-11,16,5,'#553950');
 rect(-5,-60,10,50,'#3c2332');rect(-3,-60,6,50,'#99532c');rect(-2,-60,2,49,'#ffc967');
 for(const dy of [-53,-25,-16]){rect(-7,dy,14,6,'#613528');rect(-7,dy,13,2,'#f7b951');rect(-3,dy+1,5,1,'#fff5ba')}
 for(const k of [-1,1]){rect(k*13-2,-58,4,13,'#f29f43');rect(k<0?-14:3,-46,12,4,'#a5673b');rect(k<0?-13:3,-46,11,1,'#f9d887')}
 for(const d of [-1,1,0]){
  g.save();g.translate(d*13,d?-56:-68);
  rect(-3,-12,6,12,'#c0a87c');rect(-2,-12,3,11,'#ffe5b2');rect(-6,-2,12,4,'#783822');rect(-6,-3,12,2,'#ffdb73');
  if(p>0){g.globalAlpha=p;const wob=Math.sin(t*.012+d+x);
   palaceLight(g,0,-18,34,'#ff8425',.55);
   g.translate(0,-12);g.scale(1,.93+.12*wob);
   rect(-3,-8,6,7,'#ff792c');rect(-2,-11,4,9,'#ffd14e');rect(Math.round(wob),-14,2,6,'#ffb332');rect(-1,-8,3,7,'#fffad8');
  }g.restore()
 }
 palaceLight(g,0,-75,74,'#ff9a39',p*.30);g.restore();
}
function paintRegalIntro(g,t,reduced){
 if(reduced)t=3400;
 const step=journalProgress(t,1940,2720),wake=journalProgress(t,1120,1660),lift=Math.sin(Math.PI*step);
 g.save();g.imageSmoothingEnabled=false;
 g.fillStyle='#0c1734';g.fillRect(0,0,640,320);
 if(regalHall.naturalWidth)g.drawImage(regalHall,0,0,640,320);
 g.fillStyle='rgba(5,10,38,'+(.69-.48*journalProgress(t,200,1460))+')';g.fillRect(0,0,640,320);
 for(const [i,[x,y,z]] of [[202,209,.56],[139,235,.85],[57,282,1.24]].entries()){
  const a=journalProgress(t,180+i*350,400+i*350);
  for(const X of [x,640-x])palaceLamp(g,X,y,z,a,t);
 }
 g.fillStyle='#08112e80';g.beginPath();g.ellipse(327,248,132,13,0,0,7);g.fill();
 const slab=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
 slab(211,218,232,31,'#141d40');slab(214,220,226,26,'#4d557b');slab(207,240,240,8,'#8b8aa3');slab(206,246,242,3,'#303158');
 slab(211,225,232,3,'#ddaf67');slab(211,228,232,2,'#624e58');
 for(let i=226;i<440;i+=34){slab(i,230,3,10,'#292e52');slab(i+3,230,2,10,'#797795')}
 slab(206,213,242,11,'#8c90aa');slab(206,213,242,3,'#f0d89a');slab(211,217,232,4,'#5b608a');
 g.fillStyle='#adb8ce';g.beginPath();g.moveTo(206,213);g.lineTo(232,191);g.lineTo(422,191);g.lineTo(448,213);g.fill();
 const x=Math.round(231-22*step),y=Math.round(30+52*step-8*lift);
 g.save();g.translate(x,y);
 g.fillStyle='#11132c9c';g.beginPath();g.ellipse(96,183,86,9,0,0,7);g.fill();
 const im=regalFrame(step>.06&&step<.91?'step':'battle');
 if(wake<1)g.filter='grayscale('+(1-wake)+') brightness('+(.54+wake*.46)+')';
 g.drawImage(im,0,0);g.filter='none';
 const shine=journalProgress(t,1220,1440)*(1-journalProgress(t,1770,2380));
 if(shine>0)for(const ex of [35,62]){
   palaceLight(g,ex,110,22,'#3bbcff',shine);g.globalAlpha=shine;
   slab(ex-3,109,7,3,'#edffff');slab(ex-13,110,27,1,'#83e4ff');g.globalAlpha=1;
 }
 palaceLight(g,70,142,25,'#ffb94d',wake*(1-step)*.6);g.restore();
 for(let i=0;i<26;i++){
   const f=journalProgress(t,2510,3350),x=294+((i%2)*2-1)*(34+(i*17%44)+f*37);
   g.globalAlpha=Math.sin(f*Math.PI)*.77;slab(x,267-Math.sin(f*2.8)*(i*29%31),2+i%3,2,'#ffecb9')
 }
 g.globalAlpha=journalProgress(t,2410,2880);
 const grad=g.createLinearGradient(0,0,640,0);
 for(const [p,c] of [[0,'#08153900'],[.23,'#081539dc'],[.5,'#091635fc'],[.77,'#081539dc'],[1,'#08153900']])grad.addColorStop(p,c);
 slab(0,271,640,47,grad);slab(183,271,274,1,'#f0c683');
 g.font='bold 24px "Noto Serif CJK JP",serif';g.textAlign='center';g.fillStyle='#ffe9bc';g.fillText(regal.name,320,303);
 g.restore()
}
