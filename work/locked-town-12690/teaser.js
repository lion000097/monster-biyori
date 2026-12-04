// A flattened silhouette only. The map simulation keeps its original boundaries.
function drawLockedTown90(ctx,zoom,left,top,right,bottom){
 if(right<880||bottom< -1190||left>3900||top>440)return;
 let plane=drawLockedTown90.art;
 if(!plane){
  plane=drawLockedTown90.art=new Image();
  plane.src='FLAT_ART';
 }
 if(!plane.naturalWidth)return;
 ctx.save();ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='medium';ctx.drawImage(plane,880,-1190);
 let v=projectGround(28,-53);
 ctx.translate(v.x,v.y);ctx.scale(1/zoom,1/zoom);
 let f=Math.min(1.15,Math.max(.72,zoom*3.2));ctx.scale(f,f);
 const box=(x,y,w,h,r,fill,stroke,l)=>{ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=l;ctx.stroke()}};
 ctx.shadowColor='#11233da8';ctx.shadowBlur=11;ctx.shadowOffsetY=5;
 box(-138,-38,276,93,14,'#17293ef5','#e4bc72',3);ctx.shadowColor='transparent';
 box(-132,-32,264,81,10,null,'#947845',1);
 ctx.beginPath();ctx.arc(0,-42,34,0,Math.PI*2);ctx.fillStyle='#18293f';ctx.fill();ctx.strokeStyle='#e4bc72';ctx.lineWidth=2.5;ctx.stroke();
 ctx.beginPath();ctx.arc(0,-47,10,Math.PI,2*Math.PI);ctx.lineTo(10,-39);ctx.moveTo(-10,-47);ctx.lineTo(-10,-39);ctx.lineWidth=5;ctx.strokeStyle='#ffdf92';ctx.stroke();
 box(-16,-44,32,22,4,'#ffda82');box(-2.5,-38,5,11,2,'#493625');
 ctx.textAlign='center';ctx.fillStyle='#f1d396';ctx.font='bold 15px sans-serif';ctx.fillText('妖 怪 宿 場 町',0,9);
 ctx.fillStyle='#fff4d7';ctx.font='bold 25px sans-serif';ctx.fillText('DLCお楽しみに',0,40);
 for(let u of [-1,1]){ctx.fillStyle='#e3bd75';ctx.fillRect(u*81-19,2,38,1.6);ctx.save();ctx.translate(u*106,3);ctx.rotate(.785);ctx.fillRect(-3,-3,6,6);ctx.restore()}
 ctx.restore()
}
