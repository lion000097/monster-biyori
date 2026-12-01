from pathlib import Path
import re,sys,json,base64
raw=Path(sys.argv[1]).read_text()
launcher=sys.argv[2]=='launcher'
changes=[]
def edit(old,new):
 assert raw.count(old)==1,(old[:150],raw.count(old))
 a=raw.index(old);changes.append((a,a+len(old),new))
grid='gu' if launcher else 'townGrid'
anchor="claimSave12556();const Tu=load();" if launcher else "claimSave12556();\nconst didLoad=load();"
edit(anchor,f"""// Transactions in this simulation hour don't edit the terrain.
const tickBeforeGrid12653=tick;
tick=(...args)=>{grid}.run(tickBeforeGrid12653,args);
"""+anchor)
a=raw.index('function capture(g) {')
b=raw.index('function illuminate(g,count,dark) {',a)
indent='' if launcher else '  '
old=raw[a:b]
new=Path(__file__).with_name('capture.js').read_text()
new=new.splitlines(keepends=True)[0]+''.join(indent+line for line in new.splitlines(keepends=True)[1:])+ '\n'+indent
edit(old,new)
a=raw.index('function ranchStreetRoute124Safe75(')
b=raw.index('function additionSale75(',a)
route=Path(__file__).with_name('route.js').read_text().replace('DIRS','Li' if launcher else 'gateDirections')
edit(raw[a:b],route)
edit('屋根付き施設の入室表示とプレイ時間の計測','4倍速での街の処理を軽量化')
versions=list(re.finditer(r'1\.26\.52',raw))
assert len(versions)==3,len(versions)
changes.extend((m.start(),m.end(),'1.26.53') for m in versions)
changes.sort()
for prev,nxt in zip(changes,changes[1:]):assert prev[1]<=nxt[0]
s=raw
for a,b,c in reversed(changes):s=s[:a]+c+s[b:]
Path('inner53.html' if launcher else 'web53.html').write_text(s)
if launcher:
 Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
