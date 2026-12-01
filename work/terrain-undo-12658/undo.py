from pathlib import Path
import sys,re
H=Path(__file__).resolve().parent
src,dst=map(Path,sys.argv[1:3])
s=src.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)

edit('<button id="mapTerrainCancel12657"', '''<div class="terrain-actions12658">
 <button id="mapTerrainUndo12658" type="button" data-v16-action="terrainUndo" aria-label="直前の地形編集を元に戻す" hidden>↶ 元に戻す</button>
 <button id="mapTerrainCancel12657"''')
edit('地形の編集を解除">× 解除</button>\n</section>', '地形の編集を解除">× 解除</button>\n </div>\n</section>')
edit('</style>\n</head>', '''#mapTerrainMode12657 button[hidden]{display:none!important}
#mapTerrainMode12657 .terrain-actions12658{display:flex;gap:4px;align-items:center;flex:none}
#mapTerrainMode12657 .terrain-actions12658 button{padding-inline:8px;font-size:12px;font-weight:700}
#mapTerrainMode12657 #mapTerrainUndo12658{color:#26523e;border-color:#a6c4ac}
#mapTerrainMode12657 #mapTerrainUndo12658:disabled{opacity:.55}
</style>
</head>''')
edit("}else if(a==='terrainOff'){stopTerrainEditing();", """}else if(a==='terrainUndo'){
 if(terrainUndoEntry12658(mapUndo1258))undoMapEdit1258();
}else if(a==='terrainOff'){stopTerrainEditing();""")
edit(" if(discard)mapUndo1258=null;"," if(discard)consumeMapUndo12658();")
edit('mapUndo1258={...entry,owner:state};', '''const prior=mapUndo1258?.owner===state&&terrainUndoEntry12658(entry)&&terrainUndoEntry12658(mapUndo1258)
   ? {...mapUndo1258,previous:null}:null;
 mapUndo1258={...entry,owner:state,previous:prior};''')
edit("if(!e||e.owner!==state||terrainDragging)return false;\n if(e.plankRow){","if(!e||e.owner!==state||terrainDragging)return false;\n if(e.clearTile)return undoClear12658(e);\n if(e.plankRow){")
assert s.count('if(undo){mapUndo1258=null;renderUndo1258();}')==2
s=s.replace('if(undo){mapUndo1258=null;renderUndo1258();}','if(undo){consumeMapUndo12658();renderUndo1258();}')
# Restoring a removal must retain identity for the preceding placement inverse.
edit("   const ok=commitBridge(plan,true);if(ok)renderUI(true);return ok;",
     "   if(e.removed)plan.b=b;\n   const ok=commitBridge(plan,true);if(ok)renderUI(true);return ok;")
edit(" mapUndo1258=null;\n if(e.b)repairMovePaths212"," consumeMapUndo12658();\n if(e.b)repairMovePaths212")
edit("直前の編集を1回だけ戻せます","直前の編集を戻せます。地形は2操作まで")
edit("undoButton1258.setAttribute('aria-label',entry?undoButton1258.title:'道・装飾の編集を元に戻す');","undoButton1258.setAttribute('aria-label',entry?undoButton1258.title:'道・装飾の編集を元に戻す');\n renderMapTerrainMode12657();")
edit("""state.coins-=cost;bookExpense(cost);state.clearedScenery.push(x+','+y);villageAdd(3);message((type==='tree'?'🌲 木':'🪨 石')+'を'+cost+'Gで撤去したよ！','success');save(true);renderUI(true)}""", """const xp=state.villageXp,coins=state.coins,expense=state.economy.expense,savedAt=state.savedAt,cleared=state.clearedScenery;
 state.coins-=cost;bookExpense(cost);state.clearedScenery=[...cleared,keyXY(x,y)];villageAdd(3);
 if(!save(true)){state.coins=coins;state.economy.expense=expense;state.villageXp=xp;state.savedAt=savedAt;state.clearedScenery=cleared;
  return toast('保存できなかったため、整地しませんでした','error');}
 rememberUndo1258({clearTile:undoSurface1258(x,y),kind:type,treeLevel:state.villageLv,
   xp:state.villageXp-xp,gold:cost,label:type==='tree'?'木の伐採':'石の撤去'});
 message((type==='tree'?'🌲 木':'🪨 石')+'を'+cost+'Gで撤去したよ！','success');renderUI(true)}""")
edit("""  const label=terrainModeLabel12657[mode]||bridgeNames[mode];
  bar.hidden=!label;
  if(!label)return;
  bar.toggleAttribute('data-removal',['roadErase','pondErase','bridgeErase','clear'].includes(mode));
  const text=label+'モード中'+(mode==='clear'?'（木35G・石20G）':'');""", """  const label=terrainModeLabel12657[mode]||bridgeNames[mode];
  const undo=$('mapTerrainUndo12658'),cancel=$('mapTerrainCancel12657');
  const entry=mapUndo1258?.owner===state&&terrainUndoEntry12658(mapUndo1258)?mapUndo1258:null;
  bar.hidden=!label&&!entry;
  cancel.hidden=!label;
  undo.hidden=!label&&!entry;
  undo.disabled=!entry||terrainDragging;
  const count=entry?1+Number(!!entry.previous):0;
  const caption='↶ 元に戻す'+(count?'（'+count+'）':'');
  if(undo.textContent!==caption)undo.textContent=caption;
  undo.title=entry?entry.label+'を無料で元に戻す':'戻せる地形の編集がまだないよ';
  if(bar.hidden)return;
  bar.toggleAttribute('data-removal',['roadErase','pondErase','bridgeErase','clear'].includes(mode));
  const text=label?label+'モード中'+(mode==='clear'?'（木35G・石20G）':''):'地形の編集';""")
edit('claimSave12556();\nconst didLoad=', (H/'undo.js').read_text()+'\nclaimSave12556();\nconst didLoad=')
dst.write_text(s)
