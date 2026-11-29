"""Build an unpublished game/launcher preview from the matching 1.26.16 renderer."""
from pathlib import Path
import argparse,re
def replace_once(s,a,b):
    n=s.count(a)
    if n!=1:raise ValueError(f'Expected one renderer anchor, found {n}: {a[:100]}')
    return s.replace(a,b,1)
def apply(source,compact,folder):
    runtime=(folder/'town-six.js').read_text()
    bind={'state':'Se','SPECIES':'J','meadowTerrain':'Bt','worldAnimationMs':'hc','T':'P'}
    if compact:
        runtime=re.sub(r'\b(?:'+'|'.join(bind)+r')\b',lambda m:bind[m[0]],runtime)
    runtime=runtime.replace('__LAYOUT__',(folder/'assets.json').read_text())
    s=source
    def sub(a,b):
        nonlocal s
        s=replace_once(s,a,b)
    def pick(a,b):return b if compact else a
    # These six retired paintings are private lookup entries. Their building IDs remain in the town catalogue.
    for identifier in ('rainPavilion','herbPlot','leafGutter','musicHall','playBill','relicPolisher'):
        expr=rf'(?<=[{{,])(?:{identifier}|"{identifier}"):\[\d+,[\'"]'
        matches=list(re.finditer(expr,s));assert len(matches)==1,(identifier,len(matches))
        first=matches[0].start();opening=s.index('[',first)
        closing=opening+1;level=1;quote=None
        while level:
            char=s[closing];closing+=1
            if quote:
                if char==quote:quote=None
            elif char in "'\"":quote=char
            elif char=='[':level+=1
            elif char==']':level-=1
        if s[closing]==',':closing+=1
        elif s[first-1]==',':first-=1
        else:raise ValueError('Missing asset table delimiter')
        s=s[:first]+s[closing:]
    k=pick("||Object.hasOwn(townAtlases,type))return townBuildingArt","||Object.hasOwn(mf,e))return townBuildingArt")
    sub(k,"||courtyardArt.has("+pick("type","e")+")"+k)
    k="(async()=>{'use strict';";sub(k,k+'\n'+runtime+'\n')
    k=pick('function townBuildingArt(type,level,facing,visual={}){','function townBuildingArt(e,t,n,o={}){')
    sub(k,k+pick('\n  if(courtyardArt.has(type))return courtyardArt.drawing(type,validFacing(facing),visual);','if(courtyardArt.has(e))return courtyardArt.drawing(e,validFacing(n),o);'))
    k=pick('function townRainCanopy(face){','function townRainCanopy(e){')
    # All four new canopy masks correspond to the actual moss eaves in this set.
    j=s.index(k)
    # Use brace matching to replace the function body and keep adjacent painting functions intact.
    pos=j+k.index('{');depth=1;i=pos+1
    while depth:
        c=s[i];depth+=(c=='{')-(c=='}');i+=1
    sub(s[j:i],k+"return courtyardArt.image('rainPavilion',"+pick('face','e')+",'canopy');}")
    actor=pick('drawMapActor(o,monster,now,shootingStar,origin)','drawMapActor(u,f,e,l,t)')
    site=pick('visit','h')
    drawing=pick('ctx,visit.site,o,monster,now,shootingStar,origin','z,h.site,u,f,e,l,t')
    sub('draw:()=>'+actor,'draw:()=>'+site+"?.site.type==='musicHall'?courtyardArt.drawStageVisitor("+drawing+'):'+actor)
    k='  return surfaces;\n}\n// Neighbour masks';sub(k,'  courtyardArt.appendSurfaces(buildings,surfaces);\n'+k)
    k='function towerRoadNeighbour(b,x,y) {';sub(k,k+'\n  if(courtyardArt.isPreviewRoad(x,y))return true;\n  if(courtyardArt.hasApron(b?.type))return Boolean(courtyardArt.surface(b,x,y));')
    k=pick('if(!b||smallTower(b)||!hasLevelLot(b.type))','if(!n||smallTower(n)||!hasLevelLot(n.type))')
    sub(k,k.replace('||!hasLevelLot','||courtyardArt.hasApron('+pick('b','n')+'.type)||!hasLevelLot'))
    k=pick('if(preview&&smallTower(b))towerGhostRoad(ctx,b);','if(o&&smallTower(e))towerGhostRoad(z,e);')
    sub(k,k+pick('\n  if(preview&&courtyardArt.hasApron(b.type))courtyardArt.preview(ctx,b);','if(o&&courtyardArt.hasApron(e.type))courtyardArt.preview(z,e);'))
    return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--launcher-source',action='store_true')
    args=p.parse_args();args.output.write_text(apply(args.source.read_text(),args.launcher_source,Path(__file__).resolve().parent))
