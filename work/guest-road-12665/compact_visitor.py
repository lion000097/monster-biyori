"""Move the verified route changes to the compact edition's local identifiers."""
from pathlib import Path
import re,sys

def edits_compact(original,web):
    s=original.decode();all_edits=[]
    def once(old,new):
        if s.count(old)!=1:raise ValueError(f'bad anchor count={s.count(old)}: {old[:125]}')
        pos=len(s[:s.index(old)].encode());all_edits.append((pos,pos+len(old.encode()),new.encode()))
    def span(src,a,b):
        i=src.index(a);return src[i:src.index(b,i)]
    old=span(s,'function visitorEntry101(','const Ri=stepActors;')
    helper=span(web,'// Visitor routes prefer continuous roads','// Shoppers already follow shopPath200.')
    once(old,re.sub(r'\bstate\b','Se',helper))
    replacements=[
      ("const _=y?rnd(entranceRoads(y)):M?nearestPlace(12,9,M.x,M.y):nearestPlace(12,9,10,8);","const _=guestPreferredDoor12664(M);"),
      ("n.path=pathTo(n.x,n.y,Math.round(n.tx),Math.round(n.ty));","n.path=guestRoadRoute12664(n.x,n.y,n.tx,n.ty);"),
      ("(!passable(Math.round(p[0]),Math.round(p[1]))||!bridgeEdge(g_$43.x,g_$43.y,...p))","(!passable(Math.round(p[0]),Math.round(p[1]))||!streetEdge(g_$43.x,g_$43.y,...p))"),
      ("g_$43.route212=safe?pathTo(g_$43.x,g_$43.y,Math.round(goal[0]),Math.round(goal[1]),roadOnly):[];",
       "if(g_$43.phase212==='leave'){beginReturn212(g_$43);return !g_$43.route212.length;}\n  g_$43.route212=safe?(roadOnly?pathTo(g_$43.x,g_$43.y,Math.round(goal[0]),Math.round(goal[1]),true):guestRoadRoute12664(g_$43.x,g_$43.y,...goal)):[];"),
      ("return o}function beginReturn212","return o.sort((a,b)=>Number(residentRoad(b.x,b.y))-Number(residentRoad(a.x,a.y))||a.distance-b.distance)}function beginReturn212"),
      ("e.route212=t&&isWalkable(Math.round(t[0]),Math.round(t[1]))?pathTo(e.x,e.y,Math.round(t[0]),Math.round(t[1])):[]",
       "e.route212=t&&isWalkable(Math.round(t[0]),Math.round(t[1]))?guestRoadRoute12664(e.x,e.y,...t):[]"),
      ("const t=pathTo(e.x,e.y,Math.round(e.shopX200),Math.round(e.shopY200));","const t=guestRoadRoute12664(e.x,e.y,e.shopX200,e.shopY200);"),
      ("e.route212=pathTo(e.x,e.y,...o)","e.route212=guestRoadRoute12664(e.x,e.y,...o)"),
      ("for(const e of s){const n=pathTo(...i,...e);","for(const e of s){const n=guestRoadRoute12664(...i,...e);"),
      ("e.route212=e.entered211?pathTo(e.x,e.y,Math.round(t[0]),Math.round(t[1])):","e.route212=e.entered211?guestRoadRoute12664(e.x,e.y,...t):"),
      ("t.route212=pathTo(t.x,t.y,Math.round(o[0]),Math.round(o[1]));","t.route212=guestRoadRoute12664(t.x,t.y,...o);"),
      ("visitorEntry101=scoped(visitorEntry101);","visitorEntry101=scoped(visitorEntry101);guestRoadRoute12664=scoped(guestRoadRoute12664);"),
    ]
    for old,new in replacements:once(old,new)
    return sorted(all_edits)

def apply(original,edits):
    result=[];at=0
    for start,end,insert in edits:
        assert at<=start
        result.extend((original[at:start],insert));at=end
    return b''.join(result+[original[at:]])

if __name__=='__main__':
    a,b,c=map(Path,sys.argv[1:4]);src=a.read_bytes();c.write_bytes(apply(src,edits_compact(src,b.read_text())))
