  // Both the parchment and the workshop use the same 304px stage as treasure reveals.
  const pageY=97;
  function patternBackdrop(){
    return pixelSprite(jewelWidth,176,g=>{
      const sky=g.createLinearGradient(0,0,0,176);
      sky.addColorStop(0,'#10192e');sky.addColorStop(.64,'#274866');sky.addColorStop(1,'#121f35');
      g.fillStyle=sky;g.fillRect(0,0,304,176);
      for(let x=8;x<304;x+=12)linePixels(g,x,24,x,169,'#9dbda619');
      for(let y=25;y<176;y+=12)linePixels(g,8,y,296,y,'#a0c6c31b');
      glow(g,152,96,116,'102,145,174',.34);
      for(const r of [54,66,72,74,99]){
        arc(g,152,pageY,r,r,0,tau,'#b5d3d341');
      }
      for(let j=0;j<60;j++){
        const a=j*tau/60,u=Math.sin(a),v=Math.cos(a),r=j%5?69:65;
        linePixels(g,152+u*r,pageY+v*r,152+u*72,pageY+v*72,j%5?'#97b1b370':'#f2d19590');
      }
      for(const side of [-1,1]){
        g.save();g.translate(side<0?0:304,0);g.scale(-side,1);
        for(const y of [30,150]){
          linePixels(g,19,y,71,y,'#aecccf66');
          for(let i=0;i<14;i++)linePixels(g,19+i*4,y,19+i*4,y+(i%4?2:5),'#aecccf66');
        }
        for(const r of [15,18,26])arc(g,35,89,r,r,0,tau,'#a6cacf4d');
        linePixels(g,9,89,71,89,'#bfcfaa59');linePixels(g,35,52,35,132,'#bfcfaa59');
        for(let i=0;i<4;i++){
          const y=51+i*6;
          linePixels(g,54,y,70+(i*23)%25,y,'#c9dab265');
        }
        for(let i=0;i<9;i++){
          const x=26+(i*19)%60,y=108+(i*13)%36;
          linePixels(g,x,y,x+7,y-7,'#b5d3d359');
        }
        g.restore();
      }
      bezel(g,true);
    });
  }

  function patternSound(note,scrape,open){
    note(.04,290,532,.39,.065,'sine');scrape(.05,.26,1020,.085);
    for(const [wave,tones] of [[.43,[440,554,659,880,1109]],[1.31,[554,659,880,1109,1318]]]){
      tones.forEach((hz,i)=>{
        const at=wave+.153*i;
        note(at,hz,hz,.34,.075,'sine');note(at,hz*2.003,hz*2,.18,.019,'triangle');
      });
    }
    // Let the last resonance fade before the seal breaks.
    scrape(open,.068,4900,.44);note(open,1320,315,.066,.23,'triangle');
    note(open+.026,249,112,.14,.22,'sine');scrape(open+.10,.36,2000,.24);
    note(open+.32,227,125,.105,.14,'triangle');
    for(let i=0;i<6;i++)scrape(open+.45+i*.112,.1,3600-i*207,.078);
    [440,554.37,659.25,880,1108.73,1318.51].forEach((hz,i)=>{
      const at=open+1.31+i*.085;
      note(at,hz,hz,.83,.09,'sine');note(at,2*hz,2.005*hz,.34,.022,'triangle');
    });
    for(const hz of [330,440,659,880])note(open+1.91,hz,hz,1.28,.06,'sine');
  }

  function roller(g,x,side){
    const bar=(dx,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x+dx,y,w,h);};
    bar(-6,29,13,136,'#382225');bar(-5,30,11,134,'#73432b');
    bar(-2,30,4,134,'#e3a951');
    for(const end of [0,1]){
      const y=end?152:31;
      bar(-9,y,19,12,'#44282b');bar(-8,y+1,17,9,'#a46535');
      bar(-6,y+1,5,8,'#ffd481');bar(-3,y+1,2,8,'#fff1ad');bar(5,y+1,2,9,'#6c3e26');
      bar(-8,y+3,17,3,'#46302a');bar(-8,y+3,16,1,'#ecb758');
      diamond(g,x,y+5,3,'#814a2d');diamond(g,x,y+4,2,'#ffdd81');
    }
    const bands=['#442e28','#95613b','#c48a4a','#e5b967','#f6d992','#fff0b5','#ffefb7',
      '#f9df9d','#f4d08c','#eabe77','#d5a264','#b47a41','#815032','#4a3026'];
    for(let i=0;i<bands.length;i++)bar(i-7,42,1,111,bands[i]);
    for(const y of [43,48,144,149]){
      bar(-6,y,12,2,'#966035');bar(-4,y,6,1,'#efbc64');
    }
    bar(side<0?5:-7,47,2,100,'#8e55385c');
  }

  function parchment(g,spread){
    const half=Math.round(19+spread*99),x=152-half;
    g.fillStyle='#422632';g.fillRect(x,44,2*half,106);
    const color=g.createLinearGradient(x,0,x+2*half,0);
    for(const [u,c] of [[0,'#aa6d38'],[.1,'#efc887'],[.34,'#ffeaaf'],[.63,'#fff1c9'],[.91,'#efca8c'],[1,'#995632']])color.addColorStop(u,c);
    g.fillStyle=color;g.fillRect(x,45,half*2,103);
    for(let i=0;i<585;i++){
      const px=(i*109+17)%235-117,py=(i*47+i*i*19)%101;
      if(Math.abs(px)>half)continue;
      g.fillStyle=i%2?'#9d5c2421':'#fffad465';g.fillRect(152+px,46+py,1+i%3,1);
    }
    for(const y of [48,51,141,144]){
      linePixels(g,x,y,304-x,y,'#a06b38');
      linePixels(g,x,y+1,304-x,y+1,'#fff1a8');
    }
    for(const side of [-1,1]){
      const a=152+side*(half-11);
      linePixels(g,a,51,a,141,'#b28146');
      for(const y of [56,136]){
        diamond(g,a,y,4,'#a76c36');diamond(g,a,y,3,'#ffe09b');diamond(g,a,y,1,'#76452c');
        linePixels(g,a,y,a-side*7,y,'#a76c36');
      }
      roller(g,152+side*half,side);
    }
  }

  function band(g,hit){
    const loosen=progress(hit,0,260);
    g.save();g.globalAlpha=1-loosen;
    for(const side of [-1,1]){
      g.save();g.translate(152+side*loosen*93,pageY+loosen*22);
      g.scale(side,1);g.rotate(loosen*.55);
      for(const [y,h,col] of [[-15,31,'#211c30'],[-14,28,'#274575'],[-13,1,'#e9b765'],
        [-10,1,'#769cd3'],[-9,16,'#233e69'],[6,6,'#172943'],[11,1,'#ce8e41']]){
        g.fillStyle=col;g.fillRect(0,y,27,h);
      }
      g.fillStyle='#82aada59';g.fillRect(14,-12,5,23);
      diamond(g,22,0,3,'#d3a25b');diamond(g,22,0,2,'#152f4b');
      g.restore();
    }
    g.restore();
  }

  function wax(g,hit,power){
    const off=progress(hit,0,450);
    g.save();g.translate(152+Math.round(82*off),pageY-Math.round(57*4*off*(1-off))+Math.round(off*34));
    g.rotate(off*2.2);g.globalAlpha=1-progress(off,.57,1);
    glow(g,0,0,41,'255,187,72',power*.75);
    for(let k=0;k<15;k++){
      const x=Math.round(16*Math.cos(k*tau/15)),y=Math.round(16*Math.sin(k*tau/15));
      oval(g,x,y+1,5,5,'#4d2125');oval(g,x,y,4,4,y<0?'#f17c4a':'#ac3428');
    }
    for(const [y,r,c] of [[0,18,'#9c2b27'],[-1,17,'#ef6440'],[0,15,'#ff9f57'],[1,14,'#76232b'],[1,13,'#b8312d']])oval(g,0,y,r,r,c);
    arc(g,0,0,17,17,3.42,4.73,'#ffe1a8');
    if(power>.91){
      g.save();g.globalAlpha*=progress(power,.91,1);
      arc(g,0,0,15,15,0,tau,'#ffda79');
      for(let i=0;i<6;i++){
        const a=i*tau/6;
        glint(g,17*Math.cos(a),17*Math.sin(a),i%3?1:3,'#fff4b0');
      }
      g.restore();
    }
    const crest=power>.7?'#fff4b7':power>.25?'#f4bd5e':'#84282b';
    g.save();g.globalAlpha*=.55+.45*power;
    for(let side of [-1,1]){
      linePixels(g,0,-10,side*8,-4,crest);linePixels(g,side*8,-4,side*6,5,crest);
      linePixels(g,side*6,5,0,10,crest);linePixels(g,side*5,-4,0,4,crest);
      diamond(g,side*5,-4,1,crest);
    }
    glint(g,0,-2,Math.round(2+power*2),crest);
    g.restore();g.restore();
  }

  // Ruler guides, construction lines and an ink outline of the corresponding recipe.
  function drawDraft(g,id,x,p){
    g.save();g.translate(Math.round(x),96);
    const guides='#89735388',ink='#2c4760';
    const sand=id==='star';
    const strokes=[
      [[-41,-33],[41,-33]], [[-41,33],[41,33]], [[-36,-38],[-36,38]], [[36,-38],[36,38]],
      [[-43,0],[43,0]],[[0,-38],[0,38]], [[-39,-30],[-33,-36]], [[33,36],[39,30]]
    ];
    if(sand){
      strokes.push([[-17,-23],[17,-23],[17,-19],[-17,-19],[-17,-23]],
        [[-17,24],[17,24],[17,20],[-17,20],[-17,24]],
        [[-13,-18],[-12,-11],[-3,-2],[-3,2],[-12,12],[-13,19]],
        [[13,-18],[12,-11],[3,-2],[3,2],[12,12],[13,19]],
        [[-10,-12],[10,-12],[0,-2],[-10,-12]], [[-10,18],[0,10],[10,18]],
        [[-15,-18],[-23,-12],[-29,0],[-24,13],[-14,20]],
        [[16,20],[25,13],[29,0],[25,-11],[17,-18]],
        [[-5,-27],[0,-32],[5,-27],[0,-22],[-5,-27]]);
    }else{
      strokes.push([[-4,-24],[-6,-28],[-4,-32],[4,-32],[6,-28],[4,-24],[-4,-24]],
        [[-6,-21],[-13,-15],[-18,4],[-27,13],[-25,18],[-12,23],[0,24],[12,23],[25,18],[27,13],[18,4],[13,-15],[6,-21],[-6,-21]],
        [[-26,14],[-15,10],[0,9],[15,10],[26,14]],
        [[-5,24],[-4,28],[0,32],[4,28],[5,24]],
        [[-18,6],[-8,-8],[0,8],[8,-8],[18,6]],
        [[0,-25],[0,-7]],[[-9,-21],[9,-11]],[[-9,-11],[9,-21]]);
    }
    const total=strokes.reduce((n,path)=>n+path.length-1,0);
    let remaining=p*total;
    for(const [i,path] of strokes.entries()){
      for(let j=1;j<path.length&&remaining>0;j++,remaining--){
        const [a,b]=path[j-1],[c,d]=path[j],f=Math.min(1,remaining);
        const u=a+(c-a)*f,v=b+(d-b)*f;
        linePixels(g,a,b,u,v,i<8?guides:ink);
        if(remaining<=1)glint(g,u,v,3,'#fffcdd');
      }
    }
    if(p>=.98){
      arc(g,0,0,31,31,0,tau,'#996d3766');
      for(let n=-30;n<=30;n+=5)linePixels(g,n,33,n,n%10?35:37,'#987044');
    }
    g.restore();
  }

  function showPattern(s){
    showCaption(s);
    const tip=s.explanation=document.createElement('span');
    tip.className='pattern-tip';tip.textContent='クラフト工房で作れるようになった！';
    name.after(tip);
    // Use the atlas element directly, without changing inventory or collection flags.
    picture.canvas.insertAdjacentHTML('afterend',equipmentArt12514(s.id));
    s.sample=picture.canvas.nextElementSibling;
    s.sample.classList.add('pattern-sample');
  }

  function paintPattern(s,t){
    const g=picture,hit=t-s.open,settle=s.open-480;
    const phase=hit<0?Math.min(t,settle):t;
    const power=smooth(progress(phase,800,settle));
    const dy=hit>=0?0:Math.round(9*(1-smooth(progress(t,0,470)))+3*Math.sin(phase/243)*(1-power));
    g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    glow(g,152,pageY+dy,93,'244,175,71',.16+.31*power);
    for(let i=0;i<44;i++){
      const life=(phase/2450+i*.618)%1;
      const x=12+(i*79)%280+Math.sin(i+life*5)*5,y=162-life*133;
      g.save();g.globalAlpha=Math.sin(Math.PI*life);
      glint(g,x,y,i%5?1:2,i%3?'#fff2b6':'#ffbf5a');g.restore();
    }
    const spread=1-(1-progress(hit,85,432))**3+.044*kick(hit,284,470)-.015*kick(hit,470,575);
    g.save();g.translate(0,dy);
    parchment(g,spread);
    if(hit<260)band(g,hit);
    if(hit<450)wax(g,hit,power);
    g.restore();
    if(hit<0){
      if(power>.45){
        const r=33-8*power;
        for(let j=0;j<8;j++){
          const a=j*tau/8+phase*.0018;
          glint(g,152+r*Math.cos(a),pageY+dy+r*Math.sin(a),j%2?1:2,'#ffea8a');
        }
      }
      paintInflow(s,t,{dx:152-lockLeft,dy:pageY+dy-lockTop});return;
    }
    if(s.inflow){s.inflow.layer.remove();s.inflow=null;}
    if(hit<650){
      const u=progress(hit,0,650);
      g.save();g.globalAlpha=1-u;
      for(let j=0;j<26;j++){
        const a=j*2.399,r=(41+(j*19)%102)*Math.sqrt(u);
        glint(g,152+Math.cos(a)*r,pageY+Math.sin(a)*r*.62,j%4?2:4,'#fff5ac');
      }
      g.restore();
    }
    if(hit<403)return;
    const ink=progress(hit,403,1220),lift=smooth(progress(t,s.reveal,s.reveal+508));
    drawDraft(g,s.id,152-47*lift,ink);
    if(t<s.reveal)return;
    if(!s.sample)showPattern(s);
    const x=152+49*lift,y=pageY+5-10*lift-5*kick(t,s.reveal,s.reveal+580)+2*Math.sin((t-s.reveal)/325);
    g.save();g.globalAlpha=lift;
    glow(g,x,y,49,'255,255,235',.94);
    for(let i=0;i<10;i++){
      const a=i*tau/10+t*.00049;
      glint(g,x+42*Math.cos(a),y+39*Math.sin(a),2+1.6*Math.cos(5*i+t*.007),'#b98032');
    }
    linePixels(g,149,96,160,96,'#9b5d29');linePixels(g,157,93,160,96,'#9b5d29');linePixels(g,157,99,160,96,'#9b5d29');
    g.restore();
    const css=s.sample.style;
    const scale=picture.canvas.clientWidth/304;
    css.left=(x/304*100)+'%';css.top=(y*scale)+'px';
    css.width=(14+11*lift)+'%';css.opacity=Math.min(1,lift*3);
  }
