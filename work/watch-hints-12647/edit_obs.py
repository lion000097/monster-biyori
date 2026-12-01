from pathlib import Path
import re,sys,json,base64
source=Path(sys.argv[1]);s=raw=source.read_text();launcher=sys.argv[2]=='launcher';changes=[]
def edit(old,new):
 global s
 assert s.count(old)==1,(old[:160],s.count(old))
 at=raw.index(old);changes.append((at,at+len(old),new));s=s.replace(old,new,1)
symbols=dict(STATE='state',CAT='B',ACTIVITIES='facilityActivities',TOWNACT='townSceneActors',TIMERS='monsterWalkTimers139',PLOTS='plotWalks',DETAIL='monsterDetails',CANVAS='canvas',FOLLOW='followedMonster',MEDIA='mobileMedia12521',MINX='MIN_X',MINY='MIN_Y',MAXX='W',MAXY='H',DRAWCTX='ctx',HOVER='hover',MOVE='moveMode',PLAYDECOR='playDecor')
if launcher: symbols.update(STATE='Se',CAT='Q',ACTIVITIES='tl',TOWNACT='Bf',TIMERS='el',PLOTS='Pc',DETAIL='sa',CANVAS='D',FOLLOW='Tt',MEDIA='Md',MINX='B',MINY='j',MAXX='T',MAXY='I',DRAWCTX='z',HOVER='Pe',MOVE='Ae')
def substitute(code):
 return re.sub(r'\b[A-Z][A-Z]+\b',lambda m:symbols.get(m[0],m[0]),code)
edit('</head>',Path('extra.css').read_text()+'</head>')
old='<div class="camera-toolbar"><span id="mapGestureHint">'
assert s.count(old)==1
edit('<span class="world-tag" id="tileTag">','<button type="button" id="stopWatch12647" class="small-button secondary" hidden>見守りを解除</button><span class="world-tag" id="tileTag">')
js=substitute(Path('watch.js').read_text()+Path('placement.js').read_text())
marker='claimSave12556();const Tu=load();' if launcher else 'claimSave12556();\nconst didLoad=load();'
edit(marker,js+'\n'+marker)
if launcher:
 edit("const h=u+(n&&e.preview&&En?' · 同じマスをもう一度タップで決定':'');","const h=placementStatus12647(e)||(u+(n&&e.preview&&En?' · 同じマスをもう一度タップで決定':''));")
 edit('drawEntranceRoadPreview1258(l,Nc,n);return}drawGroundLoop','drawEntranceRoadPreview1258(l,Nc,n);drawPlacementHints12647(l,n,u);return}drawGroundLoop')
else:
 edit("const text=detail+(visible&&target.preview&&entranceTap1258?' · 同じマスをもう一度タップで決定':'');","const text=placementStatus12647(target)||(detail+(visible&&target.preview&&entranceTap1258?' · 同じマスをもう一度タップで決定':''));")
 edit('drawEntranceRoadPreview1258(b,placementFacing,moving);return;\n  }\n  drawGroundLoop(hover','drawEntranceRoadPreview1258(b,placementFacing,moving);drawPlacementHints12647(b,moving,valid);return;\n  }\n  drawGroundLoop(hover')
edit('スマホで建物を置きやすく','仲間の行き先と建築の目印')
assert s.count('1.26.46')==3
for m in re.finditer(re.escape('1.26.46'),raw):changes.append((m.start(),m.end(),'1.26.47'))
s=s.replace('1.26.46','1.26.47')
expected=raw
for a,b,c in sorted(changes,reverse=True):expected=expected[:a]+c+expected[b:]
assert expected==s
Path('inner47.html' if launcher else 'web47.html').write_text(s)
if launcher:
 Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in sorted(changes)],separators=(',',':')))
