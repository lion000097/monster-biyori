// The original paving is visible until the player lays a road. Only the strip
// of gravel below the foot of each wall or stair can uncover a ground tile.
const theaterFootRows = THEATER_FOOT_ROWS;
const theaterGroundCells = [];
const theaterPavedViews = new WeakMap();
function pavedTheater(site, facing, original) {
  const face=validFacing(facing),width=face%2?4:6,height=10-width;
  let roads=0;
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    if(isPath(site.x+x,site.y+y))roads|=1<<(y*width+x);
  }
  if(!roads)return original;
  const cached=theaterPavedViews.get(site);
  if(cached&&cached.face===face&&cached.roads===roads&&cached.original===original)return cached.canvas;
  const n=original.width;
  if(!theaterGroundCells[face]){
    const cells=Array.from({length:24},()=>[]);
    for(let py=0;py<320;py++)for(let px=0;px<320;px++){
      const x=px+.5,y=py+.5;
      const back=160+Math.abs(x-height*32)/2,front=320-Math.abs(x-width*32)/2;
      if(py<=theaterFootRows[face][px]||y<back-3||y>=front+3)continue;
      const dx=(x-height*32)/64,dy=(y-160)/32;
      const col=Math.max(0,Math.min(width-1,Math.floor(dy+dx)));
      const row=Math.max(0,Math.min(height-1,Math.floor(dy-dx)));
      cells[width*row+col].push(py*320+px);
    }
    theaterGroundCells[face]=cells;
  }
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=n;
  const g=canvas.getContext('2d');g.drawImage(original,0,0);
  const pixels=g.getImageData(0,0,n,n);
  for(const [tile,points] of theaterGroundCells[face].entries()){
    if(!(roads&(1<<tile)))continue;
    for(const point of points)pixels.data[4*point+3]=0;
  }
  g.putImageData(pixels,0,0);
  theaterPavedViews.set(site,{original,face,roads,canvas});
  return canvas;
}
