function rootRay94(g,t,endX,endY,stretch=1){
 const pts=[[29,38],[50,91],[29,143],[47,169],[111,166],[157,199],[191,189],[222,206],[264,202],[endX,endY/stretch]];
 const u=journalProgress(t,90,1760)*9,fade=1-journalProgress(t,1820,2600);
 g.save();g.scale(1,stretch);g.lineCap='round';g.lineJoin='round';g.globalCompositeOperation='lighter';
 for(let n=0;n<38;n++){
   const a=u-n*.042;if(a<0)break;
   const i=Math.min(8,Math.floor(a)),v=a-i;
   const x=pts[i][0]*(1-v)+pts[i+1][0]*v,y=pts[i][1]*(1-v)+pts[i+1][1]*v;
   g.globalAlpha=fade*(1-n/38);
   if(n%5===0)palaceLight(g,x,y,26,'#daaa36',.55);
   g.fillStyle=n%3?'#f9cd50':'#faffac';g.fillRect(x-2,y-2,5,4);
   if(n%6===0)g.fillRect(x+7*Math.cos(n),y+9*Math.sin(n+t/240),2,2);
 }
 g.restore()
}
function paintCrownIntro(g,t,reduced){
 if(reduced)t=3880;
 const f=journalProgress,light=f(t,1630,2300),step=f(t,2420,3100);
 const x=Math.round(246-23*step),y=Math.round(58+23*step-7*Math.sin(Math.PI*step));
 g.save();g.imageSmoothingEnabled=false;g.fillStyle='#132d23';g.fillRect(0,0,640,320);
 if(crownHall.naturalWidth)g.drawImage(crownHall,0,0,640,320);
 g.fillStyle='rgba(5,22,28,'+(.56-.43*light)+')';g.fillRect(0,0,640,320);
 g.fillStyle='#19231585';g.beginPath();g.ellipse(x+96,y+182,79,10,0,0,7);g.fill();
 g.save();if(light<1)g.filter='grayscale('+(1-light)+') brightness('+(.72+.28*light)+')';
 const stepping=step>.07&&step<.88;g.drawImage(crownFrame(stepping?'step':'battle'),x,y);g.restore();
 rootRay94(g,t,307,185);
 const pulse=f(t,1560,1800)*(1-f(t,2050,2610)),cx=x+(stepping?54:61),cy=y+(stepping?116:127);
 palaceLight(g,cx,cy,87,'#ffca43',pulse);palaceLight(g,cx,cy,27,'#ffe660',light*.65);
 g.globalAlpha=pulse;g.fillStyle='#ffffda';g.fillRect(cx-31,cy-1,62,2);g.fillRect(cx-1,cy-15,2,30);
 for(let i=0;i<31;i++){
   const k=(t/2200+i*.734)%1;
   g.globalAlpha=light*Math.sin(k*Math.PI)*.86;g.fillStyle=i%3?'#ffd874':'#f5ffb9';
   g.fillRect(190+i*41%252+Math.sin(k*6+i)*12,264-225*k,2+i%3,3);
 }
 g.globalAlpha=f(t,2960,3330);
 const grad=g.createLinearGradient(0,0,640,0);
 for(const [p,c] of [[0,'#0b201c00'],[.23,'#0b201cd9'],[.5,'#0b201cfb'],[.77,'#0b201cd9'],[1,'#0b201c00']])grad.addColorStop(p,c);
 g.fillStyle=grad;g.fillRect(0,271,640,49);g.fillStyle='#fbe1a1';g.fillRect(190,271,260,1);
 g.font='bold 25px "Noto Serif CJK JP",serif';g.textAlign='center';g.fillStyle='#fff5be';g.fillText(crown.name,320,304);
 g.restore()
}
