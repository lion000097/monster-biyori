#!/usr/bin/env python3
"""Add rectangular scenery clearing to the 1.26.60 browser source."""
from pathlib import Path
import sys

src, dst = map(Path, sys.argv[1:3])
s = src.read_text(encoding='utf-8')

def replace(old, new):
    global s
    n = s.count(old)
    if n != 1:
        raise ValueError(f'expected one anchor, got {n}: {old[:130]!r}')
    s = s.replace(old, new, 1)

def block(start, end, new):
    i = s.index(start)
    j = s.index(end, i)
    replace(s[i:j], new)

replace("function drawTerrainRow12527(){", """function activeTerrainMode12661(){
 return clearMode?'clear':terrainMode;
}
function sceneryClearPlan12661(start,end){
 const x=Math.max(MIN_X,Math.min(start.x,end.x)),y=Math.max(MIN_Y,Math.min(start.y,end.y));
 const w=Math.max(0,Math.min(W-1,Math.max(start.x,end.x))-x+1);
 const h=Math.max(0,Math.min(H-1,Math.max(start.y,end.y))-y+1);
 const cells=[];let gold=0,trees=0,stones=0;
 for(let v=y;v<y+h;v++)for(let u=x;u<x+w;u++){
  const kind=sceneryAt(u,v);
  if(!kind||!unlocked(u,v)||getBuildingAt(u,v)||bridgeAt(u,v)||isPath(u,v)||isPond(u,v))continue;
  cells.push({x:u,y:v,key:keyXY(u,v),kind});
  gold+=CLEAR_COST[kind];
  if(kind==='tree')trees++;else stones++;
 }
 const error=!cells.length?'撤去できる木や石がないよ':gold>state.coins?'お金が足りません':'';
 return {x,y,w,h,cells,gold,trees,stones,error};
}
function drawSceneryClear12661(stroke,status){
 const p=sceneryClearPlan12661(stroke.start,stroke.end);
 const strokeColor=p.error?'#ffa18d':'#fff7cb';
 ctx.save();
 for(const cell of p.cells){
  drawGroundLoop(cell,1,1);
  ctx.fillStyle=p.error?'#f76e5867':'#fff7c384';ctx.fill();
 }
 if(p.w&&p.h){drawGroundLoop(p,p.w,p.h);ctx.lineWidth=2;ctx.strokeStyle=strokeColor;ctx.stroke();}
 ctx.restore();
 const text='木 '+p.trees+'本・石 '+p.stones+'個 ／ '+p.gold+'G　'+(p.error||'離すと確定');
 status.hidden=false;status.toggleAttribute('data-error',!!p.error);
 if(status.textContent!==text)status.textContent=text;
 return true;
}
function drawTerrainRow12527(){""")
replace(" if(!terrainMode||s?.mode!==terrainMode||s.cancelled){", """ if(s?.mode==='clear'&&clearMode&&!s.cancelled)return drawSceneryClear12661(s,status);
 if(!terrainMode||s?.mode!==terrainMode||s.cancelled){""")
replace(" if(!terrainMode||!terrainLabels12527[terrainMode]||(e.button!==0&&e.pointerType==='mouse'))return;", """ const mode=activeTerrainMode12661();
 if(!mode||(mode!=='clear'&&!terrainLabels12527[mode])||(e.button!==0&&e.pointerType==='mouse'))return;""")
replace(" terrainDragging=true;terrainPointer=e.pointerId;terrainStroke12527={start:tile,end:tile,mode:terrainMode,cancelled:false};",
""" if(mode==='clear')stopWalkCamera();
 terrainDragging=true;terrainPointer=e.pointerId;terrainStroke12527={start:tile,end:tile,mode,cancelled:false};""")
replace(""" if(e.type==='pointerup'&&!stroke.cancelled&&terrainMode===stroke.mode&&insideTerrainCanvas12527(e)){
  if(stroke.mode==='plankBridge'){""",
""" if(e.type==='pointerup'&&!stroke.cancelled&&activeTerrainMode12661()===stroke.mode&&insideTerrainCanvas12527(e)){
  if(stroke.mode==='clear')commitSceneryClear12661(stroke.start,canvasCell(e));
  else if(stroke.mode==='plankBridge'){""")
