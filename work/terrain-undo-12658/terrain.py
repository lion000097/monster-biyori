from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
src,dst=map(Path,sys.argv[1:3])
s=src.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,(a[:130],s.count(a))
    s=s.replace(a,b,1)

edit('</head>', '<style id="terrain-mode-style12657">\n'+(HERE/'mode.css').read_text()+'</style>\n</head>')
edit('<button data-action="toggleClear" id="clearButton" title="木35G、石20Gで撤去">🪓 整地</button>', '')
edit('<div id="placementFacingDock">','''<section id="mapTerrainMode12657" aria-label="地形の編集中" hidden>
 <strong id="mapTerrainLabel12657" role="status"></strong>
 <button id="mapTerrainCancel12657" type="button" data-v16-action="terrainOff" aria-label="地形の編集を解除">× 解除</button>
</section><div id="placementFacingDock">''')
edit("if(facilityRole==='terrain'&&role!=='terrain'&&terrainMode)stopTerrainEditing();facilityRole=role;",'facilityRole=role;')
edit("  else if(placeTerrainRow12527(terrainRowPlan12527(stroke.start,canvasCell(e),stroke.mode))&&(stroke.mode==='road'||pavingPrices[stroke.mode]))stopTerrainEditing();","  else placeTerrainRow12527(terrainRowPlan12527(stroke.start,canvasCell(e),stroke.mode));")
edit(" terrainMode=null;terrainDragging=false;terrainPointer=null;terrainStroke12527=null;mapPointer=null;"," terrainMode=null;clearMode=false;terrainDragging=false;terrainPointer=null;terrainStroke12527=null;mapPointer=null;")
edit("if(a==='terrain'){stopTerrainEditing();terrainMode=id;", """if(a==='terrainClear'){
 stopTerrainEditing();buildMode=null;moveMode=null;selectedBuilding=null;selectedMonster=null;
 clearMode=true;
 toast('🪓 整地モード：撤去したい木や石を選んでね（木35G・石20G）');
 renderUI(true);
}else if(a==='terrain'){stopTerrainEditing();terrainMode=id;""")
edit("}else if(a==='terrainOff'){stopTerrainEditing();renderUI(true)}},false)", "}else if(a==='terrainOff'){stopTerrainEditing();renderUI(true);if(b.id==='mapTerrainCancel12657')canvas.focus({preventScroll:true});}},false)")
# The map has only one mode indicator, including for the older clear-mode path.
edit('if(clearMode)$(\'buildMode\').innerHTML=`<span>🪓 整地モード：木35G・石20G。撤去したい地形をクリック</span><button class="small-button secondary" data-action="toggleClear">終了 ✕</button>`;','')
edit("const _renderUI=renderUI; renderUI=function(full=false){ensureV16Data(); _renderUI(full);","const _renderUI=renderUI; renderUI=function(full=false){ensureV16Data(); _renderUI(full); renderMapTerrainMode12657();")
edit('道や池は1マスずつ、またはドラッグで1列に置けるよ。道とタイルは施設の足元にも敷けるよ。</p><div role="group"', '道・タイル・池は1マスずつ、またはドラッグで1列。地図の「× 解除」を押すまで、続けて編集できるよ。道とタイルは施設の足元にも敷けるよ。</p><div role="group"')
mark='>橋を撤去</button></div></div>${terrainMode?'
edit(mark, '>橋を撤去</button><button id="terrainClear12657" type="button" class="small-button ${clearMode?\'primary\':\'secondary\'}" data-v16-action="terrainClear" aria-pressed="${clearMode}" title="木35G、石20Gで撤去">🪓 整地</button></div></div>${(terrainMode||clearMode)?')
edit("if(key==='build'||action?.dataset.v16Action==='terrain'){","if(key==='build'||['terrain','terrainClear'].includes(action?.dataset.v16Action)){")
edit("clearMode?$('clearButton'):document.querySelector('[data-v16-action=\"terrainOff\"]');", "$('mapTerrainCancel12657');")
edit("   if(target===$('clearButton')){mobileSetPane12521('tools');return;}\n",'') if "   if(target===$('clearButton')){mobileSetPane12521('tools');return;}\n" in s else edit("  if(target===$('clearButton')){mobileSetPane12521('tools');return;}\n",'')
# Include the mode strip in mobile viewport sizing, so cancel is visible without scrolling.
edit("const editExtra=$('buildMode').offsetHeight;", "const terrainBar=$('mapTerrainMode12657');\n    const editExtra=$('buildMode').offsetHeight+(terrainBar.hidden?0:terrainBar.offsetHeight+11);")
edit("$('buildMode'),$('mobileBuildBar12646')])observer.observe(element);","$('buildMode'),$('mobileBuildBar12646'),$('mapTerrainMode12657')])observer.observe(element);")
edit("claimSave12556();\nconst didLoad=",(HERE/'mode.js').read_text()+"\nclaimSave12556();\nconst didLoad=")
dst.write_text(s)
