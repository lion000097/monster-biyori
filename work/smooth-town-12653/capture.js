function capture(g) {
  if (!queued.length) return 0;
  const items = queued.splice(0,queued.length);
  let minX=g.canvas.width,minY=g.canvas.height,maxX=0,maxY=0,area=0;
  for(const item of items){
    minX=Math.min(minX,item.left);minY=Math.min(minY,item.top);
    maxX=Math.max(maxX,item.right);maxY=Math.max(maxY,item.bottom);
    area+=(item.right-item.left)*(item.bottom-item.top);
  }
  const span=maxX-minX,height=maxY-minY;
  // Near-by lamps can read the exact same scene pixels with one canvas readback.
  // For scattered lamps, avoid copying a large blank area instead.
  const shared=items.length>1&&span*height<=area*3
    ?g.getImageData(minX,minY,span,height).data:null;
  for (let i=0;i<items.length;i++) {
    const {glow,x,y,left,top,right,bottom,scaleX,scaleY}=items[i];
    const w=right-left,h=bottom-top;
    let buffer=buffers[i];
    if (!buffer || buffer.w!==w || buffer.h!==h) {
      const layer=pixelSprite(w,h,()=>{}),brush=layer.getContext('2d');
      buffer=buffers[i]={w,h,layer,brush,pixels:brush.createImageData(w,h),columns:new Int32Array(w)};
    }
    buffer.x=left;buffer.y=top;
    const scene=shared||g.getImageData(left,top,w,h).data,rgba=buffer.pixels.data;
    const stride=shared?span:w,offset=shared?(top-minY)*span+left-minX:0;
    const day=glow.day,target=glow.target,cols=buffer.columns;
    for(let col=0;col<w;col++){
      const sx=Math.floor((left+col+.5-x)/scaleX);
      cols[col]=sx>=0&&sx<glow.w?sx*4:-1;
    }
    for(let row=0;row<h;row++){
      const sy=Math.floor((top+row+.5-y)/scaleY),targetRow=sy*glow.w*4;
      const j0=row*w*4,p0=(offset+row*stride)*4;
      if(sy<0||sy>=glow.h){rgba.fill(0,j0,j0+w*4);continue;}
      for(let col=0,j=j0,p=p0;col<w;col++,j+=4,p+=4){
        const c=cols[col],k=targetRow+c;
        if(c<0||!target[k+3]||scene[p]!==day[k]||scene[p+1]!==day[k+1]||scene[p+2]!==day[k+2]){
          rgba[j+3]=0;continue;
        }
        rgba[j]=target[k];rgba[j+1]=target[k+1];rgba[j+2]=target[k+2];rgba[j+3]=255;
      }
    }
    buffer.brush.putImageData(buffer.pixels,0,0);
  }
  return items.length;
}
