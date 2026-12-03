  // The first two numbers lie on the visible viewport perimeter, including its four corners.
  // Last number sets the handedness and curvature of the sweep towards the lock.
  const edgePorts=[
    [0,.24,.29],[1,.70,-.31],[.32,0,-.28],[.72,1,.27],
    [0,.79,-.26],[1,.18,.31],[.77,0,.27],[.23,1,-.27],
    [0,0,.24],[1,1,.25],[1,0,-.24],[0,1,-.25]
  ];
  const cometColors=[
    ['#b97638','#f5bc65','#fff0ba','255,193,99'],
    ['#387d87','#85d5c2','#e2ffe8','136,239,217'],
    ['#88648e','#d6abdf','#fbebff','217,170,246']
  ];
  function createInflow(){
    const layer=document.createElement('div'),canvas=document.createElement('canvas');
    layer.className='rare-inflow';layer.setAttribute('aria-hidden','true');
    layer.append(canvas);document.body.append(layer);
    return {layer,canvas,g:canvas.getContext('2d')};
  }

  // A four-point lozenge retains a gold edge against the light management panels.
  function enamelStar(g,x,y,r,colors){
    const [outline,metal,pearl,rgb]=colors;
    glow(g,x,y,r*2.7,rgb,.53);
    g.save();g.translate(Math.round(x),Math.round(y));
    g.beginPath();g.moveTo(0,-r*1.25);g.lineTo(r*.25,-r*.24);g.lineTo(r,0);
    g.lineTo(r*.25,r*.25);g.lineTo(0,r*1.25);g.lineTo(-r*.24,r*.25);
    g.lineTo(-r,0);g.lineTo(-r*.25,-r*.24);g.closePath();
    g.fillStyle=metal;g.fill();g.lineWidth=.8;g.strokeStyle=outline;g.stroke();
    diamond(g,0,0,Math.max(1,Math.round(r*.27)),pearl);
    g.fillStyle=pearl;g.fillRect(0,-Math.floor(r*.77),1,Math.max(1,Math.floor(r*1.53)));g.restore();
  }

  function drawCurrent(g,x,y,ex,ey,bend,p,colors,hero){
    const dx=ex-x,dy=ey-y,dist=Math.max(1,Math.hypot(dx,dy)),nx=-dy/dist,ny=dx/dist;
    const curl=dist*bend,tail=Math.max(0,p-(hero?.31:.23));
    function at(u){
      const meander=curl*Math.sin(Math.PI*u)*(.58+.50*Math.sin(tau*u+.36));
      return [x+dx*u+nx*meander,y+dy*u+ny*meander];
    }
    const [sx,sy]=at(tail),[hx,hy]=at(p);
    const path=new Path2D(),strand=new Path2D(),other=new Path2D();
    for(let j=0;j<=24;j++){
      const f=j/24,u=tail+(p-tail)*f,[ax,ay]=at(u);
      const spread=Math.sin(Math.PI*f)*Math.min(1,(p-tail)*14);
      const offset=spread*(2.6+1.7*Math.sin(tau*u*2));
      if(j===0){path.moveTo(ax,ay);strand.moveTo(ax,ay);other.moveTo(ax,ay);}
      else{path.lineTo(ax,ay);strand.lineTo(ax+nx*offset,ay+ny*offset);other.lineTo(ax-nx*offset,ay-ny*offset);}
    }
    const ink=g.createLinearGradient(sx,sy,hx,hy),[outline,metal,pearl,rgb]=colors;
    ink.addColorStop(0,'rgba('+rgb+',0)');ink.addColorStop(.24,metal);ink.addColorStop(.83,pearl);ink.addColorStop(1,'#fffbe0');
    g.lineCap='round';g.strokeStyle='rgba('+rgb+',.19)';g.lineWidth=hero?8:5;g.stroke(path);
    g.strokeStyle=outline;g.globalAlpha*=.74;g.lineWidth=hero?2.6:1.8;g.stroke(path);
    g.globalAlpha/=.74;g.strokeStyle=ink;g.lineWidth=hero?1.8:1.2;g.stroke(path);
    if(hero){g.lineWidth=1;g.stroke(strand);g.stroke(other);}
    for(let k=1;k<8;k++){
      const u=p-k*.035;if(u<0)break;
      const [ax,ay]=at(u),off=(k%2?1:-1)*(3+k*.95)*Math.sin(k*.6+p*8);
      if(k===2||k===5)glint(g,ax+nx*off,ay+ny*off,k===2?3:2,pearl);
      else diamond(g,ax+nx*off,ay+ny*off,1,metal);
    }
    enamelStar(g,hx,hy,hero?5.6:3.7,colors);
  }

  function paintInflow(s,t,pose){
    if(!s.inflow)return;
    const hit=t-s.open;
    const hatch=s.kind==='hatch',pattern=s.kind==='pattern';
    const twoWaves=hatch||pattern;
    const onset=pattern?420:880,settled=s.open-480;
    if(twoWaves && t<onset)return;
    if(twoWaves && t>=settled){
      s.inflow.layer.remove();s.inflow=null;return;
    }
    if(hit>=480){s.inflow.layer.remove();s.inflow=null;return;}
    const {layer,canvas,g}=s.inflow;
    const viewport=layer.getBoundingClientRect(),pic=picture.canvas.getBoundingClientRect();
    if(!viewport.width||!viewport.height||!pic.width)return;
    const density=Math.max(1,pic.width/jewelWidth,viewport.width/1200,viewport.height/950);
    const w=Math.ceil(viewport.width/density),h=Math.ceil(viewport.height/density);
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    const px=pic.width/jewelWidth;
    const x=(pic.left-viewport.left+(lockLeft+pose.dx)*px)*w/viewport.width;
    const y=(pic.top-viewport.top+(lockTop+pose.dy)*px)*h/viewport.height;
    g.clearRect(0,0,w,h);
    layer.style.setProperty('--edge-factor',twoWaves?Math.min(progress(t,onset,onset+270),1-progress(t,settled-260,settled)):Math.min(1,t/180,1-progress(hit,0,400)));
    if(hit>=0){
      // A short spray follows the lid. The viewport is clear before the item name settles.
      const p=progress(hit,0,480),spread=1-(1-p)**2;
      g.save();g.globalAlpha=Math.sin(Math.PI*p)**.7;
      for(let i=0;i<(s.ur?16:11);i++){
        const a=i*2.399-1.3,reach=(31+(i*19)%87)*spread;
        const ax=x+Math.cos(a)*reach,ay=y+Math.sin(a)*reach*.77-19*spread;
        const colors=cometColors[s.ur?i%3:0];
        linePixels(g,ax-4*Math.cos(a),ay-4*Math.sin(a),ax,ay,colors[1]);
        glint(g,ax,ay,i%4===0?4:2,colors[2]);
      }
      g.restore();return;
    }
    const count=twoWaves||s.ur?12:8,waves=twoWaves||s.ur?2:1;
    for(let wave=0;wave<waves;wave++)for(let i=0;i<count;i++){
      const [fx,fy,bend]=edgePorts[i];
      const start=twoWaves?onset+wave*(pattern?880:800)+(i*31)%123:15+(i*47)%188+wave*520;
      const end=twoWaves?settled-(1-wave)*(pattern?890:820)-(i*43)%151:s.open-195-((count-1-i)*31)-(waves-1-wave)*415;
      const time=progress(t,start,end);
      if(time<=0||time>=1)continue;
      // Shift the second launch along the same side, keeping its origin exactly on that side.
      const shift=wave*(i%2?-.13:.13);
      const ax=(fx===0||fx===1?fx:fx+shift)*(w-1),ay=(fy===0||fy===1?fy:fy+shift)*(h-1);
      const colors=cometColors[hatch||s.ur?(i+wave)%3:0];
      const launch=progress(time,0,.10);
      if(time<.34){
        const factor=Math.sin(Math.PI*progress(time,0,.34));
        g.save();g.globalAlpha=factor;
        glow(g,ax,ay,26,colors[3],.69);
        arc(g,ax,ay,6+launch*6,6+launch*6,0,tau,colors[1]);
        enamelStar(g,ax,ay,6,colors);g.restore();
      }
      const move=progress(time,.055,1),p=.4*move+.6*move*move;
      g.save();g.globalAlpha=Math.min(1,time*14,(1-time)*19);
      drawCurrent(g,ax,ay,x,y,bend*(wave?-.74:1),p,colors,i%3!==1&&(twoWaves||!wave));
      g.restore();
    }
    if(twoWaves)return;
    const charge=progress(t,s.open*.41,s.open-190);
    if(charge>0){
      g.save();g.globalAlpha=charge;
      const ring=progress(t,s.open-540,s.open-200);
      if(ring>0&&ring<1){
        g.globalAlpha*=Math.sin(Math.PI*ring)*.9;
        const rad=5+(1-ring)*33;
        arc(g,x,y,rad,rad*.74,0,tau,'#ffe7a0');
        for(let i=0;i<6;i++)diamond(g,x+Math.cos(i*tau/6)*rad,y+Math.sin(i*tau/6)*rad*.74,1,'#fff4cf');
        g.globalAlpha=charge;
      }
      enamelStar(g,x,y,2+charge*4,cometColors[0]);g.restore();
    }
  }
