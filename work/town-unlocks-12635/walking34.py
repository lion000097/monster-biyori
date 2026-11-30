from pathlib import Path
import sys
def apply(s,compact=False):
    def edit(old,new):
        nonlocal s
        if s.count(old)!=1:raise ValueError(old[:160])
        s=s.replace(old,new)
    site,door=('e','t') if compact else ('site','door')
    sig='function plotItinerary(e,t,n=false,o=0){' if compact else 'function plotItinerary(site,door,stopAtGate=false,bathSeat=0){'
    edit(sig,sig+"\n  if("+site+".type==='acorn250')return stallViewingApproach("+site+","+door+");\n")
    edit('function safeVisitApproach(site,door,points){','''function stallViewingApproach(site,door){
  // This stall is approached from any adjoining road. Keep the stop on the
  // chosen road, including when a fence borders the next side of the stall.
  const {w,h}=buildingOf(site);
  const dx=clamp(door[0],site.x,site.x+w-1)-door[0];
  const dy=clamp(door[1],site.y,site.y+h-1)-door[1];
  return [[door[0]+dx*.4,door[1]+dy*.4]];
}
function safeVisitApproach(site,door,points){''')
    edit('    if(entry.prop){\n      const prop=entry.prop,anchor=playWorld(prop.point);\n      if(Math.abs(p.x-anchor.x)>prop.w*.5+12||p.y<anchor.y-prop.h||p.y>anchor.y+32)continue;\n      const size=buildingOf(b),dx=x-b.x,dy=y-b.y;\n      if((dx<0&&dy<size.h)||(dy<0&&dx<size.w))high=Math.min(high,d-.001);\n      else if((dx>=size.w&&dy>=0)||(dy>=size.h&&dx>=0))low=Math.max(low,d+.001);\n      continue;\n    }\n    if(entry.part){\n      const part=entry.part,anchor=playWorld(part.point);\n      if(Math.abs(p.x-anchor.x)>part.w*.48||p.y<anchor.y-part.h||p.y>anchor.y+28)continue;\n      const z=b.facing%2?actor.x-part.point[0]:actor.y-part.point[1];\n      if(z<0)high=Math.min(high,d-.001);else low=Math.max(low,d+.001);\n      continue;\n    }\n', '    if(entry.prop||entry.part){\n      const part=entry.prop||entry.part,anchor=playWorld(part.point);\n      // Both the actor and the prop can extend across a footprint edge.\n      // Allow room for the full-sized town sprite when testing overlap.\n      if(Math.abs(p.x-anchor.x)>part.w*.5+32||p.y<anchor.y-part.h-12||p.y>anchor.y+64)continue;\n      const size=buildingOf(b),dx=x-b.x,dy=y-b.y;\n      if((dx<0&&dy<size.h)||(dy<0&&dx<size.w))high=Math.min(high,d-.001);\n      else if((dx>=size.w&&dy>=0)||(dy>=size.h&&dx>=0))low=Math.max(low,d+.001);\n      else if(entry.part&&areaContains(b,x,y)){\n        const z=b.facing%2?actor.x-part.point[0]:actor.y-part.point[1];\n        if(z<0)high=Math.min(high,d-.001);else low=Math.max(low,d+.001);\n      }\n      continue;\n    }\n')
    return s.replace('1.26.33 確認版','1.26.34 確認版')
if __name__=='__main__':
    src,dest=map(Path,sys.argv[1:3])
    dest.write_text(apply(src.read_text(),'--compact' in sys.argv[3:]))
