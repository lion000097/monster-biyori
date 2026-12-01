from pathlib import Path
import re,sys,json,base64
raw=Path(sys.argv[1]).read_text()
launcher=sys.argv[2]=='launcher'
changes=[]
def edit(old,new):
 assert raw.count(old)==1,(old[:150],raw.count(old))
 a=raw.index(old)
 changes.append((a,a+len(old),new))
actor='o_$43' if launcher else 'o'
ranch='Se' if launcher else 'state'
clock='hc' if launcher else 'worldAnimationMs'
marker='const townRoofCues=new WeakMap();'
rooms=Path(__file__).with_name('rooms.js').read_text()
edit(marker,rooms.replace('ACTIVITIES','tl' if launcher else 'facilityActivities')+'\n'+marker)
old=f"""    if(townHiddenVisitor({actor},visit)){{
      if(visit.site.type==='theater')occupiedRooms.set(visit.site,'🎭');
      if(visit.site.type==='restaurant'&&source==={ranch}.guests)occupiedRooms.set(visit.site,'🍚');
      continue;
    }}
"""
new=f"""    const roofCue12652=roofRoomCue12652({actor},visit);
    if(roofCue12652){{
      addRoofRoomCue12652(occupiedRooms,visit.site,roofCue12652);
      if({actor}.indoorRest&&bedroomLightIsAwake({actor},visit,{clock}))awakeBedrooms.add(visit.site);
      continue;
    }}
"""
edit(old,new)
duty=f"    if(source==={ranch}.staff&&activeDuty12543({actor},visit))continue;"
edit(duty,duty.replace("))continue;",")&&!visibleCounterTypes12652.has(visit.site.type))continue;"))
m='m_$43' if launcher else 'm'
edit('  townForeground(objects,now,visibleLots);','  townForeground(objects,now,visibleLots,occupiedRooms);')
edit('function townForeground(objects,now,visibleLots){','function townForeground(objects,now,visibleLots,occupiedRooms){')
old=f"    if({m}&&!tradePostActorInside({m}.actor,{m}.walk)){{"
edit(old,f"""    const roofCue12652={m}&&roofRoomCue12652({m}.actor,{m}.walk);
    if(roofCue12652)addRoofRoomCue12652(occupiedRooms,{m}.walk.site,roofCue12652);
    if({m}&&!roofCue12652&&!tradePostActorInside({m}.actor,{m}.walk)){{
""")
if launcher:
 edit('if(i&&e.jobTarget211?.tradeDuty12543&&Gc.has(t.type)){','if(i&&e.jobTarget211?.tradeDuty12543&&Gc.has(t.type)&&!isRoofRoom12652(t.type)){')
 edit('if(n||Gc.has(e.type))return[y,v];','if(n||Gc.has(e.type))return isRoofRoom12652(e.type)?[y,v,at(g,-.24)]:[y,v];')
 edit('hu=mu||document.hidden?null:t','hu=mu?null:t')
else:
 edit('if(v&&w.jobTarget211?.tradeDuty12543&&packedPlots.has(b.type)){','if(v&&w.jobTarget211?.tradeDuty12543&&packedPlots.has(b.type)&&!isRoofRoom12652(b.type)){')
 edit('if(stopAtGate||packedPlots.has(site.type))return [edge,gate];',
      'if(stopAtGate||packedPlots.has(site.type))return isRoofRoom12652(site.type)?[edge,gate,at(reachable,-.24)]:[edge,gate];')
 edit('playMark81=pageAway81||document.hidden?null:mark;','playMark81=pageAway81?null:mark;')
edit('    if(hiddenMark12651===null)return;\n    accrueBackground12651();','    if(hiddenMark12651===null){renderPlayTime81();save(true);return;}\n    accrueBackground12651();')
edit('牧場を画面に表示している実時間。旧セーブは1.25.81から計測。','ゲームのタブを開いている実時間。別のタブを表示中も計測。')
edit('別のタブを開いている間の進行に対応','屋根付き施設の入室表示とプレイ時間の計測')
versions=list(re.finditer(r'1\.26\.51',raw))
assert len(versions)==3,len(versions)
changes.extend((m.start(),m.end(),'1.26.52') for m in versions)
changes.sort()
for prev,nxt in zip(changes,changes[1:]):assert prev[1]<=nxt[0]
s=raw
for a,b,c in reversed(changes):s=s[:a]+c+s[b:]
Path('inner52.html' if launcher else 'web52.html').write_text(s)
if launcher:
 Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
