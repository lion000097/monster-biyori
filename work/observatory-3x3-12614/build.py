"""Apply the approved 3×3 observatory to the browser and unpacked launcher programs."""
from argparse import ArgumentParser
from pathlib import Path
import base64
import re

HERE = Path(__file__).resolve().parent

def build(source, art_directory, compact=False):
    def pair(web, launcher):
        return launcher if compact else web

    def sub(old,new,count=1):
        nonlocal source
        found = source.count(old)
        if found != count:
            raise ValueError(f'{found} occurrences (expected {count}): {old[:200]}')
        source = source.replace(old,new)

    tower_def = pair('B.tower','Q.tower')
    sub(tower_def + ',{w:4,h:4,pixel:128', tower_def + ',{w:3,h:3,pixel:96')
    old=pair('function buildingOf(b){','function buildingOf(e){')
    b=pair('b','e')
    sub(old,old+f'if(legacyTower({b}))return {{w:4,h:4,pixel:128}};')
    var=pair('parsed','t')
    old=f'retireReviewDecor({var});'
    sub(old,old+f"for(const lot of {var}.buildings)if(lot?.type==='tower'&&(lot.w!==3||lot.h!==3)){{lot.w=4;lot.h=4;}}")
    old=pair('frontRoadOptional131(b.type) || entranceRoads(b).length','frontRoadOptional131(e.type)||entranceRoads(e).length')
    sub(old,'legacyTower('+b+')||'+old)

    # The smaller footprint must not reduce the existing construction XP or reputation reward.
    sub(pair('gainFame1256(4+Math.max(0,m.w-2));','gainFame1256(4+Math.max(0,s.w-2));'),
        pair("const rewardWidth=type==='tower'?4:m.w;gainFame1256(4+Math.max(0,rewardWidth-2));","const rewardWidth=e==='tower'?4:s.w;gainFame1256(4+Math.max(0,rewardWidth-2));"))
    sub(pair('villageAdd(25+m.w*4);','villageAdd(25+s.w*4)}'),pair('villageAdd(25+rewardWidth*4);','villageAdd(25+rewardWidth*4)}'))

    # Prospective placements use the catalogue size. The placed-building argument is explicit for legacy facades.
    old=pair('function frontPoint(type, x, y, facing, t, offset = 0) {','function frontPoint(e,t,n,o,i,s=0){')
    sub(old,old.replace(') {',', meta=buildingMeta(type,facing)) {') if not compact else 'function frontPoint(e,t,n,o,i,s=0,meta=buildingMeta(e,o)){')
    sub(pair('const {w, h} = buildingMeta(type,facing);\n  switch','const{w:l,h:d}=buildingMeta(e,o);switch'),
        pair('const {w,h}=meta;\n  switch','const{w:l,h:d}=meta;switch'))
    old=pair('function frontRoads(type, x, y, facing, moving = null) {','function frontRoads(e,t,n,o,i=null){')
    sub(old,old.replace(')',',placed=null)'))
    sub(pair('const {w, h} = buildingMeta(type,facing);\n  const length','const{w:s,h:l}=buildingMeta(e,o);const d=validFacing(o)%2?l:s;const f=[];'),
        pair('const size=legacyTower(placed)?buildingOf(placed):buildingMeta(type,facing);\n  const {w,h}=size;\n  const length','const size=legacyTower(placed)?buildingOf(placed):buildingMeta(e,o);const{w:s,h:l}=size;const d=validFacing(o)%2?l:s;const f=[];'))
    sub(pair('const point = frontPoint(type, x, y, facing, (i + .5) / length, .5)','const l=frontPoint(e,t,n,o,(s+.5)/d,.5)'),
        pair("if(type==='tower'&&length===3&&i!==1)continue;\n    const point = frontPoint(type,x,y,facing,(i+.5)/length,.5,size)","if(e==='tower'&&d===3&&s!==1)continue;const l=frontPoint(e,t,n,o,(s+.5)/d,.5,size)"))
    sub(pair('return frontRoads(b.type, b.x, b.y, b.facing);','return frontRoads(e.type,e.x,e.y,e.facing)}'),
        pair('return frontRoads(b.type,b.x,b.y,b.facing,null,b);','return frontRoads(e.type,e.x,e.y,e.facing,null,e)}'))
    sub(pair('frontRoads(b.type,b.x,b.y,b.facing,moving).every','frontRoads(e.type,e.x,e.y,e.facing,o).every'),
        pair('frontRoads(b.type,b.x,b.y,b.facing,moving,b).every','frontRoads(e.type,e.x,e.y,e.facing,o,e).every'))
    sub(pair('dir,t,offset).map(v=>v-.5)','e.x,e.y,i,t,n).map(e=>e-.5)'),
        pair('dir,t,offset,{w,h}).map(v=>v-.5)','e.x,e.y,i,t,n,{w:s,h:l}).map(e=>e-.5)'))
    old=pair("  if(site.type==='festivalPlaza'){","if(e.type==='festivalPlaza'){return[y,")
    sub(old,pair("  if(smallTower(site))return [edge,gate,at(.5,-.55),at(.5,-1.40)];\n","if(smallTower(e))return[y,v,at(.5,-.55),at(.5,-1.40)];")+old)

    old=pair('function placementRoad130(type,x,y,direction,moving=null) {','function placementRoad130(e,t,n,o,i=null){')
    sub(old,old.replace(')',',placed=null)'))
    sig=pair('!!frontRoads(type,x,y,direction,moving).length','!!frontRoads(e,t,n,o,i).length')
    sub(sig,sig.replace(').length',',placed).length'))
    # All callers evaluating an already placed facility retain its actual square.
    keys=([
        'placementRoad130(b.type,b.x,b.y,choice.direction)','placementRoad130(b.type,b.x,b.y,direction)',
        'placementRoad130(b.type,b.x,b.y,dir)','placementRoad130(b.type,b.x,b.y,b.facing)']
        if not compact else [
        'placementRoad130(o.type,o.x,o.y,t.direction)','placementRoad130(n.type,n.x,n.y,t)',
        'placementRoad130(n.type,n.x,n.y,o)','placementRoad130(t.type,t.x,t.y,t.facing)','placementRoad130(e.type,e.x,e.y,e.facing)'])
    for k in keys:
        v=k.split('(')[1].split('.')[0];sub(k,k[:-1]+',null,'+v+')',2 if not compact and k.endswith('.facing)') else 1)
    old=pair('after=buildingMeta(building.type,direction)','i=buildingMeta(e.type,t);if((o.w!==i.w')
    sub(old,pair('after=legacyTower(building)?before:buildingMeta(building.type,direction)','i=legacyTower(e)?o:buildingMeta(e.type,t);if((o.w!==i.w'))
    sub(pair('frontRoads(b.type,b.x,b.y,d,moving);','frontRoads(e.type,e.x,e.y,i,n);'),
        pair('frontRoads(b.type,b.x,b.y,d,moving,legacyTower(b)?b:null);','frontRoads(e.type,e.x,e.y,i,n,legacyTower(e)?e:null);'))
    sub(pair('const {w,h}=buildingMeta(b.type,d),length=d%2?h:w;','const{w:s,h:l}=buildingMeta(e.type,i),d=i%2?l:s;if(o.connected)'),
        pair('const {w,h}=legacyTower(b)?buildingOf(b):buildingMeta(b.type,d),length=d%2?h:w;','const{w:s,h:l}=legacyTower(e)?buildingOf(e):buildingMeta(e.type,i),d=i%2?l:s;if(o.connected)'))
    sub(pair('frontPoint(b.type,b.x,b.y,d,.5,.50)','frontPoint(e.type,e.x,e.y,i,.5,.50)'),
        pair('frontPoint(b.type,b.x,b.y,d,.5,.50,legacyTower(b)?buildingOf(b):buildingMeta(b.type,d))','frontPoint(e.type,e.x,e.y,i,.5,.50,legacyTower(e)?buildingOf(e):buildingMeta(e.type,i))'))
    sub(pair('frontPoint(b.type,b.x,b.y,d,along)','frontPoint(e.type,e.x,e.y,i,o)'),
        pair('frontPoint(b.type,b.x,b.y,d,along,0,legacyTower(b)?buildingOf(b):buildingMeta(b.type,d))','frontPoint(e.type,e.x,e.y,i,o,0,legacyTower(e)?buildingOf(e):buildingMeta(e.type,i))'))
    sub(pair('const b=tile&&{x:tile.x,y:tile.y,type:target.type};','const i=o&&{x:o.x,y:o.y,type:e.type};'),
        pair('const b=tile&&(target.preview?{x:tile.x,y:tile.y,type:target.type}:tile);','const i=o&&(e.preview?{x:o.x,y:o.y,type:e.type}:o);'))
    old=pair('const art = spriteBuildingV161(target.type, target.level, choice.direction);','const n=spriteBuildingV161(e.type,e.level,t.direction);')
    sub(old,pair('const art = (!target.preview&&legacyTower(target.building)&&townFacilities1263.frame(target.type,target.level,choice.direction)?.art)||spriteBuildingV161(target.type,target.level,choice.direction);',
                 'const n=(!e.preview&&legacyTower(e.building)&&townFacilities1263.frame(e.type,e.level,t.direction)?.art)||spriteBuildingV161(e.type,e.level,t.direction);'))
    old=pair("const m=buildingOf(b);toast(acceptsRoadFloor130(b.type)?","const n=buildingOf(t);toast(acceptsRoadFloor130(t.type)?")
    sub(old,pair("const m=buildingMeta(b.type,placementFacing);toast(legacyTower(b)?'3×3にする場所を選んでね。入口の中央を道につなぐと確定するよ。':acceptsRoadFloor130(b.type)?",
                 "const n=buildingMeta(t.type,Nc);toast(legacyTower(t)?'3×3にする場所を選んでね。入口の中央を道につなぐと確定するよ。':acceptsRoadFloor130(t.type)?"))
    var=pair('m','e')
    sub('の移動先を選択中。'+'$'+'{buildingOf('+var+').w}×'+'$'+'{buildingOf('+var+').h}',
        'の移動先を選択中。'+'$'+'{buildingMeta('+var+'?.type).w}×'+'$'+'{buildingMeta('+var+'?.type).h}')
    old=pair("'+move+'>移動</button>'","'+y+'>移動</button>'")
    sub(old,old.replace('移動',"""'+(legacyTower("""+pair('b','t')+""")?'3×3にして再配置':'移動')+'"""))

    # Both the outside road and the square opening are painted by the normal terrain pass.
    old=pair("const palaces=state.buildings.filter(b=>b.type==='palace');","const palaces=Se.buildings.filter(b=>b.type==='palace');")
    sub(old,old+'const towerSurfaces=towerPavements('+pair('state','Se')+'.buildings);')
    old=pair("const kind=isPath(x,y)?roadSurface(x,y):isPond(x,y)?'pond':'grass';","const l=isPath(s,n)?roadSurface(s,n):isPond(s,n)?'pond':'grass';")
    sub(old,old.split('=')[0]+'=towerSurfaces.get(keyXY('+pair('x,y','s,n')+'))||('+old.split('=')[1][:-1]+');')
    sub(pair("hasLevelLot(getBuildingAt(tx, ty)?.type)","hasLevelLot(getBuildingAt(s,l)?.type)"),
        pair('towerRoadNeighbour(getBuildingAt(tx,ty),tx,ty)','towerRoadNeighbour(getBuildingAt(s,l),s,l)'))
    sub(pair('if(!b||!hasLevelLot(b.type))return null;','if(!n||!hasLevelLot(n.type))return null;'),
        pair('if(!b||smallTower(b)||!hasLevelLot(b.type))return null;','if(!n||smallTower(n)||!hasLevelLot(n.type))return null;'))
    old=pair('const facility=townFacilities1263.mapFrame(b.type','const facility=townFacilities1263.mapFrame(e.type')
    sub(old,pair('if(preview&&smallTower(b))towerGhostRoad(ctx,b);\n  const facility=smallTower(b)?compactTowerFrame(facing,level,false):townFacilities1263.mapFrame(b.type',
                 'if(o&&smallTower(e))towerGhostRoad(z,e);const facility=smallTower(e)?compactTowerFrame(t,n,false):townFacilities1263.mapFrame(e.type'))
    module=(HERE/'compact-tower.js').read_text().replace('__ART__',base64.b64encode((art_directory/'compact-atlas.webp').read_bytes()).decode()).replace('__LIGHT_BOUNDS__',(art_directory/'light-bounds.json').read_text())
    if compact:
        bindings={'state':'Se','meadowTerrain':'Bt','T':'P','placementFacing':'Nc','selectedBuilding':'Te','moveMode':'Ae'}
        module=re.sub(r'\b(?:'+'|'.join(bindings)+r')\b',lambda m:bindings[m[0]],module)
    # Decode the new sprite with the other startup assets, before timers can paint an uninitialised town.
    start=module.index('const compactTowerAtlas =')
    stop=module.index('const compactTowerFrames =',start)
    early=module[start:stop]
    module=module[:start]+module[stop:]
    opening="(async()=>{'use strict';"
    sub(opening,opening+'\n'+early)
    marker=pair('claimSave12556();\nconst didLoad=load();','claimSave12556();const Tu=load();')
    sub(marker,module+'\n'+marker)
    return source

if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('input',type=Path);cli.add_argument('output',type=Path)
    cli.add_argument('--art',type=Path,default=HERE/'runtime');cli.add_argument('--launcher',action='store_true')
    args=cli.parse_args();args.output.write_text(build(args.input.read_text(),args.art,args.launcher))
