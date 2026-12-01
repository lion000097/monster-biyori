"""Update the two runtime editions while keeping public save identifiers."""
from pathlib import Path
import re
HERE=Path(__file__).parent
def patch(s,compact):
    edits=[]
    def put(a,b):
        a=a.encode();assert s.count(a)==1,(a[:100],s.count(a))
        i=s.index(a);edits.append((i,i+len(a),b.encode()))
    def pair(web,mini):return mini if compact else web
    put("icon:'🍃',unlock:10,w:1,h:1,pixel:64,cost:210","icon:'🍃',unlock:5,w:1,h:1,pixel:64,cost:120")
    anchor='const gardenCatalog = {'
    put(anchor,anchor+"\n  ribbonFence:{name:'風よみのリボン柵',icon:'🎀',unlock:10,w:1,h:1,cost:230,maxLevel:1,desc:'淡い石の柱に結んだ青と金のリボン。風が吹くと一緒になびくよ。'},")
    anchor='function gardenMapFrame(b,f,preview,menu=false){'
    extra=(HERE/'shore.js').read_text().replace('STATE',pair('state','Se')).replace('PLOT',pair('plotWalks','Pc')).replace('CLOCK',pair('worldAnimationMs','hc')).replace('ART_JSON',(HERE/'art.json').read_text())
    put(anchor,extra+'\n'+anchor+"\n if(b.type==='ribbonFence')return shoreArt('ribbonFence',preview||menu?0:ribbonWind("+pair('worldAnimationMs','hc')+"),f);")
    a=s.index(b'function paintPondLeaves12656');b=s.index(b'function pondLeafIcon12656',a)
    old=s[a:b].decode();start=old.index('  const opacity');end=old.index('  for(const p of centers)')
    put(old,"function paintPondLeaves12656(g,x,y,f,age=-1){\n"+old[start:end]+"  const pose=age>=0&&age<.87?[1,2,2,3,4,1][Math.floor(age/.145)]||0:0;\n  g.drawImage(shoreArt('pondPads',pose,f),Math.round(x)-32,Math.round(y)-48);\n}\n")
    anchor=pair("if(kind==='pondFloatLeaf')return canPlacePondLeaf12656(x,y,ignoreId);","if(d==='pondFloatLeaf')return canPlacePondLeaf12656(e,t,n);")
    put(anchor,pair("if(kind==='ribbonFence'&&ribbonBlocksEntry(x,y))return false;","if(d==='ribbonFence'&&ribbonBlocksEntry(e,t))return false;")+anchor)
    anchor='const add=(x,y,key)=>issues.push({x,y,key});'
    put(anchor,anchor+"if(kind==='ribbonFence'&&ribbonBlocksEntry(b.x,b.y)){add(b.x,b.y,'shoreEntry');return issues;}")
    put("pondLeafWater:'浮き葉は橋のない池に置いてね',","shoreEntry:'橋や施設の出入口を空けてね',pondLeafWater:'浮き葉は橋のない池に置いてね',")
    anchor=pair('const poll=townScenePoll<=0;if(poll)townScenePoll=1.35;','const t=Gf<=0;if(t)Gf=1.35;')
    put(anchor,anchor+pair('stepShoreStrolls(dt,poll);','stepShoreStrolls(e,t);'))
    anchor=pair('function plotUsable(v){','function plotUsable(e){')
    v=pair('v','e');put(anchor,anchor+f'if({v}.pondStroll)return residentRoad(...{v}.door);')
    anchor="if(visit&&visit.site.type!=='worldtree'&&!playDecor[visit.site.type])"
    put(anchor,anchor.replace('visit&&','visit&&!visit.pondStroll&&'))
    put('const playSavedActs=new Set([',"const playSavedActs=new Set(['池をすいすい泳いでいる',")
    put('水の泡と池べりの浮き葉','池べりの浮き葉と風よみのリボン柵')
    for m in re.finditer(rb'1\.26\.56',s):edits.append((m.start(),m.end(),b'1.26.57'))
    return sorted(edits)
