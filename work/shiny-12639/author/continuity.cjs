// Where the native animation reuses a neighbourhood, reuse the approved paint
// for it as well. This keeps a rocking prop, eye or settled foot from flashing.
module.exports=function stabilize(source,painted,side) {
 const raw=new Uint32Array(source.buffer,source.byteOffset,source.length/4);
 const art=new Uint32Array(painted.buffer,painted.byteOffset,painted.length/4);
 const area=side*side;
 function same(a,b,x,y,dx,dy,radius) {
   if(x<radius||x>=side-radius||y<radius||y>=side-radius||x+dx<radius||x+dx>=side-radius||y+dy<radius||y+dy>=side-radius)return false;
   for(let v=-radius;v<=radius;v++)for(let u=-radius;u<=radius;u++)if(raw[a+v*side+u]!==raw[b+v*side+u])return false;
   return true;
 }
 const steps=[[0,-1],[0,1],[-1,0],[1,0],[-1,-1],[1,-1],[-1,1],[1,1],[0,-2],[0,2],[-2,0],[2,0]];
 for(let facing=0;facing<4;facing++) {
  const first=(1+facing*3)*area;
  for(let phase=1;phase<3;phase++)for(let y=1;y<side-1;y++)for(let x=1;x<side-1;x++) {
   const p=y*side+x,here=first+phase*area+p;if(!raw[here])continue;
   let inherited=false;
   for(let f=0;f<phase;f++){
    const before=first+f*area+p;
    if(same(here,before,x,y,0,0,1)){art[here]=art[before];inherited=true;break;}
   }
   if(inherited)continue;
   // A translated five-pixel patch with a real colour boundary tracks the
   // same material on a lifted foot or moving wing better than its screen x/y.
   if(raw[here]===raw[here-1]&&raw[here]===raw[here+1]&&raw[here]===raw[here-side]&&raw[here]===raw[here+side])continue;
   for(const [dx,dy] of steps) {
    const before=first+p+dx+dy*side;
    if(same(here,before,x,y,dx,dy,2)){art[here]=art[before];break;}
   }
  }
 }
};
