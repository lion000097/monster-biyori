from pathlib import Path
import base64,re,json,hashlib
from apply import HERE,one
BIND={'state':'Se','B':'Q','ctx':'z','T':'P','W':'T','H':'I','MIN_X':'B','MIN_Y':'j','townCatalog':'Z','townSceneRules':'Rf','townSceneActors':'Bf','townSceneSeconds':'Pf','townVenues':'Cf','townSceneRanch':'If','townScenePoll':'Gf','plotWalks':'Pc','mapPickItems':'Ot','pavingPrices':'k','worldAnimationMs':'hc','ranchActors124':'qs','ZONES':'ve','SPECIES':'J','shirogaoKind':'Mr','DEFAULT_PATH_KEYS':'la','DEFAULT_POND_KEYS':'ca','selectedBuilding':'Te','selectedMonster':'Ie','buildMode':'Re','moveMode':'Ae','hover':'Pe','clearMode':'Ee','terrainMode':'ua','cachedOverview':'Qn','tickAccum':'Fe','placementFacing':'Nc','facingLabels':'Fc','canvas':'D','VW':'U','VH':'V','zoom':'Be','SAVE_KEY':'F','meadowTerrain':'Bt'}
BIND.update({'greetings':'bl'})
def binding(text):
    # Only bind free identifier references. Preserve local variables and property names
    # for canvas utilities that declare their own canvas argument.
    text=text.replace('const read=canvas=>canvas.getContext','const read=plane=>plane.getContext')
    return re.sub(r'(?:(?<![.$])|(?<=\.\.\.))\b('+'|'.join(BIND)+r')\b',lambda m:BIND[m[1]],text)