block("clearScenery=function(x,y){","\ndocument.addEventListener('click',e=>{const b=e.target.closest('[data-v16-action]')", """function commitSceneryClear12661(start,end){
 const single=start.x===end.x&&start.y===end.y;
 if(single&&!unlocked(start.x,start.y))return toast('先に区画を解放してね','error');
 const p=sceneryClearPlan12661(start,end);
 if(p.error)return toast(p.error,'error');
 if(single&&!confirm((p.trees?'🌲 木を伐採':'🪨 石を取り除く')+'：'+p.gold+'Gを支払う？'))return;
 const xp=state.villageXp,coins=state.coins,expense=state.economy.expense,savedAt=state.savedAt,cleared=state.clearedScenery;
 state.coins-=p.gold;bookExpense(p.gold);state.clearedScenery=[...cleared,...p.cells.map(t=>t.key)];villageAdd(3*p.cells.length);
 if(!save(true)){
  state.coins=coins;state.economy.expense=expense;state.villageXp=xp;state.savedAt=savedAt;state.clearedScenery=cleared;
  return toast('保存できなかったため、整地しませんでした','error');
 }
 const tiles=p.cells.map(({x,y,kind})=>({...undoSurface1258(x,y),kind}));
 const label=single?(p.trees?'木の伐採':'石の撤去'):'整地（'+tiles.length+'マス）';
 rememberUndo1258({clearTiles:tiles,treeLevel:state.villageLv,xp:state.villageXp-xp,gold:p.gold,label});
 message('🪓 木 '+p.trees+'本・石 '+p.stones+'個を'+p.gold+'Gで撤去したよ！','success');
 return true;
}
clearScenery=function(x,y){
 const point={x,y};
 if(commitSceneryClear12661(point,point))renderUI(true);
};
""")
replace("🪓 整地モード：撤去したい木や石を選んでね（木35G・石20G）",
        "🪓 整地モード：クリックで1マス、ドラッグで範囲を整地（木35G・石20G）")
replace('道・タイル・池は1マスずつ、またはドラッグで1列。地図の「× 解除」を押すまで、続けて編集できるよ。',
        '道・タイル・池は1マスずつ、またはドラッグで1列。整地はドラッグで囲った範囲の木と石をまとめて撤去できるよ。地図の「× 解除」を押すまで、続けて編集できるよ。')
replace('title="木35G、石20Gで撤去"', 'title="クリックで1マス、ドラッグで範囲を撤去（木35G・石20G）"')
replace(" if(e.clearTile)return undoClear12658(e);"," if(e.clearTiles)return undoClear12658(e);")
replace("e.terrain||e.clearTile||e.bridge||e.plankRow","e.terrain||e.clearTiles||e.bridge||e.plankRow")
replace("""  const {x,y,key}=e.clearTile;
  const current=undoSurface1258(x,y);
  if(current.b||current.bridge||isPath(x,y)||isPond(x,y))
    return undoError1258('その場所は使われているため、今は元に戻せないよ');
  if(!unlocked(x,y)||!sameUndoSurface1258(e.clearTile,current,false)||!state.clearedScenery.includes(key))
    return undoError1258('地形が変わったため、整地を元に戻せません',true);
  if(occupiedUndo1258(x,y))
    return undoError1258('仲間が離れてから、もう一度試してね');""",
"""  const tiles=e.clearTiles,keys=new Set(tiles.map(t=>t.key));
  for(const tile of tiles){
    const {x,y,key}=tile,current=undoSurface1258(x,y);
    if(current.b||current.bridge||isPath(x,y)||isPond(x,y))
      return undoError1258('その場所は使われているため、今は元に戻せないよ');
    if(!unlocked(x,y)||!sameUndoSurface1258(tile,current,false)||!state.clearedScenery.includes(key))
      return undoError1258('地形が変わったため、整地を元に戻せません',true);
    if(occupiedUndo1258(x,y))
      return undoError1258('仲間が離れてから、もう一度試してね');
  }""")
replace("""  state.clearedScenery=state.clearedScenery.filter(k=>k!==key);
  if(sceneryAt(x,y)!==e.kind){""",
"""  state.clearedScenery=state.clearedScenery.filter(k=>!keys.has(k));
  if(tiles.some(({x,y,kind})=>sceneryAt(x,y)!==kind)){""")
replace("    if(!a.path?.some(([u,v])=>Math.round(u)===x&&Math.round(v)===y))continue;",
        "    if(!a.path?.some(([u,v])=>keys.has(keyXY(Math.round(u),Math.round(v)))))continue;")

dst.write_text(s,encoding='utf-8')
