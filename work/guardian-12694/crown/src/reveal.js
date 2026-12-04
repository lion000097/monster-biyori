  function prepareCrown(s){
    s.open=3440;s.reveal=4130;s.duration=6580;
    s.back=pixelSprite(640,348,g=>{
      g.fillStyle='#15224d';g.fillRect(0,0,640,348);
      if(crownHall.naturalWidth)g.drawImage(crownHall,0,0,640,348);
    });
    s.young=crownFrame(s.first.shiny?'cubShinyPortrait':'cubPortrait');
    s.step=crownFrame(s.first.shiny?'sproutShiny':'sprout');
    s.adult=crownFrame(s.first.shiny?'shinyPortrait':'normalPortrait');
  }
  function paintCrown(s,t){
    paintInflow(s,t,{dx:152-lockLeft,dy:114-lockTop});
    const g=picture,f=journalProgress;
    g.save();g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    g.fillStyle='rgba(6,28,25,'+(.67-.39*f(t,450,2550))+')';g.fillRect(0,0,640,348);
    rootRay94(g,t,311,269,348/320);
    for(let i=0;i<18;i++){
      const u=(i*.91+t/3700)%1;
      g.globalAlpha=Math.sin(Math.PI*u)*f(t,760,1620)*.92;
      g.fillStyle=i%2?'#cee16b':'#fff0ad';
      g.beginPath();g.ellipse(110+(i*117%410)+26*Math.sin(7*u+i),320*u,5,2.4,i+u*7,0,Math.PI*2);g.fill()
    }
    g.globalAlpha=1;
    const step=f(t,2400,3250),grow=f(t,3320,3940),glint=f(t,2740,3430)*(1-f(t,3430,4230));
    const x=288+32*step,y=276+19*step-11*Math.sin(step*Math.PI);
    const ring=f(t,960,2110)*(1-.58*f(t,4560,6060));
    g.save();g.translate(320,294);g.scale(1,.236);g.globalAlpha=ring;
    for(const [r,w] of [[141,3],[130,4],[92,2]]){
      g.strokeStyle='#ffdc83';g.lineWidth=w;g.beginPath();g.arc(0,0,r,-Math.PI/2,-Math.PI/2+tau*ring);g.stroke();
    }
    g.beginPath();for(const [a,b] of [[-49,33],[-67,-40],[-29,-12],[0,-72],[29,-12],[67,-40],[49,33]])g.lineTo(a,b);
    g.closePath();g.fillStyle='#ffdd78';g.fill();
    for(let i=0;i<12;i++)spark(g,Math.cos(i*tau/12)*116,Math.sin(i*tau/12)*116,7,'#fff5ad');
    g.restore();
    palaceLight(g,320,282,165,'#ffcd5f',ring*.49);
    const draw=(sprite,size,alpha)=>{
     g.globalAlpha=alpha;g.drawImage(sprite,Math.round(x-size/2),Math.round(y-size*.96),size,size);g.globalAlpha=1
    };
    if(t<3470)draw(t>2550&&t<3110?s.step:s.young,151,1-f(t,3270,3470));
    else draw(s.adult,Math.round(228+14*grow),f(t,3470,3680));
    for(let i=0;i<40;i++){
      const u=(i*.721+t/1640)%1;
      g.globalAlpha=ring*Math.sin(u*Math.PI);spark(g,320+(i%2?1:-1)*(54+(i*39)%85)*(1-u*.26),291-u*(114+i%6*25),i%3===0?3:1,i%2?'#fff3ae':'#c8ff9c');
    }
    g.globalAlpha=1;palaceLight(g,320,196,205,'#fff5c4',glint);palaceLight(g,320,201,147,'#fffed9',glint);
    if(t>3770){
      const c=f(t,3770,4320);palaceLight(g,361,221,47,'#ffc341',c*(.68+.17*Math.sin(t*.006)));
      spark(g,361,221,Math.round(c*(4+Math.sin(t*.006)*2)),'#fff9cb');
    }
    const shade=g.createLinearGradient(0,0,0,56);shade.addColorStop(0,'#05132eee');shade.addColorStop(1,'#08193800');
    g.fillStyle=shade;g.fillRect(0,0,640,56);g.restore();
    if(t>=s.reveal&&name.hidden)showCaption(s);
  }
