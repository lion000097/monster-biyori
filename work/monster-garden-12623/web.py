"""Apply the approved garden patch to the browser edition."""
from pathlib import Path
import base64

src=Path(__file__).resolve().parent/"src"
def apply(source):
 def sub(old,new,n=1):
  nonlocal source
  assert source.count(old)==n,(old,source.count(old));source=source.replace(old,new)
 sub('Object.assign(townCatalog,quietPlaces);','Object.assign(townCatalog,quietPlaces);\n'+(src/'catalog.js').read_text())
 sub('if(!Object.hasOwn(borderDecor,type)){\n  state.metrics.build++;','if(!Object.hasOwn(borderDecor,type)&&!gardenCatalog[type]){\n  state.metrics.build++;',2)
 sub("if(type==='tower'&&length===3&&i!==1)continue;","if(type==='monsterGarden'&&i!==Math.floor(gardenAlong(facing)*4))continue;\n    if(type==='tower'&&length===3&&i!==1)continue;")
 sub('function drawGateMarker(b,facing,connected=null,along=.5) {','function drawGateMarker(b,facing,connected=null,along=b.type===\'monsterGarden\'?gardenAlong(facing):.5) {')
 sub('frontPoint(b.type,b.x,b.y,d,.5,.50,legacyTower(b)?buildingOf(b):buildingMeta(b.type,d))',"frontPoint(b.type,b.x,b.y,d,b.type==='monsterGarden'?gardenAlong(d):.5,.50,legacyTower(b)?buildingOf(b):buildingMeta(b.type,d))")
 sub('  courtyardArt.appendSurfaces(buildings,surfaces);',"  for(const b of buildings)if(b.type==='monsterGarden'){const kind=gardenRoadKind(b);for(const d of [0,1])surfaces.set(keyXY(...gardenCell(b,d)),kind);}\n  courtyardArt.appendSurfaces(buildings,surfaces);")
 sub('function towerRoadNeighbour(b,x,y) {',"function towerRoadNeighbour(b,x,y) {\n  if(gardenRoadGhost&&gardenRoadAt(gardenRoadGhost,x,y))return true;\n  if(b?.type==='monsterGarden')return gardenRoadAt(b,x,y);")
 sub('  if(preview&&smallTower(b))towerGhostRoad(ctx,b);',"  if(preview&&b.type==='monsterGarden')gardenGhostRoad({...b,facing});\n  if(preview&&smallTower(b))towerGhostRoad(ctx,b);")
 sub('  const art=quietArt.map(b,facing,preview)', '  const art=gardenMapFrame(b,facing,preview)||quietArt.map(b,facing,preview)')
 sub('  if(lamp)streetLampHalo(ctx,rect,lamp);',"  if(gardenCatalog[b.type]&&!preview)gardenEmission(b,art,rect);\n  if(lamp)streetLampHalo(ctx,rect,lamp);")
 sub('  drawPostRainPuddles({minX,minY,maxX,maxY,left,top,right,bottom});',"  if(gardenNight())for(const b of state.buildings){if(b.type!=='palaceFootlight'||b.x<minX||b.x>maxX||b.y<minY||b.y>maxY)continue;const p=projectGround(b.x+.5,b.y+.5);gardenHalo(ctx,p.x,p.y+1); }\n  drawPostRainPuddles({minX,minY,maxX,maxY,left,top,right,bottom});")
 sub('  ctx.drawImage(lamp?lamp.art:art,rect.x,rect.y,rect.w,rect.h);','  ctx.drawImage(lamp?lamp.art:art,rect.x,rect.y,rect.w,rect.h);\n  gardenExtras(b,rect,facing,preview);')
 sub('if(!quietPlaces[b.type]&&townCatalog[b.type])townLotEffects','if(!gardenCatalog[b.type]&&!quietPlaces[b.type]&&townCatalog[b.type])townLotEffects')
 sub('objects.push({depth:b.x+b.y+(m.w+m.h)/2,draw(){\n      drawLot',"objects.push({depth:b.x+b.y+(b.type==='monsterGarden'?.01:(m.w+m.h)/2),draw(){\n      drawLot")
 sub("function quietEdgeVisit(type){return type==='birdRestBranch'", "function quietEdgeVisit(type){return (gardenCatalog[type]&&type!=='monsterGarden')||type==='birdRestBranch'")
 sub('function townActorAvailable(actor,kind,site){',"function townActorAvailable(actor,kind,site){\n  if(gardenCatalog[site.type]&&(kind!=='monster'||actor.path?.length||actor.jobTarget211||actor.jobTask212||!ranchMonsterFree124(actor)))return false;")
 sub("  if(type==='tradePost'&&v.merchant?.phase!=='stall')return;", "  if(gardenVisitRules[type]){startGardenVisit(v);return;}\n  if(type==='tradePost'&&v.merchant?.phase!=='stall')return;")
 sub('  if(quietRules[site.type]){quietEnter(m,walk);return true;}','  if(gardenVisitRules[site.type]){enterGarden(m,walk);return true;}\n  if(quietRules[site.type]){quietEnter(m,walk);return true;}')
 sub('  if(m.slide&&walkPlotLeg(actor,m.slide,dt*.42))m.slide=null;', '  if(gardenVisitRules[type]&&gardenUse(m,dt))return;\n  if(m.slide&&walkPlotLeg(actor,m.slide,dt*.42))m.slide=null;')
 sub('  if(quietRules[type])return quietPose(actor,size,m);','  if(gardenVisitRules[type])return gardenPose(m);\n  if(quietRules[type])return quietPose(actor,size,m);')
 sub('return !!quietRules[walk.site.type]||',"return !!gardenCatalog[walk.site.type]||!!quietRules[walk.site.type]||")
 sub("      if(isTree)html=festivalPanel();","      if(isTree)html=festivalPanel();\n      if(b.type==='monsterGarden')html=gardenPanel();")
 sub('  if(!spec)return \'\';\n  const rows=[spec.w+',"  if(!spec)return '';\n  if(gardenCatalog[b.type])return '<div>'+spec.w+'×'+spec.h+'マス ・ '+(b.type==='monsterGarden'?'最大1軒 ・ 建設50万G':'設置上限なし')+'</div><div>'+esc(spec.desc)+'</div>';\n  const rows=[spec.w+")
 sub('</head>', '<style>.garden-purchases{display:grid;gap:.55em}.garden-purchases p{margin:.2em 0}.garden-purchases small{display:block;margin:.2em 0;color:#52655c}.garden-purchases button{width:100%;text-align:left}</style>\n</head>')
 draw=(src/'drawing.js').read_text().replace('__ART_JSON__',(src/'art.json').read_text()).replace('__ART_URI__','data:image/webp;base64,'+base64.b64encode((src/'garden-atlas.webp').read_bytes()).decode());end='claimSave12556();\nconst didLoad=load();';sub(end,(src/'visits.js').read_text()+'\n'+draw+'\n'+end)
 return source
