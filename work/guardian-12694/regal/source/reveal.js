  function preparePalace(s){
    s.open=3440;s.reveal=4130;s.duration=6580;
    s.back=pixelSprite(640,348,g=>{
      g.fillStyle='#15224d';g.fillRect(0,0,640,348);
      if(regalHall.naturalWidth)g.drawImage(regalHall,-28,0,696,348);
    });
    s.young=regalFrame(s.first.shiny?'cubShinyPortrait':'cubPortrait');
    s.step=regalFrame(s.first.shiny?'cubShiny00':'cub00');
    s.adult=regalFrame(s.first.shiny?'shinyPortrait':'normalPortrait');
  }
  function paintPalace(s,t){
    paintInflow(s,t,{dx:152-lockLeft,dy:114-lockTop});
    const g=picture,f=journalProgress;
    g.save();g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    g.fillStyle='rgba(6,13,42,'+(.67-.39*f(t,450,2550))+')';g.fillRect(0,0,640,348);
    for(const [i,x] of [216,320,424].entries()){
      const a=f(t,260+i*460,730+i*460);
      g.save();g.beginPath();g.roundRect(x-40,i===1?13:32,80,i===1?169:150,[40,40,1,1]);g.clip();
      g.globalAlpha=a;g.drawImage(s.back,0,0);g.globalCompositeOperation='screen';
      g.fillStyle='#ffc65d77';g.fillRect(x-40,0,80,182);g.restore();
      palaceLight(g,x,125,99,'#ffd27b',a*.68);
    }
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
    if(t<3470)draw(t<2570?s.step:s.young,t<2570?150:141,1-f(t,3270,3470));
    else draw(s.adult,Math.round(228+14*grow),f(t,3470,3680));
    for(let i=0;i<40;i++){
      const u=(i*.721+t/1640)%1;
      g.globalAlpha=ring*Math.sin(u*Math.PI);spark(g,320+(i%2?1:-1)*(54+(i*39)%85)*(1-u*.26),291-u*(114+i%6*25),i%3===0?3:1,i%2?'#fff3ae':'#bbecff');
    }
    g.globalAlpha=1;palaceLight(g,320,196,205,'#fff5c4',glint);palaceLight(g,320,201,147,'#fffed9',glint);
    if(t>3770){
      const c=f(t,3770,4320);palaceLight(g,352,241,47,'#ffc341',c*(.68+.17*Math.sin(t*.006)));
      spark(g,352,240,Math.round(c*(4+Math.sin(t*.006)*2)),'#fff9cb');
    }
    const shade=g.createLinearGradient(0,0,0,56);shade.addColorStop(0,'#05132eee');shade.addColorStop(1,'#08193800');
    g.fillStyle=shade;g.fillRect(0,0,640,56);g.restore();
    if(t>=s.reveal&&name.hidden)showCaption(s);
  }
