// Source-relative paint for neighbouring regions with a shared native pigment.
const limit=(x,l,h)=>Math.max(l,Math.min(h,x));
function oval(u,v,cx,cy,rx,ry) {
  const d=((u-cx)/rx)**2+((v-cy)/ry)**2;
  return limit((1-d)*4,0,1);
}
module.exports=function localPlanes(k,u,v,back,source,value,paint) {
  const [r,g,b]=source;
  if(k===2 && b-r>31 && g>r && value>.38){
    const left=oval(u,v,.34,.46,.26,.23),bottom=oval(u,v,back?.57:.43,.75,.34,.20);
    const delta=(Math.round(left*2)*.022-Math.round(bottom*3)*.026);
    paint('amethyst','water',-.055+delta,.82);
  }
  if(k===6&&v>.55&&value>.49&&b>=r-8){
    const overlap=oval(u,v,.35,.76,.47,.19);
    if(overlap)paint('plum','fur',-.12,.48*overlap);
  }
  if(k===27&&value<.63&&r>b*1.5){paint('navy','plume',-.014,.55);}
  if(k===41&&r>g+19){
    const nut=oval(u,v,.18,back?.64:.67,.13,.16);if(nut)paint('amber','wood',.01,.92*nut);
  }
  if(k===47&&r>g+8&&g>b+42){
    const chamber=oval(u,v,.40,.35,.19,.25);
    if(chamber)paint('honey','ore',.075,.94*chamber);
  }
  if(k===53&&g>r+10&&b>r+4){
    const ball=oval(u,v,back?.86:.843,back?.45:.51,back?.09:.145,.153);
    if(ball)paint(value>.59?'mint':'teal','glass',.022,.98*ball);
  }
  if(k===75&&value>.39&&b>=r-6){
    if(value<.76)paint('plum','fur',-.09,.31);
    if(value>.88)paint('blush','fur',-.024,.65);
  }
  if(k===114&&v<.43&&value>.58){
    const petals=oval(u,v,.49,.21,.31,.24);
    if(petals)paint('rose','petal',-.052,.56*petals);
  }
  if(k===121 &&v>.44&&value>.38){
    if(value<.79)paint('chestnut','fur',-.075,.43);
    if(value>.89)paint('ivory','fur',-.024,.65);
  }
  if(k===124&&v>.22&&value>.41 && value<.83){
    const shade=oval(u,v,.43,.72,.44,.26);if(shade)paint('pine','fur',-.07,.70*shade);
  }
};
