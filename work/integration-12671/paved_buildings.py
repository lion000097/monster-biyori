"""Road is a surface, independent of structures standing on it."""
import re
def edits(s):
    edits=[]
    c=b"const Yo=isPath;" in s
    def change(a,b):
        a,b=a.encode(),b.encode()
        assert s.count(a)==1,(a[:115],s.count(a))
        i=s.index(a);edits.append((i,i+len(a),b))
    def region(a,b,value):
        i=s.index(a.encode());j=s.index(b.encode(),i)
        edits.append((i,j,value.encode()))
    change("return acceptsRoadFloor130(type)||facilityPaving12625(type);",
           "return !!type&&type!=='pondFloatLeaf'&&Object.hasOwn("+('Q' if c else 'B')+",type);")
    if c:
        region('const Yo=isPath;','const Jo=spriteBuildingV161;', 'const Yo=isPath;')
        change('let u=false;for(const t of Se.buildings){const o=buildingOf(t);','for(const t of Se.buildings){const o=buildingOf(t);')
        region("if(t.type==='worldtree'&&!u){u=true;","}return{buildings:d,bits:e,open:f,walk:new Uint8Array(t)}","")
        change("if(e.stoneTiles)delete e.stoneTiles[n];","")
        change("e.paths=e.paths.filter(e=>{const[t,o]=e.split(',').map(Number);return!(t>=n.x&&t<n.x+6&&o>=n.y&&o<n.y+6)});","")
        change("if(e==='acorn250')return!isPath(t,n)&&!Se.stoneTiles?.[keyXY(t,n)]&&frontRoads(e,t,n,o,i).length>0;",
               "if(e==='acorn250')return frontRoads(e,t,n,o,i).length>0;")
        change("if(acceptsPavedGround12625(d)&&d!=='roseArch250'&&!roadOrnament(d)){const o={type:d,x:e,y:t,facing:s};if(losesRoad((e,t)=>areaContains(o,e,t),n))return false}",
               "if(d&&acceptsPavedGround12625(d)&&blocksPlacementRoad12669({type:d,x:e,y:t,facing:s},n))return false;")
        change("if(Se.buildings.length>o&&hasRoadUnderDecor130(e,t,n))settleResidents(true);",
               "if(Se.buildings.length>o&&hasRoadUnderDecor130(e,t,n,Nc,true))settleResidents(true);")
        change("settleResidents(!!acceptsRoadFloor130(n?.type));","settleResidents(!!acceptsPavedGround12625(n?.type));")
        change("if(!unlocked(cx,cy)||sceneryAt(cx,cy)||bridgeAt(cx,cy))return false;",
               "if(!unlocked(cx,cy)||sceneryAt(cx,cy)||bridgeAt(cx,cy)||roadBridgeBank12669(cx,cy))return false;")
        change("function hasRoadUnderDecor130(e,t,n){if(!acceptsRoadFloor130(e))return false;const{w:o,h:i}=buildingMeta(e);",
               "function hasRoadUnderDecor130(e,t,n,facing=0,all=false){if(!(all?acceptsPavedGround12625(e):acceptsRoadFloor130(e)))return false;const{w:o,h:i}=buildingMeta(e,facing);")
        change("hasRoadUnderDecor130(e,t,n)}// Paving", "hasRoadUnderDecor130(e,t,n,o)}// Paving")
    else:
        region("const pathOld195=isPath;","// Use the hand-drawn","const pathOld195=isPath;\n")
        change("    let treeFound=false;\n    for(const b of state.buildings){","    for(const b of state.buildings){")
        region("      if(b.type==='worldtree'&&!treeFound){","    }\n    return {buildings,bits,open,walk:","")
        change("    if(save.stoneTiles)delete save.stoneTiles[k];\n","")
        region("  save.paths=save.paths.filter(v=>{","  return true;\n}\nconst initialBefore193","")
        change("if(type==='acorn250')return !isPath(x,y)&&!state.stoneTiles?.[keyXY(x,y)]&&frontRoads(type,x,y,direction,moving).length>0;",
               "if(type==='acorn250')return frontRoads(type,x,y,direction,moving).length>0;")
        region("  if(acceptsPavedGround12625(kind)&&kind!=='roseArch250'&&!roadOrnament(kind)){","  return canBuildBefore195",
               "  if(kind&&acceptsPavedGround12625(kind)&&blocksPlacementRoad12669({type:kind,x,y,facing},ignoreId))return false;\n")
        change("if(state.buildings.length>count&&hasRoadUnderDecor130(type,x,y))settleResidents(true);",
               "if(state.buildings.length>count&&hasRoadUnderDecor130(type,x,y,placementFacing,true))settleResidents(true);")
        change("settleResidents(!!acceptsRoadFloor130(b?.type));","settleResidents(!!acceptsPavedGround12625(b?.type));")
        change("if(!unlocked(cx,cy)||sceneryAt(cx,cy)||bridgeAt(cx,cy))return false;",
               "if(!unlocked(cx,cy)||sceneryAt(cx,cy)||bridgeAt(cx,cy)||roadBridgeBank12669(cx,cy))return false;")
        change("function hasRoadUnderDecor130(type,x,y) {\n  if(!acceptsRoadFloor130(type))return false;\n  const {w,h}=buildingMeta(type);",
               "function hasRoadUnderDecor130(type,x,y,facing=0,all=false) {\n  if(!(all?acceptsPavedGround12625(type):acceptsRoadFloor130(type)))return false;\n  const {w,h}=buildingMeta(type,facing);")
        change(" || hasRoadUnderDecor130(type,x,y);"," || hasRoadUnderDecor130(type,x,y,direction);")
    st='Se' if c else 'state'
    change("function blocksTerrainBrush130(",
           """
// Paving remains visible and intact; access is still checked against solid footprints.
function coversRoad12669(b,x,y){
  return areaContains(b,x,y)&&b.type!=='roseArch250'&&
    !(roadOrnament(b.type)&&isPath(x,y)&&!solidFoot(b,x,y));
}
function roadBridgeBank12669(x,y){
  return isPath(x,y)&&(ST.bridges||[]).some(b=>isBridgeBank(b,x,y));
}
function blocksPlacementRoad12669(b,movingId=null){
  const blocks=(x,y)=>coversRoad12669(b,x,y);
  return losesRoad(blocks,movingId)||(ST.bridges||[]).some(bridge=>
    bridgeBanks(bridge).some(([x,y])=>isPath(x,y)&&blocks(x,y)));
}
function blocksTerrainBrush130(""".replace('ST.',st+'.'))
    change("if(!gardenMove&&((isPath(x,y)&&!acceptsPavedGround12625(kind))||\n      (kind==='acorn250'&&(isPath(x,y)||"+st+".stoneTiles?.[keyXY(x,y)])))){add(x,y,'path');continue;}",
           "if(roadBridgeBank12669(x,y)&&coversRoad12669(b,x,y)){add(x,y,'bridgeRoad12669');continue;}")
    change("closes:'別の施設の入口の道をふさいでいるよ'","closes:'別の施設の入口の道をふさいでいるよ',bridgeRoad12669:'橋につながる道を空けてね'")
    change("if(gardenMove||acceptsPavedGround12625(kind)&&kind!=='roseArch250'&&!roadOrnament(kind))",
           "if(gardenMove||acceptsPavedGround12625(kind))")
    change("facilityLosesRoad12558(lot,(x,y)=>areaContains(b,x,y),moving?.id??null,moving)",
           "facilityLosesRoad12558(lot,(x,y)=>coversRoad12669(b,x,y),moving?.id??null,moving)")
    change("if(areaContains(b,x,y))add(x,y,'closes');","if(coversRoad12669(b,x,y))add(x,y,'closes');")
    for old,new in {
        "道と重ならない空き地を選んでね。":"草地や道の上に置けるよ。",
        "道の横の草地1マスに置いてね。":"草地や道の上に置けるよ。横に通れる道を残してね。",
        "マス。道の横の草地に移動してね。":"マス。道の上にも移動できるよ。横に通れる道を残してね。",
        "道のすぐ横の草地1マスに置いてね":"通れる道が横にある場所を選んでね",
        "黄色い矢印のある正面を道に接してね。":"草地や道の上に置けるよ。黄色い矢印の正面を道に接してね。",
        "の空き地で、正面を道に接してね。":"マス。道の上にも移動できるよ。正面を道に接してね。",
        "木や石は先に整地してね。移設先の池・道は取り除かれるよ。":"木や石は先に整地してね。移設先の道はそのまま、池だけ埋まるよ。",
        "道の横の草地1マスに置く屋台。":"通れる道の横に置く1マスの屋台。道の上にも置けるよ。",
        "どんぐりの屋台は道沿いの草地1マスへ。街灯・風見飾り・水浴び鉢・きのこの腰かけは、正面に道がなくても置けるよ。シャボン玉のつぼと光るきのこの群生は空き地に、装飾品や露天風呂は道の上にも置けるよ。":"建物や陸の装飾は道・タイルの上にも置けるよ。施設の入口や橋のたもとには通れる道を残そう。浮き葉や橋など、池に置くものは今までどおりだよ。",
        "施設や一部の装飾の足元にも道やタイルを敷けるよ。":"施設や陸の装飾の足元にも道やタイルを敷けるよ。",
    }.items():change(old,new)
    return sorted(edits)
