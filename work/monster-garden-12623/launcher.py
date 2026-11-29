"""Attach the garden to the existing compact edition's own game and save bindings."""
from pathlib import Path
import base64
import json
import re

SRC = Path(__file__).resolve().parent / 'src'
BINDINGS = {
    'state': 'Se', 'ctx': 'z', 'B': 'Q', 'T': 'P', 'townCatalog': 'Z',
    'specialNames': 'Vc', 'menuBuilding': 'Xc', 'townSceneRules': 'Rf',
    'townSceneActs': 'Af', 'townSceneSeconds': 'Pf', 'worldAnimationMs': 'hc',
    'meadowTerrain': 'Bt',
}

def bind(code):
    pattern = r'\b(?:' + '|'.join(BINDINGS) + r')\b'
    return re.sub(pattern, lambda match: BINDINGS[match[0]], code)

def once(source, match, replacement, count=1):
    if source.count(match) != count:
        raise ValueError('Launcher source differs near '+match[:100])
    return source.replace(match, replacement)

def patch(source, bank):
    catalog = bind((SRC/'catalog.js').read_text())
    pairs = [
        ('Object.assign(Z,quietPlaces);','Object.assign(Z,quietPlaces);\n'+catalog+'\n',1),
        ('if(!Object.hasOwn(Qt,e)){Se.metrics.build++','if(!Object.hasOwn(Qt,e)&&!gardenCatalog[e]){Se.metrics.build++',2),
        ("if(e==='tower'&&d===3&&s!==1)continue;", "if(e==='monsterGarden'&&s!==Math.floor(gardenAlong(o)*4))continue;if(e==='tower'&&d===3&&s!==1)continue;",1),
        ('function drawGateMarker(e,t,n=null,o=.5)',"function drawGateMarker(e,t,n=null,o=e.type==='monsterGarden'?gardenAlong(t):.5)",1),
        ('frontPoint(e.type,e.x,e.y,i,.5,.50,legacyTower(e)?buildingOf(e):buildingMeta(e.type,i))',"frontPoint(e.type,e.x,e.y,i,e.type==='monsterGarden'?gardenAlong(i):.5,.50,legacyTower(e)?buildingOf(e):buildingMeta(e.type,i))",1),
        ('  courtyardArt.appendSurfaces(buildings,surfaces);', "  for(const b of buildings)if(b.type==='monsterGarden'){const kind=gardenRoadKind(b);for(const d of [0,1])surfaces.set(keyXY(...gardenCell(b,d)),kind);}\n  courtyardArt.appendSurfaces(buildings,surfaces);",1),
        ('function towerRoadNeighbour(b,x,y) {',"function towerRoadNeighbour(b,x,y) {\n  if(gardenRoadGhost&&gardenRoadAt(gardenRoadGhost,x,y))return true;\n  if(b?.type==='monsterGarden')return gardenRoadAt(b,x,y);",1),
        ('if(o&&smallTower(e))towerGhostRoad(z,e);',"if(o&&e.type==='monsterGarden')gardenGhostRoad({...e,facing:t});if(o&&smallTower(e))towerGhostRoad(z,e);",1),
        ('const m=quietArt.map(e,t,o)', 'const m=gardenMapFrame(e,t,o)||quietArt.map(e,t,o)',1),
        ('if(lamp)streetLampHalo(z,f,lamp);','if(gardenCatalog[e.type]&&!o)gardenEmission(e,m,f);if(lamp)streetLampHalo(z,f,lamp);',1),
        ('z.drawImage(lamp?lamp.art:m,f.x,f.y,f.w,f.h);','z.drawImage(lamp?lamp.art:m,f.x,f.y,f.w,f.h);gardenExtras(e,f,t,o);',1),
        ('drawPostRainPuddles({minX:f,minY:u,maxX:h,maxY:m,left:n,top:o,right:i,bottom:s});',
         "if(gardenNight())for(const b of Se.buildings){if(b.type!=='palaceFootlight'||b.x<f||b.x>h||b.y<u||b.y>m)continue;const p=projectGround(b.x+.5,b.y+.5);gardenHalo(z,p.x,p.y+1);}drawPostRainPuddles({minX:f,minY:u,maxX:h,maxY:m,left:n,top:o,right:i,bottom:s});",1),
        ('if(!quietPlaces[e.type]&&Z[e.type])townLotEffects','if(!gardenCatalog[e.type]&&!quietPlaces[e.type]&&Z[e.type])townLotEffects',1),
        ('y.push({depth:t.x+t.y+(l.w+l.h)/2,draw(){drawLot(t,t.facing', "y.push({depth:t.x+t.y+(t.type==='monsterGarden'?.01:(l.w+l.h)/2),draw(){drawLot(t,t.facing",1),
        ("function quietEdgeVisit(type){return type==='birdRestBranch'", "function quietEdgeVisit(type){return (gardenCatalog[type]&&type!=='monsterGarden')||type==='birdRestBranch'",1),
        ('function townActorAvailable(e,t,n){',"function townActorAvailable(e,t,n){if(gardenCatalog[n.type]&&(t!=='monster'||e.path?.length||e.jobTarget211||e.jobTask212||!ranchMonsterFree124(e)))return false;",1),
        ("if(n==='tradePost'&&e.merchant?.phase!=='stall')return;", "if(gardenVisitRules[n]){startGardenVisit(e);return;}if(n==='tradePost'&&e.merchant?.phase!=='stall')return;",1),
        ('if(quietRules[t.type]){quietEnter(e,o);return true}', 'if(gardenVisitRules[t.type]){enterGarden(e,o);return true}if(quietRules[t.type]){quietEnter(e,o);return true}',1),
        ('if(e.slide&&walkPlotLeg(n,e.slide,t*.42))e.slide=null;', 'if(gardenVisitRules[s]&&gardenUse(e,t))return;if(e.slide&&walkPlotLeg(n,e.slide,t*.42))e.slide=null;',1),
        ('if(quietRules[s])return quietPose(e,t,n);','if(gardenVisitRules[s])return gardenPose(n);if(quietRules[s])return quietPose(e,t,n);',1),
        ('return !!quietRules[e.site.type]||', 'return !!gardenCatalog[e.site.type]||!!quietRules[e.site.type]||',1),
        ('if(i)e=festivalPanel();',"if(i)e=festivalPanel();if(t.type==='monsterGarden')e=gardenPanel();",1),
        ("function townBuildingInfo(e){const t=Z[e.type];if(!t)return'';", "function townBuildingInfo(e){const t=Z[e.type];if(!t)return'';if(gardenCatalog[e.type])return '<div>'+t.w+'×'+t.h+'マス ・ '+(e.type==='monsterGarden'?'最大1軒 ・ 建設50万G':'設置上限なし')+'</div><div>'+esc(t.desc)+'</div>';",1),
    ]
    for old, new, count in pairs:
        source = once(source, old, new, count)
    css = '.garden-purchases{display:grid;gap:.55em}.garden-purchases p{margin:.2em 0}.garden-purchases small{display:block;margin:.2em 0;color:#52655c}.garden-purchases button{width:100%;text-align:left}'
    source=once(source,'</head>','<style>'+css+'</style>\n</head>')
    draw=bind((SRC/'drawing.js').read_text())
    # The zip ships the approved native atlas next to game.html. The updater uses
    # the same version-pinned bank and its existing offline cache.
    draw=once(draw,'const gardenSheet=new Image();','const gardenSheet=new Image();\nlet gardenFullSheet=null;')
    draw=once(draw,'if(!gardenSheet.complete||!gardenSheet.naturalWidth)return null;','const sheet=gardenFullSheet||gardenSheet;\n  if(!sheet.complete||!sheet.naturalWidth)return null;')
    draw=once(draw,'g.drawImage(gardenSheet,x,y,w,h,dx,dy,w,h)','g.drawImage(sheet,x,y,w,h,dx,dy,w,h)')
    compact='data:image/webp;base64,'+base64.b64encode((SRC/'launcher-base.webp').read_bytes()).decode()
    draw=draw.replace('__ART_JSON__',(SRC/'art.json').read_text()).replace('__ART_URI__',compact)
    loadbank="""
loadTownArtBank(__BANK_ARGS__,v=>typeof v==='string'&&v.startsWith('data:image/webp;base64,'),async uri=>{
  const sheet=new Image();sheet.src=uri;
  try{await sheet.decode();}catch{return;}
  gardenFullSheet=sheet;gardenFrames.clear();gardenHalos.clear();gardenEmissions.clear();
  paintVillageCanvases();renderFacingPicker();
}).catch(()=>{});
"""
    loadbank=loadbank.replace('__BANK_ARGS__',','.join(map(json.dumps,bank)))
    anchor='claimSave12556();const Tu=load();'
    return once(source,anchor,bind((SRC/'visits.js').read_text())+'\n'+draw+'\n'+loadbank+'\n'+anchor)
