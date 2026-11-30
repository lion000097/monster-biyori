from pathlib import Path
import base64
from hashlib import sha256
HERE=Path(__file__).resolve().parent

def one(html,old,new,count=1):
    actual=html.count(old)
    if actual!=count:raise ValueError(f'{old[:110]} matched {actual}, expected {count}')
    return html.replace(old,new)

def integrate(html):
    start="(async()=>{'use strict';"
    early=(HERE/'load-art.js').read_text().replace('__PROP_PNG__',base64.b64encode((HERE/'props.png').read_bytes()).decode())
    html=one(html,start,start+'\n'+early)
    html=one(html,'for(const [id,spec] of Object.entries(townCatalog)){\n  B[id]',(HERE/'catalog.js').read_text()+'\nfor(const [id,spec] of Object.entries(townCatalog)){\n  B[id]')
    # Placing these optional ornaments must not award gold, XP, fame, or a building milestone.
    html=one(html,'!Object.hasOwn(borderDecor,type)&&!gardenCatalog[type]', '!Object.hasOwn(borderDecor,type)&&!gardenCatalog[type]&&!playDecor[type]',2)
    html=one(html,"if(gardenCatalog[b.type])return '<div>'+spec.w","if(gardenCatalog[b.type]||playDecor[b.type])return '<div>'+spec.w")
    html=one(html,"function placementRoad130(type,x,y,direction,moving=null,placed=null) {","function placementRoad130(type,x,y,direction,moving=null,placed=null) {\n  if(playDecor[type]?.waterSide)return bankFacesWater({type,x,y,facing:direction});")
    html=one(html,"function missingFrontRoad(type, x, y, facing, movingTree = null) {","function missingFrontRoad(type, x, y, facing, movingTree = null) {\n  if(playDecor[type]?.waterSide)return toast('矢印が池に接するように、岸辺に置いてね','error');")
    html=one(html,"if (validFacing(building.facing) === direction) return true;","if (validFacing(building.facing) === direction) return true;\n  if(playDecor[building.type]?.waterSide&&!bankFacesWater(building,direction)){missingFrontRoad(building.type);return false;}")
    html=one(html,"return toast('この向きにするには、正面に道を敷いてね','error');","return playDecor[b.type]?.waterSide?missingFrontRoad(b.type):toast('この向きにするには、正面に道を敷いてね','error');")
    html=one(html,"function drawEntranceRoadPreview1258(b,facing,moving=null) {","function drawEntranceRoadPreview1258(b,facing,moving=null) {\n  if(playDecor[b.type]?.waterSide){drawBankGuide(b,facing);return;}")
    html=one(html,"const detail=!visible?'':optional?", "const detail=!visible?'':playDecor[target.type]?.waterSide?(b?(bankFacesWater(b,active)?'水側が池に接しています':'矢印の先に池が必要です'):'水側の矢印を池に向けてね'):optional?")
    html=one(html,"const info=b&&!optional?entranceRoadPreview1258(b,direction,moving):null;","const info=b&&playDecor[target.type]?.waterSide?{status:bankFacesWater(b,direction)?'connected':'missing',text:bankFacesWater(b,direction)?'水側が池に接しています':'この向きに池が必要'}:b&&!optional?entranceRoadPreview1258(b,direction,moving):null;")
    html=one(html,"if(!error&&gold>state.coins)error='お金が足りません';","if(!error&&bankLosesWater(mode,after.map(t=>t.key)))error='岸辺の装飾の水側に池を1マス以上残してね';\n if(!error&&gold>state.coins)error='お金が足りません';")
    html=one(html,"const terrainBeforeRoads=putTerrain;\nputTerrain=function(mode,x,y){","const terrainBeforeRoads=putTerrain;\nputTerrain=function(mode,x,y){\n if(bankLosesWater(mode,[keyXY(x,y)]))return toast('岸辺の装飾の水側に池を1マス以上残してね','error');")
    html=one(html,"const facility=smallTower(b)?compactTowerFrame(facing,level,false)","if(playDecor[b.type]){ctx.drawImage(playFrame(b.type,facing),rect.x,rect.y,rect.w,rect.h);return;}\n  const facility=smallTower(b)?compactTowerFrame(facing,level,false)")
    html=one(html,"visibleLots.push(b);\n    if(b.type==='roseArch250')","visibleLots.push(b);\n    if(playDecor[b.type]){playQueue(b,objects);continue;}\n    if(b.type==='roseArch250')")
    html=one(html,"if(visit&&visit.site.type!=='worldtree'){\n      const inBathLot", "if(visit&&visit.site.type!=='worldtree'&&!playDecor[visit.site.type]){\n      const inBathLot")
    html=one(html,"if(site.type==='tradePost'){\n      if(poll&&!v.merchant","if(playDecor[site.type]){stepPlaySite(v,dt,poll);continue;}\n    if(site.type==='tradePost'){\n      if(poll&&!v.merchant")
    html=one(html,"if(!m||m.phase!=='use')return null;\n  const v=m.venue,t=m.stay,type=v.site.type,sway=", "if(m&&playDecor[m.venue.site.type])return playPose(m);\n  if(!m||m.phase!=='use')return null;\n  const v=m.venue,t=m.stay,type=v.site.type,sway=")
    html=one(html,"    delete a.facilityDoor;\n  }\n}\nfunction plotUsable", "    if(playSavedActs.has(a.act))a.act='🐾 おさんぽ';\n    delete a.facilityDoor;\n  }\n}\nfunction plotUsable")
    html=one(html,'function plotUsable(v){','function plotUsable(v){\n  if(v.swims)return pondLeaseValid(v);')
    html=one(html,'  const [x,y]=walk.door;','  if(walk.swims){releasePondLease(actor,walk);return;}\n  const [x,y]=walk.door;')
    html=one(html,'if(!state.guests.includes(a)&&!settleResident(a))continue;','if(stepIdlePondFish(a,dt))continue;\n    if(!state.guests.includes(a)&&!settleResident(a))continue;')
    html=one(html,'function settleResident(a){','function settleResident(a){\n if(keepFishInPond(a))return true;')
    html=one(html,'  drawMapCharacter12522(art,left,top,size,height,flipped);','  if(!drawPondFish(o,art,left,top,size,height,flipped))drawMapCharacter12522(art,left,top,size,height,flipped);')
    html=one(html,'  const townPose=townMemberPose(o,size);','  const townPose=giftGesture(o)||townMemberPose(o,size);')
    html=one(html,'...state.buildings.map(b=>(B[b.type]||{unlock:1}).unlock)','...state.buildings.map(b=>playDecor[b.type]?1:(B[b.type]||{unlock:1}).unlock)')
    html=one(html,"objects.push({depth,draw:()=>visit?.site.type==='musicHall'", "objects.push({depth:companionActorDepth(o,depth),draw:()=>visit?.site.type==='musicHall'")
    html=one(html,"function moveActorsOutOfWalls191(){\n  for(const a of [...(state.monsters||[]),...(state.staff||[]),...(state.guests||[])]){","function moveActorsOutOfWalls191(){\n  for(const a of [...(state.monsters||[]),...(state.staff||[]),...(state.guests||[])]){\n    if(keepFishInPond(a))continue;")
    # All code above runs after the original initializers. The same changes apply to both game programs.
    art=((HERE/'depiction.js').read_text()+'\n'+(HERE/'effects.js').read_text()).replace('__PROP_RECTS__',(HERE/'props.json').read_text()).replace('__PROP_PNG__',base64.b64encode((HERE/'props.png').read_bytes()).decode())
    html=one(html,'\nclaimSave12556();\nconst didLoad', '\n'+art+'\n'+(HERE/'visits.js').read_text()+'\n'+(HERE/'performers.js').read_text()+'\n'+(HERE/'edits.js').read_text()+'\nclaimSave12556();\nconst didLoad')
    return html

def preview(html,debug=False):
    html=one(html,"(async()=>{'use strict';","(async()=>{'use strict';\n"+(HERE/'preview-store.js').read_text())
    html=html.replace('1.26.28','1.26.30 確認版')
    html=one(html,'まもの大劇場を宮殿風に改装</footer>','モンスターが遊ぶ装飾6種</footer>')
    at='if(didLoad&&maySave12556()&&localStorage.getItem(SAVE_KEY)===null)save(true);'
    return one(html,at,at+'\n'+(HERE/'review.js').read_text()+ ('\n'+(HERE/'qa-api.js').read_text() if debug else ''))

if __name__=='__main__':
    orig=(HERE.parent/'本編/game.html').read_text()
    common=integrate(orig)
    (HERE/'test.html').write_text(preview(common,True))
    (HERE.parent/'outputs/確認用の街.html').write_text(preview(common))
