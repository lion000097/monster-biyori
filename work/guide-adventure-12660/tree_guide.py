from pathlib import Path
import sys
def patch_tree(s):
 def once(old,new):
     nonlocal s
     assert s.count(old)==1,old
     s=s.replace(old,new)
 once("drawGuideMarker();ctx.restore();positionBuildingMenu();","drawGuideMarker(now);ctx.restore();positionBuildingMenu();")
 once("hint:'金色の印が目印だよ。木を選んで成長条件を見てみよう。'","hint:state.villageLv<5?'金色に光っている小さな木が世界樹だよ。選ぶと成長条件を見られるよ。':'金色の印が目印だよ。木を選んで成長条件を見てみよう。'")
 once("""function drawGuideMarker() {
  if(!guideMarker)return;
  const {tile,building,type}=guideMarker;""","""function drawGuideSapling12660(tree,now) {
  // The tier-one art is 62 px tall, centered in the 384 px frame and rooted at y=294.
  // Keep chrome sized in CSS pixels so the label stays readable on a phone.
  const r=plotImageRect(tree),x=r.x+r.w*.5,y=r.y+r.h*(263/384);
  const css=(VW*T)/(canvas.clientWidth||VW*T)/zoom;
  const ry=r.h*(31/384)/css+8,rx=Math.max(33,r.w*(22/384)/css+13);
  const wave=guideReducedMotion82.matches?.5:(1+Math.sin(now*Math.PI/1100))/2;
  ctx.save();ctx.translate(x,y);ctx.scale(css,css);
  const halo=ctx.createRadialGradient(0,0,6,0,0,1.54*Math.max(rx,ry));
  halo.addColorStop(0,'rgba(255,238,165,.04)');
  halo.addColorStop(.48,'rgba(255,213,86,.13)');
  halo.addColorStop(.7,'rgba(255,217,97,.34)');
  halo.addColorStop(1,'rgba(255,219,113,0)');
  ctx.fillStyle=halo;ctx.fillRect(-rx*1.7,-ry*1.7,rx*3.4,ry*3.4);
  const pulse=4+wave*6;
  ctx.beginPath();ctx.ellipse(0,0,rx+pulse,ry+pulse*.72,0,0,2*Math.PI);
  ctx.strokeStyle='rgba(255,224,125,'+(.52-wave*.18)+')';ctx.lineWidth=2;ctx.stroke();
  ctx.beginPath();ctx.ellipse(0,0,rx,ry,0,0,2*Math.PI);
  ctx.strokeStyle='#714b23';ctx.lineWidth=5;ctx.stroke();
  ctx.strokeStyle='#fff195';ctx.lineWidth=2.6;ctx.stroke();
  const arrowY=-ry-1,badgeY=arrowY-38;
  ctx.beginPath();ctx.moveTo(-9,arrowY-12);ctx.lineTo(9,arrowY-12);ctx.lineTo(0,arrowY);ctx.closePath();
  ctx.strokeStyle='#674524';ctx.lineWidth=3;ctx.stroke();ctx.fillStyle='#ffeb93';ctx.fill();
  ctx.beginPath();ctx.roundRect(-42,badgeY,84,27,13);
  ctx.fillStyle='#513b25';ctx.fill();ctx.lineWidth=2;ctx.strokeStyle='#ffe696';ctx.stroke();
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff7ca';
  ctx.font='bold 15px system-ui,sans-serif';ctx.fillText('世界樹',0,badgeY+14);
  ctx.restore();
}
function drawGuideMarker(now) {
  if(!guideMarker)return;
  const {tile,building,type}=guideMarker;
  if(building?.type==='worldtree'&&state.starterGuide==='findTree'&&state.villageLv<5){
    drawGuideSapling12660(building,now);return;
  }""")
 return s
