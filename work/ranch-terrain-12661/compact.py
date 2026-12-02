"""Transfer the three tested changes to 1.26.60's compact identifiers."""
import re
from facility_pages import patch_facility_pages

def edits_compact(original, web):
    s=original.decode()
    edits=[]
    def change(old,new):
        assert s.count(old)==1,old[:130]
        a=s.index(old)
        b=len(s[:a].encode())
        edits.append((b,b+len(old.encode()),new.encode()))
    def extract(text,a,b):
        at=text.index(a)
        return text[at:text.index(b,at)]
    def rename(text,**mapping):
        return re.sub(r'\b('+'|'.join(map(re.escape,mapping))+r')\b', lambda m:mapping[m[0]],text)
    change("'palace','hut','ranch',","'palace','hut',")
    change("['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(e.site.type)",
           "['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza','ranch'].includes(e.site.type)")
    old="if(e.type==='tradePost')return[y,v,at(g,-.07),at(.5,-.07),at(.5,-.88)];"
    ranch=extract(web,"  if(site.type==='ranch'){\n    // Stand","  if(site.type==='tradePost')return")
    change(old,rename(ranch,site='e',reachable='g',edge='y',gate='v',dir='i')+old)
    old="  const townPose=giftGesture(o_$43)||townMemberPose(o_$43,size);"
    new=extract(web,"  const ranchWalk=monster?", "  if(townPose?.seated)")
    change(old,rename(new,plotWalks='Pc',o='o_$43').rstrip())
    old=extract(s,"const i=stepPlotWalk(t,n,o,e,1.6,", "}for(const e of Se.guests){if(!e.shopId200")
    new=extract(web,"  const phase=stepPlotWalk(m,r,dest,dt,1.6,", "\n }\n for(const g of state.guests)")
    change(old,rename(new,m='t',r='n',dest='o',dt='e',state='Se',swirls='He',T='P').strip())
    a,b='function celebrateFacilities91(', 'function growWorldTree193()'
    old=extract(s,a,b)
    change(old,extract(patch_facility_pages(s),a,b))
    old='function drawTerrainRow12527(){'
    change(old,rename(extract(web,'function activeTerrainMode12661(){',old),
       clearMode='Ee',terrainMode='ua',MIN_X='B',MIN_Y='j',W='T',H='I',
       state='Se',CLEAR_COST='ye',ctx='z')+old)
    old=' if(!ua||s_$43?.mode!==ua||s_$43.cancelled){'
    change(old," if(s_$43?.mode==='clear'&&Ee&&!s_$43.cancelled)return drawSceneryClear12661(s_$43,status);\n"+old)
    old="if(!ua||!Ma[ua]||e.button!==0&&e.pointerType==='mouse')return;"
    change(old,"const mode=activeTerrainMode12661();if(!mode||(mode!=='clear'&&!Ma[mode])||(e.button!==0&&e.pointerType==='mouse'))return;")
    old='const t=canvasCell(e);pa=true;ha=e.pointerId;ma={start:t,end:t,mode:ua,cancelled:false};'
    change(old,"const t=canvasCell(e);if(mode==='clear')stopWalkCamera();pa=true;ha=e.pointerId;ma={start:t,end:t,mode,cancelled:false};")
    old=""" if(e_$43.type==='pointerup'&&!stroke.cancelled&&ua===stroke.mode&&insideTerrainCanvas12527(e_$43)){
  if(stroke.mode==='plankBridge'){"""
    change(old,""" if(e_$43.type==='pointerup'&&!stroke.cancelled&&activeTerrainMode12661()===stroke.mode&&insideTerrainCanvas12527(e_$43)){
  if(stroke.mode==='clear')commitSceneryClear12661(stroke.start,canvasCell(e_$43));
  else if(stroke.mode==='plankBridge'){""")
    old=extract(s,'clearScenery=function(e,t){',"\ndocument.addEventListener('click',e_$43=>{const b=e_$43.target.closest('[data-v16-action]')")
    new=extract(web,'function commitSceneryClear12661(start,end){',"\ndocument.addEventListener('click',e=>{const b=e.target.closest('[data-v16-action]')")
    change(old,rename(new,state='Se'))
    old='🪓 整地モード：撤去したい木や石を選んでね（木35G・石20G）'
    change(old,'🪓 整地モード：クリックで1マス、ドラッグで範囲を整地（木35G・石20G）')
    old='道・タイル・池は1マスずつ、またはドラッグで1列。地図の「× 解除」を押すまで、続けて編集できるよ。'
    change(old,'道・タイル・池は1マスずつ、またはドラッグで1列。整地はドラッグで囲った範囲の木と石をまとめて撤去できるよ。地図の「× 解除」を押すまで、続けて編集できるよ。')
    change('title="木35G、石20Gで撤去"','title="クリックで1マス、ドラッグで範囲を撤去（木35G・石20G）"')
    change(' if(e_$43.clearTile)return undoClear12658(e_$43);',' if(e_$43.clearTiles)return undoClear12658(e_$43);')
    change('e.terrain||e.clearTile||e.bridge||e.plankRow','e.terrain||e.clearTiles||e.bridge||e.plankRow')
    start='function undoClear12658(e){'
    old=extract(s,start,'\n\n// The small launcher normally')
    new=extract(web,start,'\n\n// A short-lived presentation')
    change(old,rename(new,state='Se',undoStatus1258='Zc'))
    return edits
