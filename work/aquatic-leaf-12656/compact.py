from pathlib import Path
import re

def patch_compact(original):
    edits=[]
    def change(a,b):
        a,b=a.encode(),b.encode()
        assert original.count(a)==1,(a[:140],original.count(a))
        i=original.index(a)
        edits.append((i,i+len(a),b))
    catalog='const gardenCatalog = {'
    script=Path(__file__).with_name('web.py').read_text()
    shared=script.split("edit('const gardenCatalog = {','''",1)[1].split("''')",1)[0]
    change(catalog,shared)
    change("id === 'monsterGarden' ? spec : {...spec,role:'decor',roadFloor:true}","id === 'monsterGarden' ? spec : {...spec,role:'decor',roadFloor:id!=='pondFloatLeaf'}")
    pattern=r"if\(motionAsset\?\.motion==='fish' && \(!isPond\(Math\.round\(o_\$43\.x\).*?\n  \}"
    match=re.findall(pattern,original.decode(),re.S)
    assert len(match)==1,len(match)
    change(match[0],"""if(waterBubble12656(o_$43,motionAsset)){
      const pad=Math.max(2,Math.round(size*.07));
      if(motionAsset.motion==='fish')z.drawImage(xu,left-pad,top-pad,size+pad*2,height+pad*2);
      else{
        const padX=Math.round(size*.15),padY=Math.round(height*.13);
        z.drawImage(xu,left-padX,top-padY,size+padX*2,height+padY*2);
      }
    }""")
    mark='function drawLot(e,t,n,o=false,i=0,s=0,l){if(!Il)return;const d=buildingOf(e),f=plotImageRect(e,d,t);'
    change(mark,mark+"""if(e.type==='pondFloatLeaf'){
        const p=projectGround(e.x+.5,e.y+.5),reaction=o?null:pondLeafReactions12656.get(e);
        const age=reaction?.x===e.x&&reaction?.y===e.y?Pf-reaction.at:-1;
        paintPondLeaves12656(z,p.x,p.y,validFacing(t),age);
        if(!o)Ot.push({building:e,art:pondLeafIcon12656(validFacing(t)),rect:f});
        return;
    }""")
    mark="    if(playDecor[b.type]){playQueue(b,objects);continue;}"
    change(mark,"""    if(b.type==='pondFloatLeaf'){
      objects.push({depth:b.x+b.y+1.99,draw:()=>drawLot(b,b.facing,b.level)});
      continue;
    }
"""+mark)
    mark="function gardenMapFrame(b,f,preview,menu=false){"
    change(mark,mark+"\n  if(b.type==='pondFloatLeaf')return pondLeafIcon12656(validFacing(f));")
    mark="const o=Se.buildings.length;const i=Cc(e,t,n);"
    change(mark,"if(e==='pondFloatLeaf'&&!canPlacePondLeaf12656(t,n))return toast('浮き葉は橋のない空いた池に置いてね','error');"+mark)
    mark="const o=Bc(e,t);settleResidents"
    change(mark,"if(n?.type==='pondFloatLeaf'){if(!canPlacePondLeaf12656(e,t,n.id))return toast('浮き葉は橋のない空いた池に置いてね','error');return Bc(e,t);}"+mark)
    mark="if(!placementRoad130(d,e,t,s,l))return false;"
    change(mark,"if(d==='pondFloatLeaf')return canPlacePondLeaf12656(e,t,n);"+mark)
    mark="function placementRoad130(e,t,n,o,i=null,placed=null){"
    change(mark,mark+"if(e==='pondFloatLeaf')return true;")
    mark="n.h=o.h;if(n.type!=='roseArch250'&&!(roadOrnament(n.type)&&isPath(e,t)))"
    change(mark,"n.h=o.h;if(n.type!=='pondFloatLeaf'&&n.type!=='roseArch250'&&!(roadOrnament(n.type)&&isPath(e,t)))")
    mark="    if(!playDecor[b.type]?.waterSide)return false;\n    const wet=bankEdge"
    change(mark,"    if(b.type==='pondFloatLeaf')return removed.has(keyXY(b.x,b.y));\n"+mark)
    mark="function isBoatWater(x_$43,y_$43){return !bridgeAt(x_$43,y_$43)&&x_$43>=B&&y_$43>=j&&x_$43<T&&y_$43<I&&unlocked(x_$43,y_$43)&&isPond(x_$43,y_$43)&&!getBuildingAt(x_$43,y_$43)&&!isPath(x_$43,y_$43);}"
    change(mark,"""function isBoatWater(x,y){
        if(bridgeAt(x,y)||x<B||y<j||x>=T||y>=I||!unlocked(x,y)||!isPond(x,y)||isPath(x,y))return false;
        const lot=getBuildingAt(x,y);
        return !lot||lot.type==='pondFloatLeaf';
    }""")
    change("Pf+=e;Gf-=e;","Pf+=e;Gf-=e;stepPondLeaves12656();")
    change("if(!a||a.kind===undefined||townMotionAsset(a)?.motion!=='fish'||!wetTile(pointOf(a)))return false;","if(!a||a.kind===undefined||!wetTile(pointOf(a))||!swimmingGaits.has(townMotionAsset(a)?.motion))return false;")
    change("if(townMotionAsset(a)?.motion!=='fish'||!inPondRange(a,v.site)||!wetTile(pointOf(a))","if(!inPondRange(a,v.site)||!wetTile(pointOf(a))||!swimmingGaits.has(townMotionAsset(a)?.motion)")
    change("  bounds:'地図の端には置けないよ', locked:","  pondLeafWater:'浮き葉は橋のない池に置いてね',\n  bounds:'地図の端には置けないよ', locked:")
    change("    if(!gardenMove&&isPond(x,y)){add(x,y,'pond');continue;}","    if(kind==='pondFloatLeaf'&&(!isPond(x,y)||isPath(x,y))){add(x,y,'pondLeafWater');continue;}\n    if(kind!=='pondFloatLeaf'&&!gardenMove&&isPond(x,y)){add(x,y,'pond');continue;}")
    change("    if(!moving&&kind!=='roseArch250'&&[...Se.monsters","    if(!moving&&kind!=='pondFloatLeaf'&&kind!=='roseArch250'&&[...Se.monsters")
    mark="Re==='acorn250'?'道の横の草地1マスに置いてね。':Z[Re]"
    change(mark,"Re==='pondFloatLeaf'?'橋のない池を1マス選んでね。':"+mark)
    mark="const u=!n?'':playDecor[e.type]?.waterSide?"
    change(mark,"const u=!n?'':e.type==='pondFloatLeaf'?'橋のない池に置けるよ':playDecor[e.type]?.waterSide?")
    shared=Path(__file__).with_name('aquatic.js').read_text()
    shared=re.sub(r'\b(MIN_X|MIN_Y|W|H|state|townSceneSeconds)\b',lambda m:dict(MIN_X='B',MIN_Y='j',W='T',H='I',state='Se',townSceneSeconds='Pf')[m[0]],shared)
    change('claimSave12556();const Tu=load();',shared+'\nclaimSave12556();const Tu=load();')
    change('森の施設に似合う6種類の木飾り','水の泡と池べりの浮き葉')
    numbers=list(re.finditer(b'1\\.26\\.55',original))
    assert len(numbers)==3
    edits.extend((m.start(),m.end(),b'1.26.56') for m in numbers)
    return sorted(edits)
