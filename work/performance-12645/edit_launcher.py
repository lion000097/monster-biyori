from pathlib import Path
import re,base64,json
s=original=Path('inner44.html').read_text()
changes=[]
def edit(old,new):
 global s
 assert s.count(old)==1,(old[:140],s.count(old))
 at=original.index(old)
 changes.append((at,at+len(old),new))
 s=s.replace(old,new,1)
for a,v in [('woodlandGallerySheet','woodland'),('gardenPlayLawnTexture','gardenLawn'),('gardenPlayLawnOffline','gardenOffline'),('playSheet','play'),('compactTowerAtlas','tower')]:
 edit(f'await {a}.decode();',f'const {v}Ready12645={a}.decode();')
edit('const nurseryAndFountainViews = await (async () => {','const nurseryReady12645 = (async () => {')
edit('await courtyardArt.load();','const courtyardReady12645=courtyardArt.load();')
edit('await Promise.all(Object.values(mf).map(async bank => {','const restoredReady12645=Promise.all(Object.values(mf).map(async bank => {')
edit('const n=new Map;await Promise.all([t.decode().catch(()=>{})','const n=new Map;const signsReady12645=Promise.all([t.decode().catch(()=>{})')
edit('const g=stageOriginals12590().catch(()=>null);','const firstArtReady12645=Promise.all([nurseryReady12645,woodlandReady12645,gardenLawnReady12645,gardenOfflineReady12645,playReady12645,courtyardReady12645,towerReady12645,restoredReady12645,signsReady12645]);const g=stageOriginals12590().catch(()=>null);')
edit('await Promise.all(Object.entries(o).map(async([e,[t,n]])=>{if(!l[e])','const axisReady12645=Promise.all(Object.entries(o).map(async([e,[t,n]])=>{if(!l[e])')
edit('function axisSprite(e,t,n=0,o={}){','const [preparedArt12645]=await Promise.all([firstArtReady12645,axisReady12645]);const [nurseryAndFountainViews]=preparedArt12645;\nfunction axisSprite(e,t,n=0,o={}){')
edit('await Promise.all(Object.values(bridgeAtlas).map(art=>art.image.decode()));','const bridgeReady12645=Promise.all(Object.values(bridgeAtlas).map(art=>art.image.decode()));')
edit('let Bt=await loadMeadowTerrain(','const meadowReady12645=loadMeadowTerrain(')
i=s.index('const meadowReady12645='); j=s.index('\n',i)
extra='\nlet [Bt]=await Promise.all([meadowReady12645,bridgeReady12645]);'
k=original.index('\n',original.index('let Bt=await loadMeadowTerrain('))
changes.append((k,k,extra))
s=s[:j]+extra+s[j:]
i=s.index("function paintVillageCanvases(e=$('tabBody'))"); j=s.index('Tl.onload',i)
edit(s[i:j],Path('thumbnails.js').read_text())
edit('for(let i_$43=0;i_$43<steps;i_$43++)stepActors(step*speed/steps);\n   stepPostRainHops(step*speed);','gu.run(()=>{\n    for(let i_$43=0;i_$43<steps;i_$43++)stepActors(step*speed/steps);\n    stepPostRainHops(step*speed);\n   },[]);')
edit('stepActors=scoped(stepActors);drawWorld=scoped(drawWorld);pathTo=scoped(pathTo);','stepActors=scoped(stepActors);drawWorld=scoped(drawWorld);pathTo=scoped(pathTo);visitorEntry101=scoped(visitorEntry101);')
edit('ensureAtlasSeen137();refreshDuty12543(1);renderUI(true);mobileSizeViewport12521();','ensureAtlasSeen137();gu.run(()=>refreshDuty12543(1),[]);renderUI(true);mobileSizeViewport12521();')
assert s.count('1.26.44')==3
for m in re.finditer(re.escape('1.26.44'),original): changes.append((m.start(),m.end(),'1.26.45'))
s=s.replace('1.26.44','1.26.45')
edit('橋の配置操作と街の表示を改善','起動と4倍速の引っかかりを軽減')
changes.sort()
check=original
for a,b,c in reversed(changes):check=check[:a]+c+check[b:]
assert check==s
Path('inner-edits.json').write_text(json.dumps([[len(original[:a].encode()),len(original[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
Path('inner45.html').write_text(s)
