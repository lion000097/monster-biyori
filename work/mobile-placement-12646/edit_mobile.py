from pathlib import Path
import sys,re,json,base64
source=Path(sys.argv[1]);original=source.read_text()
launcher=sys.argv[2]=='launcher'
s=original; changes=[]
def edit(old,new):
 global s
 assert s.count(old)==1,(old[:150],s.count(old))
 at=original.index(old);changes.append((at,at+len(old),new))
 s=s.replace(old,new,1)
css=Path('mobile.css').read_text()
bar=Path('bar.html').read_text()
edit('</head>',css+'</head>')
edit('</div></div><div class="map-nav">','</div></div>'+bar+'<div class="map-nav">')
js=Path('mobile.js').read_text()
symbols=dict(STATE='state',BUILD='buildMode',FACING='placementFacing',TAP='entranceTap1258',MEDIA='mobileMedia12521',PANE='mobilePane12521',GUIDE='guideStages')
if launcher:
 symbols=dict(STATE='Se',BUILD='Re',FACING='Nc',TAP='En',MEDIA='Md',PANE='wd',GUIDE='cd')
js=re.sub(r'\b(STATE|BUILD|FACING|TAP|MEDIA|PANE|GUIDE)\b',lambda m:symbols[m[0]],js)
marker='claimSave12556();const Tu=load();' if launcher else 'claimSave12556();\nconst didLoad=load();'
edit(marker,js+'\n'+marker)
if launcher:
 edit("Ce=s.y-d.y-V/(2*Be);limitCamera();Pe=null;renderUI(false)}","Ce=s.y-d.y-V/(2*Be);limitCamera();Pe=null;finishCameraZoom12646()}")
 edit('const u=d&&!f?l.offsetHeight+12:0;','const u=document.body.hasAttribute("data-mobile-build12646")?$(\'mobileBuildBar12646\').offsetHeight+7:d&&!f?l.offsetHeight+12:0;')
 edit('const s=$(\'buildMode\').offsetHeight;','const s=$(\'buildMode\').offsetHeight;')
 edit("!==n)$('facingFacilityName').textContent=n;for(const t of Hc)", "!==n)$('facingFacilityName').textContent=n;if(mobileCompactChoice12646()){syncEntranceRoadPicker1258(e);return}for(const t of Hc)")
 edit("for(const t of[xd,Sd,Ld,$('placementFacingDock'),$('buildMode')])", "for(const t of[xd,Sd,Ld,$('placementFacingDock'),$('buildMode'),$('mobileBuildBar12646')])")
else:
 edit('cameraY=anchor.y-delta.y-VH/(2*zoom);limitCamera();hover=null;renderUI(false);','cameraY=anchor.y-delta.y-VH/(2*zoom);limitCamera();hover=null;finishCameraZoom12646();')
 edit('const placementExtra=placement&&!wide?facing.offsetHeight+12:0;', 'const placementExtra=document.body.hasAttribute("data-mobile-build12646")?$(\'mobileBuildBar12646\').offsetHeight+7:placement&&!wide?facing.offsetHeight+12:0;')
 edit('  for (const choice of facingButtons) {','  if(mobileCompactChoice12646()){syncEntranceRoadPicker1258(target);return;}\n  for (const choice of facingButtons) {')
 edit("[mobileLayout12521,mobileSurface12521,mobileHeader12521,$('placementFacingDock'),$('buildMode')]", "[mobileLayout12521,mobileSurface12521,mobileHeader12521,$('placementFacingDock'),$('buildMode'),$('mobileBuildBar12646')]")
edit('起動と4倍速の引っかかりを軽減','スマホで建物を置きやすく')
assert s.count('1.26.45')==3
for m in re.finditer(re.escape('1.26.45'),original):changes.append((m.start(),m.end(),'1.26.46'))
s=s.replace('1.26.45','1.26.46')
for a,b,c in sorted(changes,reverse=True):original=original[:a]+c+original[b:]
assert original==s
out=Path('inner46.html' if launcher else 'web46.html')
out.write_text(s)
if launcher:
 original=source.read_text()
 Path('inner-edits.json').write_text(json.dumps([[len(original[:a].encode()),len(original[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in sorted(changes) if original[a:b]!=c],separators=(',',':')))
