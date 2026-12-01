"""Apply the same lifecycle logic to readable web and packed launcher editions."""
from pathlib import Path
import re,sys,json,base64
raw=Path(sys.argv[1]).read_text()
launcher=sys.argv[2]=='launcher'
patch=Path(__file__).with_name('background.js').read_text()
changes=[]
def edit(old,new):
    assert raw.count(old)==1,(old[:150],raw.count(old))
    a=raw.index(old)
    changes.append((a,a+len(old),new))
symbols=dict(RANCH='state',ACCUM='tickAccum',ANIMTIME='worldAnimationMs',GRID='townGrid',
             PAGEAWAY='pageAway81',FRAME='frameAt',MOTION='motionBuffer137',LOST='lostSaveOwner12556')
if launcher:symbols.update(RANCH='Se',ACCUM='Fe',ANIMTIME='hc',GRID='gu',PAGEAWAY='mu',FRAME='Ne',MOTION='pc',LOST='H')
patch=re.sub(r'\b[A-Z][A-Z]+\b',lambda m:symbols.get(m[0],m[0]),patch)
anchor="claimSave12556();const Tu=load();" if launcher else "claimSave12556();\nconst didLoad=load();"
edit(anchor,patch+"\nwindow.addEventListener('pagehide',backgroundPageAway12651);\ndocument.addEventListener('visibilitychange',backgroundVisibility12651);\n"+anchor)
old="window.addEventListener('pagehide',()=>{mu=true;save(true)});document.addEventListener('visibilitychange',()=>{Ne=performance.now();pc=0;if(document.visibilityState==='hidden'){save(true)}else{di=0;renderUI(true)}});" if launcher else "window.addEventListener('pagehide',()=>{pageAway81=true;save(true);});document.addEventListener('visibilitychange',()=>{frameAt=performance.now();motionBuffer137=0;if(document.visibilityState==='hidden'){save(true);}else{battleElapsed199=0;renderUI(true);}});"
edit(old,"")
guard=" if(H||document.visibilityState==='hidden'){" if launcher else " if(lostSaveOwner12556||document.visibilityState==='hidden'){"
edit(guard,guard.replace('||document',"||catchTimer12651||document"))
toast="function toast(e,t=''){" if launcher else "function toast(msg,kind=''){"
edit(toast,toast+"if(backgroundStepping12651)return;")
edit("renderUI(true);mobileSizeViewport12521();","renderUI(true);mobileSizeViewport12521();\nif(document.hidden)backgroundVisibility12651();")
edit('施設一覧のちらつきと環境音の調整','別のタブを開いている間の進行に対応')
edit('ゲームはブラウザを開いている間だけ進むよ。','別のタブを見ていても、このゲームのタブが開いていれば進行するよ。')
versions=list(re.finditer(r'1\.26\.50',raw))
assert len(versions)==3,len(versions)
changes.extend((m.start(),m.end(),'1.26.51') for m in versions)
changes.sort()
for prev,nxt in zip(changes,changes[1:]):assert prev[1]<=nxt[0]
s=raw
for a,b,c in reversed(changes):s=s[:a]+c+s[b:]
Path('inner51.html' if launcher else 'web51.html').write_text(s)
if launcher:
    Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
