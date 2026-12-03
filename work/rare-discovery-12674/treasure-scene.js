  const jewelWidth = 304, jewelHeight = 156, jewelX = jewelWidth / 2;
  const lockLeft=jewelX-6, lockTop=117;
  const starPath = [[35,91],[54,67],[75,72],[91,46],[116,51],[143,31],[167,42],[193,33],[217,55],[244,62],[265,86]];
  const tau = Math.PI * 2;

  function startChestSound(s) {
    // Reuse the town's player-activated audio context. Removing the bus silences interrupted scenes.
    const audio=audioTown75;
    if(!audio)return;
    function schedule(){
      if(scene!==s||audio.state!=='running')return;
      const start=audio.currentTime-(performance.now()-s.start)/1000;
      const bus=s.sound=audio.createGain();bus.gain.value=.76;bus.connect(audio.destination);
      function note(at,frequency,endFrequency,length,volume,wave){
        const from=Math.max(start+at,audio.currentTime),end=from+length;
        const source=audio.createOscillator(),level=audio.createGain();
        source.type=wave;source.frequency.setValueAtTime(frequency,from);
        source.frequency.exponentialRampToValueAtTime(endFrequency,end);
        level.gain.setValueAtTime(.0001,from);level.gain.exponentialRampToValueAtTime(volume,from+.007);
        level.gain.exponentialRampToValueAtTime(.0001,end);
        source.connect(level);level.connect(bus);source.start(from);source.stop(end+.01);
        source.onended=()=>{source.disconnect();level.disconnect();};
      }
      function scrape(at,length,pitch,volume) {
        const count=Math.ceil(audio.sampleRate*length),clip=audio.createBuffer(1,count,audio.sampleRate);
        const samples=clip.getChannelData(0);let seed=1973;
        for(let i=0;i<count;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;samples[i]=seed/2147483648-1;}
        const from=Math.max(start+at,audio.currentTime),src=audio.createBufferSource(),filter=audio.createBiquadFilter(),gain=audio.createGain();
        src.buffer=clip;filter.type='bandpass';filter.frequency.setValueAtTime(pitch,from);
        filter.frequency.exponentialRampToValueAtTime(pitch*.48,from+length);filter.Q.value=.8;
        gain.gain.setValueAtTime(.0001,from);gain.gain.exponentialRampToValueAtTime(volume,from+.008);
        gain.gain.exponentialRampToValueAtTime(.0001,from+length);
        src.connect(filter);filter.connect(gain);gain.connect(bus);src.start(from);
        src.onended=()=>{src.disconnect();filter.disconnect();gain.disconnect();};
      }
      const open=s.open/1000;
      for(const p of [.35,.66]){
        scrape(open*p,.10,1900,.10);note(open*p+.024,420,245,.065,.043,'triangle');
      }
      note(open-.15,1280,890,.08,.047,'sine');
      scrape(open+.012,.14,3100,.24);
      note(open+.112,173,75,.21,.28,'sine');note(open+.116,382,200,.11,.11,'triangle');
      scrape(open+.119,.085,980,.27);
      const notes=s.ur?[587.33,739.99,880,1174.66]:[523.25,659.25,783.99];
      notes.forEach((hz,i)=>{
        const at=open+.25+i*.083;
        note(at,hz,hz,.40,.064,'sine');note(at,hz*2.01,hz*2,.17,.014,'sine');
      });
    }
    if(audio.state==='running')schedule();
    else if(audio.state==='suspended')audio.resume().then(schedule).catch(()=>{});
  }

  function linePixels(g,x,y,u,v,color) {
    const steps = Math.max(1,Math.ceil(Math.max(Math.abs(u-x),Math.abs(v-y))));
    g.fillStyle=color;
    for(let i=0;i<=steps;i++)g.fillRect(Math.round(x+(u-x)*i/steps),Math.round(y+(v-y)*i/steps),1,1);
  }
  function diamond(g,x,y,r,color) {
    x=Math.round(x);y=Math.round(y);g.fillStyle=color;
    for(let i=-r;i<=r;i++)g.fillRect(x-r+Math.abs(i),y+i,2*(r-Math.abs(i))+1,1);
  }
  function glint(g,x,y,size,tint) {
    if(size<1)return;
    size=Math.round(size);
    spark(g,x,y,size,tint);
    if(size>3){diamond(g,x,y,2,tint);diamond(g,x,y,1,'#fff5d0');}
  }
  function oval(g,x,y,rx,ry,color) {
    g.fillStyle=color;
    for(let j=-ry;j<=ry;j++){
      const edge=Math.round(rx*Math.sqrt(Math.max(0,1-j*j/(ry*ry))));
      g.fillRect(Math.round(x)-edge,Math.round(y)+j,edge*2+1,1);
    }
  }
  function arc(g,x,y,rx,ry,start,end,color) {
    const steps=Math.ceil((end-start)*Math.max(rx,ry));
    let lastX,lastY;g.fillStyle=color;
    for(let i=0;i<=steps;i++){
      const a=start+(end-start)*i/steps,px=Math.round(x+rx*Math.cos(a)),py=Math.round(y+ry*Math.sin(a));
      if(px!==lastX||py!==lastY)g.fillRect(px,py,1,1);
      lastX=px;lastY=py;
    }
  }
  function ceilingMarks(g,ur) {
    const ink=ur?'#b2baca33':'#c297643d', edge=ur?'#a99a7d73':'#cca66878';
    for(const [a,b] of [[3.37,4.37],[5.06,6.04]]){
      arc(g,jewelX,102,113,75,a,b,ink);arc(g,jewelX,102,117,77,a,b,ink);
      for(let k=0;k<7;k++){
        const t=a+(b-a)*k/6,c=Math.cos(t),s=Math.sin(t);
        linePixels(g,jewelX+111*c,102+74*s,jewelX+117*c,102+77*s,k%3===0?edge:ink);
      }
    }
  }
  function bezel(g,ur) {
    for(const xx of [0,jewelWidth-1])for(const yy of [0,jewelHeight-1]){
      const dx=xx===0?1:-1,dy=yy===0?1:-1;
      const path=(points,shade)=>{
        for(let j=1;j<points.length;j++){
          const [a,b]=points[j-1],[c,d]=points[j];
          linePixels(g,xx+dx*a,yy+dy*b,xx+dx*c,yy+dy*d,shade);
        }
      };
      path([[4,28],[4,11],[10,5],[32,5]],'#e8c886');
      path([[7,27],[7,16],[15,8],[25,8]],'#a57d55');
      path([[10,20],[10,14],[15,14],[15,11],[21,11]],'#cfaa73');
      path([[8,25],[11,22],[14,22]],'#836a50');
      diamond(g,xx+dx*8,yy+dy*9,2,'#a3794c');
      g.fillStyle=ur?'#a8d8c8':'#ffdc8a';g.fillRect(xx+dx*8,yy+dy*8,1,1);
    }
  }
  function treasureBackdrop(s) {
    const back=document.createElement('canvas');back.width=jewelWidth;back.height=jewelHeight;
    const g=back.getContext('2d');g.imageSmoothingEnabled=false;
    g.fillStyle=s.ur?'#19283d':'#342e33';g.fillRect(0,0,jewelWidth,jewelHeight);
    g.save();g.translate(0,43);g.scale(jewelWidth/400,113/106);drawAdventureBackground(g,6,64);g.restore();
    const tint=g.createLinearGradient(0,0,0,jewelHeight);
    const stops=s.ur?['#141e37','#1c304aee','#273d52c9','#293749b7','#181e30df']:
      ['#292435','#383141f2','#584445d2','#454541bb','#30242ddb'];
    [0,.3,.58,.82,1].forEach((p,i)=>tint.addColorStop(p,stops[i]));
    g.fillStyle=tint;g.fillRect(0,0,jewelWidth,jewelHeight);
    glow(g,jewelX,103,78,s.ur?'75,140,162':'185,116,65',.24);
    for(let i=0;i<63;i++){
      const x=(i*97+11)%jewelWidth,y=7+(i*i*7+17*i)%112;
      if(x>102&&x<202&&y<23)continue;
      g.fillStyle=i%4?'#e3d2a04a':'#eae5bb80';g.fillRect(x,y,1,1);
    }
    ceilingMarks(g,s.ur);
    // A low inlaid plinth keeps the hinged lid and the real collection sprite in silhouette.
    oval(g,jewelX,145,77,6,'#151d29');oval(g,jewelX,142,72,6,'#483737');
    oval(g,jewelX,141,72,5,'#936941');oval(g,jewelX,139,72,6,'#c49c65');
    oval(g,jewelX,138,71,6,'#5c5a59');oval(g,jewelX,137,66,5,'#38434b');
    arc(g,jewelX,137,63,4,0,Math.PI,'#96825f');
    for(const side of [-1,1]){diamond(g,jewelX+side*58,137,2,'#a27e50');g.fillStyle='#e6c78e';g.fillRect(jewelX+side*58,136,1,1);}
    bezel(g,s.ur);
    return back;
  }
  function traceStars(g,t,open) {
    if(t<220)return;
    const at=progress(t,220,open-330)*(starPath.length-1);
    for(let j=0;j<=at;j++){
      const [x,y]=starPath[j];
      if(j+1<starPath.length){
        const [ux,uy]=starPath[j+1],f=Math.min(1,at-j),endX=x+(ux-x)*f,endY=y+(uy-y)*f;
        linePixels(g,x,y+1,endX,endY+1,'#978c854d');
        linePixels(g,x,y,endX,endY,'#dfc898');
        if(f<1){glow(g,endX,endY,8,'180,221,223',.49);glint(g,endX,endY,3,'#fff0bc');}
      }
      glow(g,x,y,6,'187,222,226',.36);
      glint(g,x,y,j===5?4:j%3===0?3:2,j%3===0?'#c8eee0':'#f7d999');
    }
  }
  function smooth(n){return n*n*(3-2*n);}
  function kick(t,from,to){
    const f=progress(t,from,to);
    return f>0&&f<1?Math.sin(Math.PI*f):0;
  }
  function chestPose(t,open) {
    const hit=t-open;
    if(hit<0){
      const a=kick(t,open*.22,open*.47),b=kick(t,open*.54,open*.80);
      return {angle:4*a+11*b,dx:Math.round(1.7*a-2.3*b),dy:Math.round(-2*b+kick(t,open*.78,open*.86))};
    }
    const swing=progress(hit,0,150),back=smooth(progress(hit,150,298)),settle=smooth(progress(hit,298,420));
    return {angle:116*(1-(1-swing)**2.45)-19*back+8*settle,dx:0,
      dy:Math.round(-3*kick(hit,0,145)+2*kick(hit,145,255))};
  }
  function drawCoffer(g,pose) {
    if(!adventureChest.naturalWidth)return;
    // Use the game's original 32 px closed and open drawings at exactly double size.
    // Only the upper rows move around the hinge. The feet stay planted through the snap.
    const x=jewelX-32+pose.dx,y=80+pose.dy, hinge=20, opening=pose.angle/105;
    if(opening<.015){g.drawImage(adventureChest,0,0,32,32,x,y,64,64);return;}
    const cell=opening<.65?1:2;
    const height=Math.round(40*(.30+.70*opening));
    g.drawImage(adventureChest,32*cell,0,32,hinge,x,y+40-height,64,height);
    const lowerCell=opening<.28?0:cell;
    g.drawImage(adventureChest,32*lowerCell,hinge,32,32-hinge,x,y+40,64,24);
    if(opening<.60){
      const tilt=progress(opening,0,.60), closedHeight=40-Math.round(13*tilt);
      g.save();g.globalAlpha=1-smooth(progress(tilt,.38,1));
      g.drawImage(adventureChest,0,0,32,hinge,x,y-Math.round(4*tilt),64,closedHeight);
      g.restore();
    }
  }
  function drawSeam(g,pose,charge,t,hold) {
    const x=jewelX+pose.dx,y=lockTop+pose.dy;
    g.save();g.globalAlpha=charge;
    linePixels(g,x-26,y+1,x+17,y+1,'#dfa860');
    linePixels(g,x-25,y,x+16,y,'#ffde87');
    linePixels(g,x+17,y+1,x+25,y-2,'#db9351');
    const lock=x-6;
    glow(g,lock,y,20,'255,182,75',.55*charge);
    const cross=hold?4:2+Math.round(1.5*(.5+.5*Math.sin(t/130)));
    glint(g,lock,y,cross,'#fff0b1');
    if(charge>.45){
      const spread=8+14*charge;
      linePixels(g,lock-spread,y,lock+spread,y,'#ffdc9482');
    }
    g.restore();
  }
  function inwardMotes(g,s,t) {
    const until=s.open-245;
    for(let i=0;i<18;i++){
      const start=70+(i%9)*((until-520)/8);
      const p=progress(t,start,start+420+(i%4)*70);
      if(p<=0||p>=1)continue;
      const side=i%2===0?-1:1,tail=(1-p)**1.2;
      const x=jewelX-4+side*(28+(i*17)%83)*tail;
      const y=120-(17+(i*23)%59)*tail-Math.sin(p*Math.PI)*9;
      g.save();g.globalAlpha=Math.sin(p*Math.PI)*.86;
      linePixels(g,x+side*(4-i%3),y-2,x,y,s.ur?'#82b5be':'#d29351');
      glint(g,x,y,1+(i%6===0?1:0),s.ur&&i%3===0?'#bee9dc':'#ffe4a4');g.restore();
    }
  }
  // <edge-tides>
  function lightFans(g,s,hit) {
    const grow=progress(hit,0,165),fade=1-.8*smooth(progress(hit,220,780));
    if(grow<=0)return;
    const base=120,spread=1-(1-grow)**3;
    glow(g,jewelX,base-12,81,s.ur?'243,203,130':'254,182,69',.64*fade);
    g.save();
    for(let i=0;i<16;i++){
      const a=(-155+i*8.6)*Math.PI/180, len=(48+(i*29)%85)*spread;
      const x=jewelX+i%5-2,tipX=x+Math.cos(a)*len,tipY=base+Math.sin(a)*len;
      const half=(i%4===0?.083:.035);
      const grad=g.createLinearGradient(x,base,tipX,tipY);
      grad.addColorStop(0,'#fff1bd');grad.addColorStop(.52,s.ur&&i%4===0?'#9fdcda':'#f5bf73');grad.addColorStop(1,'#efd89a00');
      g.globalAlpha=(i%3===0?.55:.36)*fade;g.fillStyle=grad;
      g.beginPath();g.moveTo(x-2,base);g.lineTo(x+Math.cos(a-half)*len,base+Math.sin(a-half)*len);
      g.lineTo(x+Math.cos(a+half)*len,base+Math.sin(a+half)*len);g.lineTo(x+2,base);g.fill();
    }
    g.restore();
    for(let i=0;i<2;i++){
      const p=progress(hit,i*115,i*115+515);
      if(p<=0||p>=1)continue;
      const scale=1-(1-p)**2;g.save();g.globalAlpha=(1-p)*.9;
      arc(g,jewelX,137,24+scale*100,2+scale*14,0,tau,i===0?'#ffe5a0':'#d1b282');g.restore();
    }
  }
  function shower(g,s,hit) {
    const colors=s.ur?['#ffedb8','#c1e7dc','#d6c2e1','#f5c47c']:['#fff2b4','#ffc567','#dc8e47','#f6da94'];
    for(let i=0;i<34;i++){
      const f=(hit-(i%5)*19)/1000,life=.48+(i%7)*.092;
      if(f<=0||f>=life)continue;
      const a=(-164+((i*43)%147))*Math.PI/180,speed=53+(i*37)%109;
      const vx=Math.cos(a)*speed,vy=Math.sin(a)*speed;
      const x=jewelX+(i%7-3)*2+vx*f,y=112+vy*f+48*f*f;
      const shade=colors[i%4];
      g.save();g.globalAlpha=Math.min(1,(life-f)*5);
      if(i%4===0){
        linePixels(g,x-vx*.052,y-(vy+96*f)*.052,x,y,shade);glint(g,x,y,2+(i%8===0?1:0),shade);
      }else if(i%4===1){
        diamond(g,x,y,1,shade);g.fillStyle='#fff1c3';g.fillRect(Math.round(x),Math.round(y)-1,1,1);
      }else{
        g.fillStyle=shade;g.fillRect(Math.round(x),Math.round(y),i%3===0?2:1,i%2===0?2:1);
      }
      g.restore();
    }
  }
  function relicHalo(g,s,x,y,lift,t) {
    const metal=s.ur?'#b9d7cc':'#eac17c', radius=30+Math.round(5*lift);
    glow(g,x,y,radius+17,s.ur?'244,208,136':'255,211,119',.69);
    g.save();g.globalAlpha=.58*lift;
    for(let k=0;k<4;k++){
      const a=k*Math.PI/2+.16;
      arc(g,x,y,radius,radius*.88,a,a+.98,metal);
      const c=Math.cos(a-.16),z=Math.sin(a-.16);
      diamond(g,x+c*(radius+1),y+z*(radius*.88+1),2,'#e9d5a0');
    }
    g.restore();
    for(let i=0;i<9;i++){
      const a=i*2.399+.4,rad=31+(i%3)*6;
      const intensity=.5+.5*Math.sin(t/280+i*2.3);
      if(intensity<.25)continue;
      g.save();g.globalAlpha=.5+.4*intensity;
      glint(g,x+Math.cos(a)*rad,y+Math.sin(a)*rad*.67,1+Math.round(intensity*(i%3===0?3:1)),i%3===0?metal:'#fff0ca');g.restore();
    }
  }
  function paintTreasure(s,t) {
    const g=picture,hit=t-s.open,charge=smooth(progress(t,65,s.open-250)),pose=chestPose(t,s.open);
    g.globalAlpha=1;g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    if(s.ur)traceStars(g,t,s.open);
    if(hit<0){
      glow(g,jewelX-4,114,54,s.ur?'234,191,111':'252,172,66',.13+.45*charge);
      inwardMotes(g,s,t);
    }else lightFans(g,s,hit);
    oval(g,jewelX,139,43,4,'#17232b88');
    drawCoffer(g,pose);
    paintInflow(s,t,pose);
    if(hit<0)drawSeam(g,pose,charge,t,t>=s.open-245);
    else {
      const source=1-smooth(progress(hit,90,510));
      if(source>0)glow(g,jewelX,116,35,'255,225,151',.82*source);
      shower(g,s,hit);
    }
    const appear=progress(t,s.reveal,s.reveal+440);
    if(appear<=0)return;
    const lift=1-(1-appear)**3,cy=Math.round(111-59*lift);
    g.save();g.globalAlpha=progress(appear,0,.43);
    relicHalo(g,s,jewelX,cy,lift,t);
    const art=spriteTreasureV161(s.id),size=2*Math.round((32+28*lift)/2);
    if(art?.width)g.drawImage(art,jewelX-size/2,cy-size/2,size,size);
    g.restore();
    if(appear>.49 && name.hidden)showCaption(s);
  }
