  // The two pieces share a pixel boundary so even a single open seam follows the shell.
  const fissure=[[33,3],[30,13],[36,21],[28,30],[33,36],[24,46],[34,52],[29,61],[37,68],[32,77]];
  let shellArt;
  function eggshell(){
    if(shellArt)return shellArt;
    const spots=[[10,42,5,8],[22,23,6,6],[45,47,7,9],[30,65,6,4],[48,19,3,5],
                 [16,57,3,3],[42,31,2,2],[28,12,2,2],[8,51,2,2],[51,61,3,4]];
    const cream=['#4c3732','#916443','#ba8857','#d5a967','#eac486','#f6dc9d','#ffeab9','#fff4d3','#fffae5'];
    const jade=['#4c3732','#34504a','#34665b','#418372','#56a589','#79bea0','#9fd4ae','#cce9c0','#e6fad9'];
    const cut=[];
    for(let k=1;k<fissure.length;k++){
      const [x0,y0]=fissure[k-1],[x1,y1]=fissure[k];
      for(let y=y0;y<=y1;y++)cut[y]=Math.round(x0+(x1-x0)*(y-y0)/(y1-y0));
    }
    const whole=pixelSprite(64,80,g=>{
      for(let y=3;y<=77;y++){
        const v=(y-40)/37,half=Math.round(28*Math.sqrt(1-v*v)*(1+.19*v))+2;
        for(let x=32-half;x<=32+half;x++){
          const u=(x-32)/half,z=Math.sqrt(Math.max(0,(1-u*u)*(1-v*v)));
          const light=.72*z-.38*u-.4*v;
          const grain=((x*31+y*137+x*y*3)%23)/110;
          const edge=Math.min(half-Math.abs(x-32),y-3,77-y);
          let tone=edge<1?0:Math.max(1,Math.min(8,Math.floor(3.45+light*4.9+grain)));
          if(edge===1)tone=y<40&&x<39?4:1;
          if(edge===2&&x>36&&y>44)tone=4;
          const spot=spots.find(([a,b,rx,ry])=>((x-a)/rx)**2+((y-b)/ry)**2<=1);
          let ink=cream[tone];
          if(spot&&edge>1){
            const [a,b,rx,ry]=spot;
            const rim=((x-a)/rx)**2+((y-b)/ry)**2>.68;
            ink=rim?cream[Math.max(1,tone-3)]:jade[Math.max(1,tone-1)];
            if(rim&&y>b)ink=cream[Math.min(8,tone+1)];
          }
          g.fillStyle=ink;g.fillRect(x,y,1,1);
        }
      }
      for(const [x,y,r] of [[32,38,5],[15,35,2],[43,60,2],[38,14,2],[18,64,2]]){
        diamond(g,x,y,r+1,'#a76b37');diamond(g,x,y,r,'#e4a949');
        diamond(g,x,y,r-1,'#ffdf80');glint(g,x,y,r,'#fff5bf');
      }
      linePixels(g,15,27,12,34,'#fffee8');
      linePixels(g,18,20,22,16,'#fffef4');glint(g,20,18,2,'#ffffff');
    });
    const pieces=[-1,1].map(side=>pixelSprite(64,80,g=>{
      for(let y=3;y<=77;y++){
        const x=side<0?0:cut[y],w=side<0?cut[y]:64-cut[y];
        g.drawImage(whole,x,y,w,1,x,y,w,1);
        g.fillStyle='#79452d';g.fillRect(cut[y]+(side<0?-1:0),y,1,1);
        g.fillStyle=y%5?'#fff4ba':'#e5be7d';g.fillRect(cut[y]+(side<0?-2:1),y,1,1);
      }
    }));
    shellArt={whole,pieces};
    return shellArt;
  }

  function hatchBackdrop(){
    return pixelSprite(jewelWidth,174,g=>{
      g.imageSmoothingEnabled=false;
      g.fillStyle='#17273c';g.fillRect(0,0,jewelWidth,174);
      g.save();g.translate(-54,2);g.scale(1.04,1.42);
      drawAdventureBackground(g,1,44);g.restore();
      const dusk=g.createLinearGradient(0,0,0,174);
      for(const [at,c] of [[0,'#101d39'],[.25,'#1a374bdc'],[.69,'#12403696'],[1,'#0e2a2eee']])dusk.addColorStop(at,c);
      g.fillStyle=dusk;g.fillRect(0,0,jewelWidth,174);
      // Cool reflections and the dark, moss-covered banks of the egg spring.
      glow(g,152,92,107,'89,201,176',.42);
      for(let i=0;i<136;i++){
        const x=(i*53+7)%304,y=125+(i*23+i*i*7)%48;
        g.fillStyle=['#82b49054','#a0d4b254','#427e7757','#213f43aa'][i%4];
        g.fillRect(x,y,2+i%13,1);
      }
      for(const side of [-1,1]){
        g.save();g.translate(side<0?0:304,0);g.scale(-side,1);
        // Vines drape from the frame. Their highlights face the clearing.
        for(let layer=0;layer<3;layer++){
          const greens=[['#102c35','#164046','#28584c'],['#12343a','#285449','#477751'],
                        ['#223e39','#456943','#89a957']][layer];
          for(let i=0;i<26;i++){
            const u=i/25,ax=5+90*u,ay=4+56*(1-u)**3;
            const px=Math.round(ax-8+6*Math.sin(i*4.3+layer*6));
            const py=Math.round(ay-12+layer*4+7*Math.sin(i*2+layer*3));
            const direction=i%2?1:-1;
            for(let k=0;k<10;k++){
              const len=Math.round(3*Math.sin(k*Math.PI/10));
              const lx=px+k*direction,ly=py+Math.floor(k*.64);
              g.fillStyle=greens[0];g.fillRect(lx,ly-len,1,len*2+2);
              g.fillStyle=greens[1];g.fillRect(lx,ly-len,1,len*2);
              g.fillStyle=greens[2];g.fillRect(lx,ly,1,1);
            }
          }
        }
        for(const [ax,ay] of [[21,67],[38,40],[59,26]]){
          linePixels(g,ax,ay-16,ax,ay-3,'#a58e55');
          glow(g,ax,ay,12,'246,195,99',.55);
          diamond(g,ax,ay,3,'#c4863e');diamond(g,ax,ay,2,'#ffdc80');
          linePixels(g,ax,ay-2,ax,ay+2,'#fffaaf');
        }
        for(let i=0;i<72;i++){
          const x=(i*37)%95,y=136+Math.round(14*Math.cos(i*2.9))+Math.floor(x/8);
          const r=2+(i*13)%6;
          oval(g,x,y,r,Math.ceil(r*.62),'#123332');
          oval(g,x,y-1,r-1,Math.ceil(r*.45),['#28594b','#31604d','#4c7751'][i%3]);
          linePixels(g,x-r+2,y-2,x,y-3,'#82a258');
          if(i%8===1){diamond(g,x,y-4,2,i%3?'#be99d9':'#f3ce8c');spark(g,x,y-5,1,'#ffefbb');}
        }
        for(let k=0;k<4;k++){
          const x=23+k*19,y=106+Math.round(7*Math.sin(k*5));
          glow(g,x,y,12,'240,202,100',.44);
          diamond(g,x,y,1,'#ffe6a1');
        }
        g.restore();
      }
      for(let i=0;i<84;i++){
        const x=(i*53+27)%294+5,y=20+(i*47+i*i*3)%104;
        g.fillStyle=i%2?'#fff1b38c':'#b4edcf82';g.fillRect(x,y,1,1);
      }
      oval(g,152,148,73,10,'#102f34');oval(g,152,145,65,10,'#355043');
      for(let r=58;r>=33;r-=3){
        arc(g,152,140,r,Math.floor(r*.24),0,tau,'#926238');
        arc(g,152,139,r,Math.floor(r*.24),0,tau,r%2?'#dba461':'#b2814b');
      }
      oval(g,152,138,39,7,'#523628');
      for(let i=0;i<44;i++){
        const a=i*2.4,x=152+Math.round(53*Math.cos(a)),y=141+Math.round(11*Math.sin(a));
        const d=x<152?-1:1;
        linePixels(g,x,y,x+d*(3+i%9),y-4-i%4,'#332d29');
        linePixels(g,x,y-1,x+d*(3+i%9),y-5-i%4,i%3?'#a47843':'#6f904e');
        linePixels(g,x,y-2,x+d*(2+i%7),y-5-i%4,i%3?'#e5bc76':'#b1c56b');
      }
      for(let i=0;i<36;i++){
        const a=i*2.4,dx=Math.cos(a)*51,dy=Math.sin(a)*11;
        const col=['#d4a062','#a97848','#86623f','#b48651'][i%4];
        linePixels(g,152+dx,141+dy,152+dx+Math.sin(a)*12,142+dy-Math.cos(a)*3,col);
      }
      bezel(g,true);
    });
  }

  function crack(g,amount,charge){
    const branches=[[[33,36],[42,40],[46,36],[55,41]],[[28,30],[22,33],[17,29],[9,34]],
      [[24,46],[18,50],[12,49],[5,55]],[[34,52],[39,50],[45,55]]];
    const paths=[fissure.slice(4),fissure.slice(0,5).reverse(),...branches];
    for(const [index,path] of paths.entries()){
      const draw=progress(amount,index<2?0:.3+index*.07,1)*(path.length-1);
      for(let k=0;k<draw;k++){
        const [x,y]=path[k],[u,v]=path[k+1],f=Math.min(1,draw-k),a=x+(u-x)*f,b=y+(v-y)*f;
        linePixels(g,x+1,y,a+1,b,charge>.65?'#773925':'#bc8654');
        linePixels(g,x,y,a,b,charge>.78?'#fffce2':charge>.23?'#ffd562':'#633d35');
        if(charge>.64)linePixels(g,x-1,y,a-1,b,'#ffcd59');
      }
    }
  }

  function hatchSound(note,scrape,open){
    for(const [at,f] of [[.28,510],[.69,600]]){
      note(at,f,f*.52,.12,.19,'triangle');note(at+.025,f*1.9,f*1.3,.07,.055,'sine');
      scrape(at,.064,1630,.12);
    }
    scrape(.85,.095,4300,.22);scrape(.91,.046,3200,.16);
    for(const [wave,tones] of [[.926,[392,493.88,587.33,783.99,987.77]],[1.753,[493.88,659.25,783.99,987.77,1318.51]]]){
      tones.forEach((hz,i)=>{
        note(wave+i*.142,hz,hz,.33,.074,'sine');
        note(wave+i*.142,hz*2,hz*2,.16,.014,'triangle');
      });
    }
    scrape(open,.14,3100,.37);scrape(open+.05,.097,4600,.28);
    note(open,305,97,.19,.2,'triangle');note(open+.055,350,1110,.225,.15,'sine');
    [523.25,659.25,783.99,1046.5,1318.51,1567.98].forEach((hz,i)=>{
      note(open+.18+i*.087,hz,hz,.65,.095,'sine');
      note(open+.18+i*.087,2*hz,2.001*hz,.26,.019,'triangle');
    });
    [392,523.25,659.25,1046.5].forEach((hz,i)=>note(open+.91+i*.05,hz,hz,1.24,.073,'sine'));
  }

  function hatchPortrait(kind){
    const sprite=spriteMonsterHD(kind,true),w=sprite.width,h=sprite.height;
    const data=sprite.getContext('2d').getImageData(0,0,w,h).data;
    let left=w,top=h,right=0,bottom=0;
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      if(data[4*(y*w+x)+3]<32)continue;
      left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
    }
    if(left>right)return {sprite,left:0,top:0,w,h};
    return {sprite,left,top,w:right-left+1,h:bottom-top+1};
  }
  function showHatch(s){
    s.revealed=true;
    s.portrait=hatchPortrait(s.id);
    showCaption(s);
    const tag=document.createElement('span');
    tag.className='hatch-nickname';tag.textContent='「'+s.first.nickname+'」';
    name.after(tag);
  }
  function finishHatch(s){
    const row=s.queue.shift();
    const msg='🐣 ✨色違いの '+s.item.name+'の「'+row.nickname+'」が仲間に！評判アップ！';
    const previousLog=owner.log.slice(),previousNews=owner.importantNews12558?.slice();
    message(msg);
    owner.log[0].t=row.day+'日目';
    recordImportantNews12558('shiny',msg);
    owner.importantNews12558[0].day=row.day;
    if(!save(true)){
      owner.log=previousLog;owner.importantNews12558=previousNews;
      s.queue.unshift(row);
    }
  }
  function paintHatch(s,t){
    const g=picture,hit=t-s.open,art=eggshell(),x=152,y=101;
    const phase=Math.min(t,2560),charge=progress(phase,1160,2550);
    g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);
    glow(g,x,y-10,81,'255,211,111',hit<0?.21+charge*.46:.45);
    for(let i=0;i<29;i++){
      const age=((hit<0?phase:t)/2200+i*.618)%1;
      const px=21+(i*67)%262+4*Math.cos(age*5+i),py=139-age*107;
      g.save();g.globalAlpha=Math.sin(Math.PI*age);
      glint(g,px,py,i%5===0?2:1,cometColors[i%3][2]);g.restore();
    }
    if(hit<0){
      const tilt=-.235*kick(phase,70,300)+.091*kick(phase,300,445)+.29*kick(phase,466,710)-.1*kick(phase,710,850);
      const quiver=kick(phase,1910,2510)*Math.sin(phase/23)*.038;
      g.save();g.translate(x,y+37);g.rotate(tilt+quiver);g.translate(-32,-77);
      g.drawImage(art.whole,0,0);
      const extent=.31*progress(phase,805,977)+.30*progress(phase,1470,1740)+.39*progress(phase,2220,2540);
      crack(g,extent,charge);
      if(charge>0){
        glow(g,33,36,25,'255,217,100',charge*.42);
        if(charge>.88){
          g.save();g.globalAlpha=progress(charge,.88,1)*.73;
          for(const [a,b] of [[33,4],[6,53],[55,41],[33,76],[9,34]]){
            const dx=a-32,dy=b-40;
            g.beginPath();g.moveTo(a-2,b);g.lineTo(a+dx*.9,b+dy*.68);
            g.lineTo(a+2,b+1);g.fillStyle='#ffeaaa';g.fill();
            glint(g,a,b,2,'#fff8d2');
          }
          g.restore();
        }
        glint(g,33,36,Math.round(2+charge*4),'#fffce0');
      }
      g.restore();
      paintInflow(s,t,{dx:x+1-lockLeft,dy:y-4-lockTop});
      return;
    }
    if(s.inflow){s.inflow.layer.remove();s.inflow=null;}
    const fly=progress(hit,0,620),drift=1-(1-fly)**2;
    const burst=progress(hit,0,870);
    if(burst<1){
      g.save();g.globalAlpha=1-burst;
      for(let i=0;i<19;i++){
        const a=i*tau/19+.18,r=(66+i*31%76)*Math.sqrt(burst);
        linePixels(g,x+Math.cos(a)*r*.52,y+Math.sin(a)*r*.53,x+Math.cos(a)*r,y+Math.sin(a)*r,cometColors[i%3][1]);
      }
      g.restore();
    }
    for(const side of [-1,1]){
      const bounce=kick(hit,620,810);
      const px=x+side*(drift*81+4*bounce),py=y-46*4*fly*(1-fly)+18*drift-6*bounce;
      g.save();g.translate(Math.round(px),Math.round(py));g.rotate(side*(1.2*drift+.19*bounce));
      g.drawImage(art.pieces[side<0?0:1],-32,-40);g.restore();
    }
    for(let i=0;i<26;i++){
      const k=progress(hit,0,720+(i*97)%470);if(k===1)continue;
      const px=x+(i%2?1:-1)*(24+(i*13)%97)*k,py=y-(50+i*19%66)*4*k*(1-k)+56*k;
      g.save();g.translate(Math.round(px),Math.round(py));g.rotate(k*(5+i%6));
      g.globalAlpha=1-progress(k,.7,1);
      diamond(g,0,0,i%4?2:3,'#9e7150');diamond(g,0,-1,i%4?1:2,i%3?'#ffecba':'#87d4af');g.restore();
    }
    if(t<s.reveal)return;
    if(!s.revealed)showHatch(s);
    const jump=progress(hit,65,735),spring=kick(hit,735,990);
    const {sprite,left,top,w,h}=s.portrait;
    const zoom=(.25+.75*(1-(1-progress(hit,65,310))**3))*Math.min(100/w,80/h);
    const dw=Math.round(w*zoom),dh=Math.round(h*zoom);
    const floor=137-4*jump*(1-jump)*32-8*spring-2*Math.sin(Math.max(0,hit-990)/380);
    const bottom=Math.round(floor),cy=bottom-dh/2;
    glow(g,x,cy,62,'132,244,208',.46);
    for(let i=0;i<14;i++){
      const angle=i*tau/14+hit*.00036,rx=58+5*Math.sin(i*7+hit*.005);
      glint(g,x+Math.cos(angle)*rx,88+Math.sin(angle)*49,2+1.5*Math.cos(i*4+hit*.005),cometColors[i%3][2]);
    }
    // Only the opaque game sprite is drawn over the glow.
    g.drawImage(sprite,left,top,w,h,x-Math.floor(dw/2),bottom-dh,dw,dh);
  }
