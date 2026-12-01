from pathlib import Path
import re

def patch_compact(original,web):
    edits=[]
    def change(a,b):
        a,b=a.encode(),b.encode()
        assert original.count(a)==1,(a[:130],original.count(a))
        i=original.index(a)
        edits.append((i,i+len(a),b))
    def alias(js,**names):
        return re.sub(r'\b('+'|'.join(names)+r')\b',lambda m:names[m[0]],js)
    style=re.search(r'<style id="terrain-mode-style12657">.*?</style>',web,re.S)[0]
    bar=re.search(r'<section id="mapTerrainMode12657".*?</section>',web,re.S)[0]
    change('</head>',style+'\n</head>')
    change('<button data-action="toggleClear" id="clearButton" title="木35G、石20Gで撤去">🪓 整地</button>','')
    mark='<div id="placementFacingDock">'
    change(mark,bar+mark)
    change("if(_==='terrain'&&t!=='terrain'&&ua)stopTerrainEditing();_=t;","_=t;")
    change("""else if(placeTerrainRow12527(terrainRowPlan12527(stroke.start,canvasCell(e_$43),stroke.mode))&&(stroke.mode==='road'||k[stroke.mode]))stopTerrainEditing();""",
           """else placeTerrainRow12527(terrainRowPlan12527(stroke.start,canvasCell(e_$43),stroke.mode));""")
    change("const e=ha;ua=null;pa=false;ha=null;ma=null;ta=null;","const e=ha;ua=null;Ee=false;pa=false;ha=null;ma=null;ta=null;")
    mark="if(a==='terrain'){stopTerrainEditing();ua=id_$43;"
    change(mark,"""if(a==='terrainClear'){
    stopTerrainEditing();Re=null;Ae=null;Te=null;Ie=null;Ee=true;
    toast('🪓 整地モード：撤去したい木や石を選んでね（木35G・石20G）');renderUI(true);
  }else """+mark)
    change("}else if(a==='terrainOff'){stopTerrainEditing();renderUI(true)}},false)", """}else if(a==='terrainUndo'){
      if(terrainUndoEntry12658(Qc))undoMapEdit1258();
    }else if(a==='terrainOff'){stopTerrainEditing();renderUI(true);if(b.id==='mapTerrainCancel12657')D.focus({preventScroll:true});}},false)""")
    change('if(Ee)$(\'buildMode\').innerHTML=`<span>🪓 整地モード：木35G・石20G。撤去したい地形をクリック</span><button class="small-button secondary" data-action="toggleClear">終了 ✕</button>`;','')
    mark="ensureV16Data(); wa(full); const rotate=$('mapBridgeRotate');"
    change(mark,"ensureV16Data(); wa(full); renderMapTerrainMode12657(); const rotate=$('mapBridgeRotate');")
    text=re.search(r'<div id="terrainTools12612"><p class="help">([^<]+)</p>',web)[1]
    change('道や池は1マスずつ、またはドラッグで1列に置けるよ。道とタイルは施設の足元にも敷けるよ。</p><div role="group"',text+'</p><div role="group"')
    button=re.search(r'<button id="terrainClear12657".*?</button>',web)[0].replace('clearMode','Ee')
    change('>橋を撤去</button></div></div>${ua?', '>橋を撤去</button>'+button+'</div></div>${(ua||Ee)?')
    change("if(o==='build'||n?.dataset.v16Action==='terrain'){","if(o==='build'||['terrain','terrainClear'].includes(n?.dataset.v16Action)){")
    change("""Ee?$('clearButton'):document.querySelector('[data-v16-action="terrainOff"]');""","$('mapTerrainCancel12657');")
    change("if(e===$('clearButton')){mobileSetPane12521('tools');return}","")
    change("const s=$('buildMode').offsetHeight;const l=$('facilityFacing')","const terrainBar=$('mapTerrainMode12657');const s=$('buildMode').offsetHeight+(terrainBar.hidden?0:terrainBar.offsetHeight+11);const l=$('facilityFacing')")
    change("$('buildMode'),$('mobileBuildBar12646')])e.observe(t)","$('buildMode'),$('mobileBuildBar12646'),$('mapTerrainMode12657')])e.observe(t)")
    change("if(t)Qc=null;Zc.textContent=e;","if(t)consumeMapUndo12658();Zc.textContent=e;")
    change("Qc={...e,owner:Se};Zc.textContent='';","""const prior=Qc?.owner===Se&&terrainUndoEntry12658(e)&&terrainUndoEntry12658(Qc)?{...Qc,previous:null}:null;
    Qc={...e,owner:Se,previous:prior};Zc.textContent='';""")
    change("if(!e_$43||e_$43.owner!==Se||pa)return false;\n if(e_$43.plankRow){","if(!e_$43||e_$43.owner!==Se||pa)return false;\n if(e_$43.clearTile)return undoClear12658(e_$43);\n if(e_$43.plankRow){")
    mark="if(undo){Qc=null;renderUndo1258();}"
    change(mark+"\n  else rememberUndo1258({bridge:b,removed:removing,label});","if(undo){consumeMapUndo12658();renderUndo1258();}\n  else rememberUndo1258({bridge:b,removed:removing,label});")
    change(mark+"\n  else rememberUndo1258({plankRow:pieces,label});","if(undo){consumeMapUndo12658();renderUndo1258();}\n  else rememberUndo1258({plankRow:pieces,label});")
    change("   const ok=commitBridge(plan,true);if(ok)renderUI(true);return ok;","   if(e_$43.removed)plan.b=b;\n   const ok=commitBridge(plan,true);if(ok)renderUI(true);return ok;")
    change(" Qc=null;\n if(e_$43.b)repairMovePaths212"," consumeMapUndo12658();\n if(e_$43.b)repairMovePaths212")
    change("直前の編集を1回だけ戻せます","直前の編集を戻せます。地形は2操作まで")
    change("Kc.setAttribute('aria-label',e?Kc.title:'道・装飾の編集を元に戻す')}function rememberUndo1258","Kc.setAttribute('aria-label',e?Kc.title:'道・装飾の編集を元に戻す');renderMapTerrainMode12657()}function rememberUndo1258")
    src=original.decode()
    start=src.index("clearScenery=function(e,t){")
    end=src.index("document.addEventListener('click',e_$43=>{const b=e_$43.target.closest('[data-v16-action]')",start)
    block=src[start:end]
    assert block.count("Se.coins-=o;bookExpense(o)")==1
    i=block.index("Se.coins-=o;bookExpense(o)")
    j=block.index("renderUI(true)};",i)+len("renderUI(true)};")
    clear=web[web.index("const xp=state.villageXp,coins=state.coins,expense=state.economy.expense"):]
    clear=clear[:clear.index("renderUI(true)}")+len("renderUI(true)}")]
    change(block,block[:i]+alias(clear,state="Se",type="n",x="e",y="t",cost="o")+";"+block[j:])
    # Shared unminified source, names adapted to the launcher scope.
    js=web[web.index("const terrainModeLabel12657=Object.freeze"):web.index("claimSave12556();\nconst didLoad=")]
    js=alias(js,clearMode="Ee",terrainMode="ua",mapUndo1258="Qc",state="Se",terrainDragging="pa",undoStatus1258="Zc")
    mark="claimSave12556();const Tu=load();"
    change(mark,js+mark)
    marker='Ver.1.26.57 — 池べりの浮き葉と風よみのリボン柵'
    rep='Ver.1.26.57 — 地形の連続編集と2回分のUndo'
    # Title, header and footer version bytes stay the same width.
    change(marker,rep.replace('1.26.57','1.26.58'))
    numbers=list(re.finditer(b'1\\.26\\.57',original))
    assert len(numbers)==3
    foot=original.index(marker.encode())
    edits.extend((m.start(),m.end(),b'1.26.58') for m in numbers if not foot<=m.start()<foot+len(marker.encode()))
    return sorted(edits)
