    if(type==='nightHide'){
      // The two rear views have a solid wall between the lamp and the camera.
      const box=[[37,94,7,4],null,null,[88,93,6,4]][face];
      if(!box){windowMasks.set(key,null);return null;}
      const [x,y,w,h]=box,day=art.getContext('2d').getImageData(x,y,w,h).data;
      const target=new Uint8ClampedArray(day.length);
      for(let i=0;i<day.length;i+=4){
        const r=day[i],g=day[i+1],b=day[i+2];
        // Separate the yellow glass from the brown lattice within this lamp.
        if(!day[i+3]||r<120||g+30<r||g<b+20)continue;
        const hot=g>235;
        target[i]=hot?255:Math.min(255,r+35);
        target[i+1]=hot?247:Math.min(228,g+23);
        target[i+2]=hot?194:Math.max(72,b);
        target[i+3]=255;
      }
      const glow={x,y,w,h,day,target};windowMasks.set(key,glow);return glow;
    }