def compact(html,qa=False,review=True):
    early=(HERE/'load-art.js').read_text().replace('__PROP_PNG__',base64.b64encode((HERE/'props.png').read_bytes()).decode())
    html=one(html,"(async()=>{'use strict';","(async()=>{'use strict';\n"+((HERE/'preview-store.js').read_text() if review else '')+'\n'+early)
    if review:
        # Bundle the official terrain and all authored movement frames for offline review.
        banks={}
        for version,name,checksum in [
            ('1.25.96','town-motion','6c2e0624b0445b59ee5ffa85cba775541c878252a19980f183a78924698b1a00'),
            ('1.25.98','citizen-walk','8c629941c1a069b0a1f9cfb1859036c4550fe709f23d5279913c593891c91a61'),
            ('1.26.1','town-terrain','e3c13cf63f9c300ddef417377cc8c350f8eeba241449715ad143703258611df7')]:
            path=HERE.parent/'research'/(name+'-'+version+'.js')
            raw=path.read_bytes()
            assert hashlib.sha256(raw).hexdigest()==checksum,path
            key,data=raw.decode().removeprefix('globalThis.').split('=',1)
            banks[key]=json.loads(data.strip().removesuffix(';'))
        mark='async function loadTownArtBank(e,t,n,o,i,s=installTownMotion){'
        html=one(html,mark,'const reviewTownBanks='+json.dumps(banks,separators=(',',':'))+';'+mark+'const bundled=reviewTownBanks[o];if(bundled&&i(bundled)){await s(bundled);return;}')
    html=one(html,'Object.assign(Z,quietPlaces);','Object.assign(Z,quietPlaces);\n'+binding((HERE/'catalog.js').read_text()))
    html=one(html,'!Object.hasOwn(Qt,e)&&!gardenCatalog[e]','!Object.hasOwn(Qt,e)&&!gardenCatalog[e]&&!playDecor[e]',2)
    html=one(html,"if(gardenCatalog[e.type])return '<div>'+t.w","if(gardenCatalog[e.type]||playDecor[e.type])return '<div>'+t.w")
    html=one(html,"function placementRoad130(e,t,n,o,i=null,placed=null){","function placementRoad130(e,t,n,o,i=null,placed=null){if(playDecor[e]?.waterSide)return bankFacesWater({type:e,x:t,y:n,facing:o});")
    html=one(html,"function missingFrontRoad(e,t,n,o,i=null){","function missingFrontRoad(e,t,n,o,i=null){if(playDecor[e]?.waterSide)return toast('矢印が池に接するように、岸辺に置いてね','error');")
    html=one(html,'function saveFacilityFacing(e,t){if(validFacing(e.facing)===t)return true;', "function saveFacilityFacing(e,t){if(validFacing(e.facing)===t)return true;if(playDecor[e.type]?.waterSide&&!bankFacesWater(e,t)){missingFrontRoad(e.type);return false;}")
    html=one(html,"return toast('この向きにするには、正面に道を敷いてね','error');","return playDecor[n.type]?.waterSide?missingFrontRoad(n.type):toast('この向きにするには、正面に道を敷いてね','error');")
    html=one(html,"function drawEntranceRoadPreview1258(e,t,n=null){","function drawEntranceRoadPreview1258(e,t,n=null){if(playDecor[e.type]?.waterSide){drawBankGuide(e,t);return;}")
    html=one(html,"const u=!n?'':l?'正面の道は不要'","const u=!n?'':playDecor[e.type]?.waterSide?(i?(bankFacesWater(i,d)?'水側が池に接しています':'矢印の先に池が必要です'):'水側の矢印を池に向けてね'):l?'正面の道は不要'")
    html=one(html,"const o=i&&!l?entranceRoadPreview1258(i,n,s):null;","const o=i&&playDecor[e.type]?.waterSide?{status:bankFacesWater(i,n)?'connected':'missing',text:bankFacesWater(i,n)?'水側が池に接しています':'この向きに池が必要'}:i&&!l?entranceRoadPreview1258(i,n,s):null;")
    html=one(html,"if(!v&&M>Se.coins)v='お金が足りません';","if(!v&&bankLosesWater(n,g.map(t=>t.key)))v='岸辺の装飾の水側に池を1マス以上残してね';if(!v&&M>Se.coins)v='お金が足りません';")
    html=one(html,"putTerrain=function(e,t,n){if(!Number.isInteger(t)","putTerrain=function(e,t,n){if(bankLosesWater(e,[keyXY(t,n)]))return toast('岸辺の装飾の水側に池を1マス以上残してね','error');if(!Number.isInteger(t)")
    html=one(html,"const facility=smallTower(e)?compactTowerFrame(t,n,false)","if(playDecor[e.type]){z.drawImage(playFrame(e.type,t),f.x,f.y,f.w,f.h);return;}const facility=smallTower(e)?compactTowerFrame(t,n,false)")
    html=one(html,"w.push(t);if(t.type==='roseArch250')","w.push(t);if(playDecor[t.type]){playQueue(t,y);continue;}if(t.type==='roseArch250')")
    html=one(html,"if(h&&h.site.type!=='worldtree'){const e=h.site.type==='onsen130'","if(h&&h.site.type!=='worldtree'&&!playDecor[h.site.type]){const e=h.site.type==='onsen130'")
    html=one(html,"if(n.type==='tradePost'){if(t&&!o.merchant","if(playDecor[n.type]){stepPlaySite(o,e,t);continue;}if(n.type==='tradePost'){if(t&&!o.merchant")
    html=one(html,"function townMemberPose(e,t){const n=Bf.get(e);","function townMemberPose(e,t){const n=Bf.get(e);if(n&&playDecor[n.venue.site.type])return playPose(n);")
    html=one(html,"delete t.facilityDoor}}function plotUsable","if(playSavedActs.has(t.act))t.act='🐾 おさんぽ';delete t.facilityDoor}}function plotUsable")
    html=one(html,'function plotUsable(e){','function plotUsable(e){if(e.swims)return pondLeaseValid(e);')
    html=one(html,'function cancelPlotWalk(e){const t=Pc.get(e);if(!t)return;', 'function cancelPlotWalk(e){const t=Pc.get(e);if(!t)return;if(t.swims){releasePondLease(e,t);return;}')
    html=one(html,'function settleResident(e){','function settleResident(e){if(keepFishInPond(e))return true;')
    html=one(html,'if(!Se.guests.includes(n)&&!settleResident(n))continue;','if(stepIdlePondFish(n,e))continue;if(!Se.guests.includes(n)&&!settleResident(n))continue;')
    html=one(html,'drawMapCharacter12522(oe,ae,re,m,R,se);','if(!drawPondFish(e,oe,ae,re,m,R,se))drawMapCharacter12522(oe,ae,re,m,R,se);')
    html=one(html,'const te=townMemberPose(e,m);','const te=giftGesture(e)||townMemberPose(e,m);')
    html=one(html,'...Se.buildings.map(e=>(Q[e.type]||{unlock:1}).unlock)','...Se.buildings.map(e=>playDecor[e.type]?1:(Q[e.type]||{unlock:1}).unlock)')
    html=one(html,"y.push({depth:w,draw:()=>h?.site.type==='musicHall'","y.push({depth:companionActorDepth(u,w),draw:()=>h?.site.type==='musicHall'")
    html=one(html,'function moveActorsOutOfWalls191(){for(const e of[...Se.monsters||[],...Se.staff||[],...Se.guests||[]]){','function moveActorsOutOfWalls191(){for(const e of[...Se.monsters||[],...Se.staff||[],...Se.guests||[]]){if(keepFishInPond(e))continue;')
    art=binding((HERE/'depiction.js').read_text()+'\n'+(HERE/'effects.js').read_text()).replace('__PROP_RECTS__',(HERE/'props.json').read_text()).replace('__PROP_PNG__',base64.b64encode((HERE/'props.png').read_bytes()).decode())
    script=art+'\n'+binding((HERE/'visits.js').read_text())+'\n'+binding((HERE/'performers.js').read_text())+'\n'+binding((HERE/'edits.js').read_text())
    html=one(html,'claimSave12556();const Tu=',script+'\nclaimSave12556();const Tu=')
    if not review:return html
    end='if(Tu&&maySave12556()&&localStorage.getItem(F)===null)save(true)'
    api=(HERE/'qa-api.js').read_text()
    # Shorthand properties on the temporary test object retain their descriptive keys.
    for k in ['B','DEFAULT_POND_KEYS']:
        api=api.replace(','+k+',',','+k+':'+BIND[k]+',') if k!='B' else api.replace('},B,','},"B":Q,')
    api=api.replace('get state()', 'get ["state"]()').replace('DEFAULT_POND_KEYS:ca','"DEFAULT_POND_KEYS":ca')
    proof=binding(api).replace('get ["Se"]()','get ["state"]()').replace('"Q":Q','"B":Q').replace('"ca":ca','"DEFAULT_POND_KEYS":ca')
    html=one(html,end,end+';\n'+binding((HERE/'review.js').read_text())+ ('\n'+proof if qa else '')+'\n')
    return html.replace('1.26.28','1.26.30 確認版').replace('まもの大劇場を宮殿風に改装</footer>','モンスターが遊ぶ装飾6種</footer>')
if __name__=='__main__':
 s=(HERE.parent/'research/launcher-original.html').read_text()
 (HERE/'compact-test.html').write_text(compact(s,True))
 (HERE/'compact-review.html').write_text(compact(s))
