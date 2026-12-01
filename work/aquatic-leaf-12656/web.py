from pathlib import Path
import sys
source=Path(sys.argv[1]).read_text()
s=source
def edit(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
edit('const gardenCatalog = {','''const gardenCatalog = {
  pondFloatLeaf: {name:'池べりの浮き葉',icon:'🍃',unlock:10,w:1,h:1,pixel:64,cost:210,maxLevel:1,desc:'橋のない池に置けるよ。泳ぐモンスターが下を通ると、葉っぱが揺れて小さな波紋が広がる。'},''')
edit("id === 'monsterGarden' ? spec : {...spec,role:'decor',roadFloor:true}","id === 'monsterGarden' ? spec : {...spec,role:'decor',roadFloor:id!=='pondFloatLeaf'}")
edit("if(motionAsset?.motion==='fish' && (!isPond(Math.round(o.x),Math.round(o.y))||bridgeAt(Math.round(o.x),Math.round(o.y)))){\n    const pad=Math.max(2,Math.round(size*.07));\n    ctx.drawImage(townWaterBubble,left-pad,top-pad,size+pad*2,height+pad*2);\n  }","""if(waterBubble12656(o,motionAsset)){
    const pad=Math.max(2,Math.round(size*.07));
    if(motionAsset.motion==='fish')ctx.drawImage(townWaterBubble,left-pad,top-pad,size+pad*2,height+pad*2);
    else{
      // More room for wide fins/tails; never resize the actor itself.
      const padX=Math.round(size*.15),padY=Math.round(height*.13);
      ctx.drawImage(townWaterBubble,left-padX,top-padY,size+padX*2,height+padY*2);
    }
  }""")
edit("  if(!facilitySheetReady)return;\n  const m=buildingOf(b),rect=plotImageRect(b,m,facing);","""  if(!facilitySheetReady)return;
  const m=buildingOf(b),rect=plotImageRect(b,m,facing);
  if(b.type==='pondFloatLeaf'){
    const p=projectGround(b.x+.5,b.y+.5),reaction=preview?null:pondLeafReactions12656.get(b);
    const age=reaction?.x===b.x&&reaction?.y===b.y?townSceneSeconds-reaction.at:-1;
    paintPondLeaves12656(ctx,p.x,p.y,validFacing(facing),age);
    if(!preview)mapPickItems.push({building:b,art:pondLeafIcon12656(validFacing(facing)),rect});
    return;
  }""")
edit("    if(playDecor[b.type]){playQueue(b,objects);continue;}", """    if(b.type==='pondFloatLeaf'){
      // A surface decoration is above submerged actors, but never an occluding wall.
      objects.push({depth:b.x+b.y+1.99,draw:()=>drawLot(b,b.facing,b.level)});
      continue;
    }
    if(playDecor[b.type]){playQueue(b,objects);continue;}""")
edit("function gardenMapFrame(b,f,preview,menu=false){","function gardenMapFrame(b,f,preview,menu=false){\n  if(b.type==='pondFloatLeaf')return pondLeafIcon12656(validFacing(f));")
edit("const count=state.buildings.length;\n const result=placeBeforeRoads(type,x,y);", "if(type==='pondFloatLeaf'&&!canPlacePondLeaf12656(x,y))return toast('浮き葉は橋のない空いた池に置いてね','error');\n const count=state.buildings.length;\n const result=placeBeforeRoads(type,x,y);")
edit(" const result=moveBeforeRoads(x,y);\n settleResidents", " if(b?.type==='pondFloatLeaf'){\n  if(!canPlacePondLeaf12656(x,y,b.id))return toast('浮き葉は橋のない空いた池に置いてね','error');\n  return moveBeforeRoads(x,y);\n }\n const result=moveBeforeRoads(x,y);\n settleResidents")
edit("  if(!placementRoad130(kind,x,y,facing,moving))return false;","  if(kind==='pondFloatLeaf')return canPlacePondLeaf12656(x,y,ignoreId);\n  if(!placementRoad130(kind,x,y,facing,moving))return false;")
edit("function placementRoad130(type,x,y,direction,moving=null,placed=null) {","function placementRoad130(type,x,y,direction,moving=null,placed=null) {\n  if(type==='pondFloatLeaf')return true;")
edit("b.h=m.h;if(b.type!=='roseArch250'&&!(roadOrnament(b.type)&&isPath(x,y)))","b.h=m.h;if(b.type!=='pondFloatLeaf'&&b.type!=='roseArch250'&&!(roadOrnament(b.type)&&isPath(x,y)))")
edit("  if(!playDecor[b.type]?.waterSide)return false;\n    const wet=bankEdge", "  if(b.type==='pondFloatLeaf')return removed.has(keyXY(b.x,b.y));\n    if(!playDecor[b.type]?.waterSide)return false;\n    const wet=bankEdge")
edit("function isBoatWater(x,y){return !bridgeAt(x,y)&&x>=MIN_X&&y>=MIN_Y&&x<W&&y<H&&unlocked(x,y)&&isPond(x,y)&&!getBuildingAt(x,y)&&!isPath(x,y);}","""function isBoatWater(x,y){
  if(bridgeAt(x,y)||x<MIN_X||y<MIN_Y||x>=W||y>=H||!unlocked(x,y)||!isPond(x,y)||isPath(x,y))return false;
  const lot=getBuildingAt(x,y);
  return !lot||lot.type==='pondFloatLeaf';
}""")
edit("townSceneSeconds+=dt;townScenePoll-=dt;", "townSceneSeconds+=dt;townScenePoll-=dt;\n  stepPondLeaves12656();")
edit("if(!a||a.kind===undefined||townMotionAsset(a)?.motion!=='fish'||!wetTile(pointOf(a)))return false;","if(!a||a.kind===undefined||!wetTile(pointOf(a))||!swimmingGaits.has(townMotionAsset(a)?.motion))return false;")
edit("if(townMotionAsset(a)?.motion!=='fish'||!inPondRange(a,v.site)||!wetTile(pointOf(a))","if(!inPondRange(a,v.site)||!wetTile(pointOf(a))||!swimmingGaits.has(townMotionAsset(a)?.motion)")
edit("  bounds:'地図の端には置けないよ', locked:","  pondLeafWater:'浮き葉は橋のない池に置いてね',\n  bounds:'地図の端には置けないよ', locked:")
edit("    if(!gardenMove&&isPond(x,y)){add(x,y,'pond');continue;}","    if(kind==='pondFloatLeaf'&&(!isPond(x,y)||isPath(x,y))){add(x,y,'pondLeafWater');continue;}\n    if(kind!=='pondFloatLeaf'&&!gardenMove&&isPond(x,y)){add(x,y,'pond');continue;}")
edit("    if(!moving&&kind!=='roseArch250'&&[...state.monsters","    if(!moving&&kind!=='pondFloatLeaf'&&kind!=='roseArch250'&&[...state.monsters")
edit("buildMode==='acorn250'?'道の横の草地1マスに置いてね。':townCatalog[buildMode]", "buildMode==='pondFloatLeaf'?'橋のない池を1マス選んでね。':buildMode==='acorn250'?'道の横の草地1マスに置いてね。':townCatalog[buildMode]")
edit("const detail=!visible?'':playDecor[target.type]?.waterSide?", "const detail=!visible?'':target.type==='pondFloatLeaf'?'橋のない池に置けるよ':playDecor[target.type]?.waterSide?")
edit("claimSave12556();\nconst didLoad=",Path(__file__).with_name('aquatic.js').read_text()+'\nclaimSave12556();\nconst didLoad=')
Path(sys.argv[2]).write_text(s)
