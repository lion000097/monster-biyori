  const groveLights=[
    ['#a77035','#ffe09a','#fff5cc','255,219,138'],
    ['#467c50','#afe186','#f5ffcf','180,240,130']
  ];
  function evolutionSound(note,scrape,open){
    const chime=(at,hz,length,vol)=>{
      note(at,hz,hz,length,vol,'sine');
      note(at,hz*2.008,hz*2,length*.51,vol*.22,'triangle');
    };
    chime(.04,392,1.44,.11);chime(.29,587.33,1.27,.075);
    for(const [at,tones] of [[.72,[392,493.88,587.33,783.99,987.77]],[1.88,[493.88,587.33,783.99,880,1174.66]]]){
      scrape(at,.73,2150,.042);
      tones.forEach((hz,i)=>chime(at+i*.195,hz,.57,.084));
    }
    // The held silhouette has no pulse or sound. A lower register starts the growth.
    for(const [i,hz] of [146.83,220,293.66,369.99,440,587.33,739.99,880].entries())
      chime(open+i*.215,hz,2.18-i*.12,.103-i*.004);
    for(const [i,hz] of [329.63,493.88,659.26,783.99,987.77,1318.51].entries())
      chime(open+1.65+i*.205,hz,1.32,.079);
    scrape(open+1.62,1.9,1900,.042);
    [196,293.66,392,493.88,587.33,783.99].forEach((hz,i)=>chime(open+3.12+i*.131,hz,2.18,.076));
    chime(open+4.01,1174.66,1.85,.062);
  }

  function groveBackdrop(){
    return pixelSprite(608,368,g=>{
      // The raid's own sanctuary, in the green and amber of the World Tree at dusk.
      g.scale(2,2);g.fillStyle='#0f2330';g.fillRect(0,0,304,184);
      g.save();g.translate(-143,17);g.scale(1.48,1.58);
      drawAdventureBackground(g,51,48,true);g.restore();
      const dusk=g.createLinearGradient(0,0,0,184);
      ['#0b1c2e','#112d3eeb','#184040ad','#153634a0','#0c2029e6'].forEach((v,i)=>dusk.addColorStop(i/4,v));
      g.fillStyle=dusk;g.fillRect(0,0,304,184);
      glow(g,152,107,116,'76,157,120',.48);
      for(let i=0;i<83;i++){
        const x=9+(i*89)%286,y=14+(i*i*3+i*23)%137;
        if(y<24&&Math.abs(x-152)<69)continue;
        g.fillStyle=i%4?'#e4ecb065':'#fff3c4bd';g.fillRect(x,y,1,1);
      }
      for(const side of [1,-1]){
        g.save();g.translate(side===1?0:304,0);g.scale(side,1);
        for(const top of [true,false]){
          g.save();if(!top){g.translate(0,184);g.scale(1,-1);}
          const stroke=(pts,c)=>{
            for(let j=1;j<pts.length;j++)linePixels(g,...pts[j-1],...pts[j],c);
          };
          stroke([[4,41],[4,13],[13,4],[55,4]],'#dfba75');
          stroke([[7,33],[7,17],[17,7],[42,7]],'#937451');
          stroke([[8,28],[14,22],[14,16],[20,10],[34,10]],'#dbb571');
          for(let j=0;j<5;j++){
            const x=19+j*8,y=18-Math.round(1.66*j);
            stroke([[x-3,y+2],[x+1,y],[x+6,y-1]],'#997d4b');
            stroke([[x,y],[x+3,y+2],[x+5,y+2],[x+4,y+1]],j%2?'#91b56d':'#c6cf83');
            stroke([[x+2,y-1],[x+3,y-4],[x+6,y-5],[x+4,y-2]],'#77a879');
          }
          diamond(g,11,11,4,'#835c34');diamond(g,11,11,3,'#ffdc8c');
          diamond(g,11,11,2,'#459472');g.fillStyle='#eaffc5';g.fillRect(10,10,1,1);
          g.restore();
        }
        for(let i=0;i<3;i++){
          const x=21+i*17,y=[53,41,29][i];
          linePixels(g,x,17-i*2,x,y,'#dcc88e70');
          for(let k=0;k<2;k++)diamond(g,x,21+k*8,1,'#d6bf74');
          glow(g,x,y,9,'255,212,116',.43);
          diamond(g,x,y,3,'#c49450');diamond(g,x,y,2,'#ffedb2');
          g.fillStyle='#fffbdc';g.fillRect(x,y-4,1,9);
        }
        g.restore();
      }
    });
  }

  // Measure distance on each side of the original alpha boundary. Interpolating these
  // fields gives a single growing contour with no second face or ghosted pair of legs.
  function groveField(bytes){
    const d=new Float32Array(192*192),n=d.length;
    const inside=i=>bytes[i*4+3]>=128;
    for(let i=0;i<n;i++){
      const v=inside(i);
      d[i]=i<192||i>=n-192||i%192===0||i%192===191?256:
        (v!==inside(i-1)||v!==inside(i+1)||
         v!==inside(i-192)||v!==inside(i+192)) ? .5 : 256;
    }
    for(const direction of [1,-1]){
      const step=192*direction;
      for(let i=direction>0?193:n-194;i>=193&&i<n-193;i+=direction){
        d[i]=Math.min(d[i],d[i-direction]+1,d[i-step]+1,
          d[i-step-direction]+1.414,d[i-step+direction]+1.414);
      }
    }
    for(let i=0;i<n;i++)if(!inside(i))d[i]=-d[i];
    return d;
  }

  // Pivot the face and antlers together above the collar. The blend ends at the
  // shoulder, keeping the feet, wings and tail fixed. The last pose is the source.
  function grovePose(s,bow){
    if(bow<=0)return s.adult;
    const dst=s.pose.data,src=s.adultData;
    for(let y=0;y<112;y++)for(let x=0;x<192;x++){
      const head=smooth(progress(x+Math.max(0,64-y)*1.67,116,148))*(1-smooth(progress(y,77,108)));
      const a=.163*bow*head,dx=x-151,dy=y-79-11*bow*head;
      const u=Math.round(151+dx*(1-a*a*.5)+dy*a),v=Math.round(79+dy*(1-a*a*.5)-dx*a);
      const i=(y*192+x)*4,k=(v*192+u)*4;
      if(v<0||u<0||u>=192){dst[i+3]=0;continue;}
      dst[i]=src[k];dst[i+1]=src[k+1];dst[i+2]=src[k+2];dst[i+3]=src[k+3];
    }
    s.bowed.getContext('2d').putImageData(s.pose,0,0);
    return s.bowed;
  }

  function prepareEvolution(s){
    s.open=3860;s.reveal=7850;s.duration=10050;
    s.back=groveBackdrop();
    const copy=kind=>pixelSprite(192,192,g=>g.drawImage(spriteMonsterHD(kind,s.first.shiny),0,0,192,192));
    s.young=copy(yuguruKind);s.adult=copy(yuguruAdultKind);
    const rgba=c=>c.getContext('2d').getImageData(0,0,192,192);
    s.bowed=pixelSprite(192,192,()=>{});
    s.pose=rgba(s.adult);s.adultData=s.pose.data.slice();
    s.from=groveField(rgba(s.young).data);s.to=groveField(rgba(grovePose(s,1)).data);
    s.outline=pixelSprite(192,192,()=>{});
    s.ink=rgba(s.outline);
  }

  function groveContour(s,growth){
    const pixels=s.ink.data;
    for(let i=0;i<s.from.length;i++){
      const d=s.from[i]+(s.to[i]-s.from[i])*growth+5.5*growth*(1-growth);
      const k=i*4;
      if(d< -1){pixels[k+3]=0;continue;}
      const rim=Math.max(0,1-d/5)**2,edge=d<1,fade=(i/36864);
      pixels[k]=edge?253:11+68*rim+fade*6;
      pixels[k+1]=edge?235:32+96*rim+fade*26;
      pixels[k+2]=edge?152:44+53*rim+fade*9;
      pixels[k+3]=255;
    }
    s.outline.getContext('2d').putImageData(s.ink,0,0);
    return s.outline;
  }

  function groveRing(g,clock,charge,bloom,growth){
    const r=19+charge*50+growth*39,h=r*.147;
    g.save();g.globalAlpha=charge*(.25+.75*bloom);
    for(let i=0;i<4;i++){
      const size=r-[0,3,9,16][i];
      arc(g,152,157,size,size*.147,0,tau,['#ffdf86','#c1f191','#ffedb99c','#95d5946e'][i]);
    }
    for(let i=0;i<20;i++){
      const a=i*tau/20+clock*.00019,x=152+r*Math.cos(a),y=157+h*Math.sin(a);
      diamond(g,x,y,i%5?1:2,i%2?'#d8ef99':'#ffefb0');
      if(i%5===0)glow(g,x,y,10,'255,222,114',.7);
    }
    g.restore();
  }

  function paintEvolution(s,t){
    const g=picture,p=(a,b)=>smooth(progress(t,a,b)),pause=s.open-720;
    paintInflow(s,t,{dx:152-lockLeft,dy:114-lockTop});
    const clock=Math.min(t,pause)+Math.max(0,t-s.open);
    const shade=p(2380,pause),growth=p(s.open,5460),lift=p(6440,7830);
    const unlock=p(5440,6980),bloom=p(950,pause)*(1-p(6240,7640));
    const size=Math.round(88+60*growth),floor=158+Math.round(6*(1-p(0,620)));
    const x=152-size/2,y=floor-Math.round(size*.93);
    g.save();g.imageSmoothingEnabled=false;g.drawImage(s.back,0,0);g.scale(2,2);
    // Gold filtering through the canopy, behind the character only.
    glow(g,152,105,97,'167,225,126',.16+.62*bloom);
    glow(g,152,140,77,'255,215,112',.09+.46*bloom);
    if(bloom>0){
      g.save();g.globalAlpha=bloom;
      for(let i=0;i<13;i++){
        const u=28+i*21+Math.sin(clock*.00084+i)*9;
        const shaft=g.createLinearGradient(0,18,0,164);
        shaft.addColorStop(0,'#fffab900');shaft.addColorStop(.6,'#fffbb01c');shaft.addColorStop(1,'#d4ff9900');
        g.fillStyle=shaft;g.beginPath();g.moveTo(u,18);g.lineTo(u+2+i%3*3,18);
        g.lineTo(152+(u-152)*.59+14,160);g.lineTo(152+(u-152)*.59-8,160);g.fill();
      }
      for(const radius of [82,86]){
        arc(g,152,109,radius,radius,3.02,6.41,'#fadd8480');
      }
      for(let i=0;i<=16;i++){
        const a=Math.PI+i*Math.PI/16,xx=152+84*Math.cos(a),yy=109+84*Math.sin(a);
        diamond(g,xx,yy,i%4?1:3,'#fbd78d');
        if(i%4===0)glint(g,xx,yy,4,'#ffface');
      }
      g.restore();
    }
    for(let i=0;i<55;i++){
      const h=(i*59+clock*(.007+i%5*.002))%140;
      const xx=14+(i*97)%276+Math.sin(i+clock*.0014)*5,yy=166-h;
      const color=groveLights[i%2];
      g.save();g.globalAlpha=Math.sin(Math.PI*h/140)*(.6+.4*Math.cos(i+clock*.004));
      if(i%4===0){glow(g,xx,yy,7,color[3],.55);glint(g,xx,yy,i%3?2:3,color[2]);}
      else diamond(g,xx,yy,i%3?0:1,color[1]);g.restore();
    }
    oval(g,152,157,Math.round(size*.39),5,'#091e2aa6');
    groveRing(g,clock,p(1000,3030),bloom,growth);
    const draw=art=>g.drawImage(art,x,y,size,size);
    if(shade<1){g.save();g.globalAlpha=p(0,430);draw(s.young);g.restore();}
    if(shade>0 && unlock<1){
      g.save();g.globalAlpha=shade;draw(groveContour(s,growth));g.restore();
    }
    if(unlock>0){
      const art=grovePose(s,1-lift);
      if(unlock>=1)draw(art);
      else {
        // Several curling strands peel up from the feet, exposing the real sprite underneath.
        const edge=u=>Math.round(y+size+8-(size+16)*unlock+3*Math.sin(clock*.006+u*.079)+1.5*Math.cos(u*.15-clock*.005));
        g.save();g.beginPath();
        for(let u=Math.floor(x)-1;u<=x+size+1;u++)g.lineTo(u,edge(u));
        g.lineTo(x+size+1,171);g.lineTo(x-1,171);g.closePath();g.clip();draw(art);g.restore();
        g.save();g.globalAlpha=Math.sin(Math.PI*unlock)**.55;
        for(let u=Math.floor(x);u<x+size;u++){
          const v=edge(u),c=groveLights[u%7<3?0:1];
          g.fillStyle=c[2];g.fillRect(u,v-1,1,1);
          if(u%7===0)glow(g,u,v,8,c[3],.51);
          if((u+Math.floor(clock/52))%19===0)glint(g,u,v,2,c[2]);
        }
        g.restore();
      }
    }
    if(bloom>0){
      for(let i=0;i<33;i++){
        const u=(clock*.00039+i*.618)%1,a=i*2.399+u*1.8,spread=(size*.54+6+i%4*4);
        const xx=152+Math.cos(a)*spread,yy=157-u*(66+growth*70);
        if(Math.abs(xx-152)<size*.4 && shade>.1)continue;
        g.save();g.globalAlpha=bloom*Math.sin(Math.PI*u);
        const col=groveLights[i%2];glow(g,xx,yy,6,col[3],.48);
        if(i%3===0)glint(g,xx,yy,3,col[2]);else diamond(g,xx,yy,1,col[1]);
        g.restore();
      }
    }
    g.restore();
    if(t>=s.reveal && name.hidden)showCaption(s);
  }
