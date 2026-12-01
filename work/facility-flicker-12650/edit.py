"""Keep recently painted build thumbnails visible through list refresh and silence ambient SE."""
from pathlib import Path
import re,sys,json,base64
raw=Path(sys.argv[1]).read_text()
launcher=sys.argv[2]=='launcher'
changes=[]
def edit(old,new):
    assert raw.count(old)==1,(old[:160],raw.count(old))
    a=raw.index(old)
    changes.append((a,a+len(old),new))
def strip(pattern):
    found=re.findall(pattern,raw)
    assert len(found)==1,pattern
    edit(found[0],'')
edit('let previewFrame12645=0;',"""let previewFrame12645=0;
// The list is rebuilt by the economy tick before deferred thumbnails paint.
// Reuse recently visible art immediately; never decode offscreen cards here.
const facilityPreviewLast12650=new Map();
function facilityPreviewKey12650(el) {
  return el.dataset.facilityArt && el.closest('#tabBody .build-option')
    ? el.dataset.facilityArt+':'+el.dataset.artLevel+':'+el.dataset.artFacing : '';
}
""")
edit("  g.drawImage(art,0,0,el.width,el.height);\n}\nfunction paintVillageCanvases", """  g.drawImage(art,0,0,el.width,el.height);
  const key=facilityPreviewKey12650(el);
  if(key) {
    facilityPreviewLast12650.delete(key);
    facilityPreviewLast12650.set(key,art);
    if(facilityPreviewLast12650.size>40)facilityPreviewLast12650.delete(facilityPreviewLast12650.keys().next().value);
  }
}
function paintVillageCanvases""")
edit('      previewWatched12645.set(el,false);\n      previewObserver12645.observe(el);',"""      const last=facilityPreviewLast12650.get(facilityPreviewKey12650(el));
      if(last){
        const g=el.getContext('2d');g.imageSmoothingEnabled=false;
        g.drawImage(last,0,0,el.width,el.height);
      }
      previewWatched12645.set(el,false);
      previewObserver12645.observe(el);""")
strip(r"  if\(type==='monsterBellStand'&&[^\n]+playTown75\([^\n]+\);\n")
if launcher:
    edit('const zf=new WeakMap;function overlayAddition75(e,t,n){const o=e.type,i=phase75(e),s=hc/1000;', 'function overlayAddition75(e,t,n){const o=e.type;')
    strip(r"if\(o==='rainHarp'&&i&&Math.floor\(s/9\)!==zf.get\(e\)\)\{zf.set\(e,Math.floor\(s/9\)\);playTown75\(\[784\],\.012\)\}")
    strip(r"if\(o==='drumTower'&&\[\.\.\.Cf.values\(\)\].*?playTown75\(\[110,82\],\.025\)\}")
else:
    edit('const arrivalTimes75=new WeakMap();\nfunction overlayAddition75(site,rect,now){ const t=site.type,phase=phase75(site),tick=worldAnimationMs/1000;', 'function overlayAddition75(site,rect,now){ const t=site.type;')
    strip(r"if\(t==='rainHarp'&&[^\n]+playTown75\(\[784\],\.012\);\}\n")
    strip(r" if\(t==='drumTower'&&[^\n]+playTown75\(\[110,82\],\.025\);\}\n")
edit('商隊と特別注文の表示改善','施設一覧のちらつきと環境音の調整')
versions=list(re.finditer(r'1\.26\.49',raw))
assert len(versions)==3,len(versions)
changes.extend((m.start(),m.end(),'1.26.50') for m in versions)
changes.sort()
for prev,nxt in zip(changes,changes[1:]):assert prev[1]<=nxt[0]
s=raw
for a,b,c in reversed(changes):s=s[:a]+c+s[b:]
assert s.count('playTown75(')==3
Path('inner50.html' if launcher else 'web50.html').write_text(s)
if launcher:
    Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
