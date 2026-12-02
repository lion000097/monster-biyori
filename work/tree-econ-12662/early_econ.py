"""Trim auto-earned shop/café revenue by 10% from World Tree Lv4."""
from pathlib import Path
import sys

def edits(original):
    s=original.decode()
    compact='const s_$43=ma,' in s
    changes=[]
    def once(old,new):
        assert s.count(old)==1,old
        at=len(s[:s.index(old)].encode())
        changes.append((at,at+len(old.encode()),new.encode()))
    state='Se' if compact else 'state'
    anchor='function shopPriceMultiplier('
    once(anchor, f"""// Ease the sales spike when café tourism unlocks; keep aid, costs and supplies unchanged.
function visitorSalesScale12662(){{
 return {state}.villageLv>=4?.90:1;
}}
function shopVisitorPrice12662(level){{
 return shopPriceMultiplier(level)*visitorSalesScale12662();
}}
function cafeVisitorBase12662(power){{
 return power*8*visitorSalesScale12662();
}}
function cafeVisitorExtra12662(power){{
 return Math.round(power*4*visitorSalesScale12662());
}}
"""+anchor)
    if compact:
        anchors=[
            ('7+i*4+s*8+landmarkVisitSpend(', '7+i*4+cafeVisitorBase12662(s)+landmarkVisitSpend('),
            ('shopPriceMultiplier(t.level)*(9+', 'shopVisitorPrice12662(t.level)*(9+'),
            ('gainCoins(Math.round(cafe*4))','gainCoins(cafeVisitorExtra12662(cafe))'),
            ('7+e*4+t*8+n','7+e*4+cafeVisitorBase12662(t)+n'),
            ('Math.round(t*4),Math.round(s*4)','cafeVisitorExtra12662(t),cafeVisitorExtra12662(s)'),
        ]
    else:
        anchors=[
            ('7+inn*4+cafe*8+landmarkVisitSpend(', '7+inn*4+cafeVisitorBase12662(cafe)+landmarkVisitSpend('),
            ('shopPriceMultiplier(shop.level)*(9+', 'shopVisitorPrice12662(shop.level)*(9+'),
            ('gainCoins(Math.round(cafe*4))','gainCoins(cafeVisitorExtra12662(cafe))'),
            ('7+i*4+c*8+landmarks','7+i*4+cafeVisitorBase12662(c)+landmarks'),
        ]
    for old,new in anchors:once(old,new)
    once("local('この店の販売単価倍率',shopPriceMultiplier,'倍')","local('この店の販売単価倍率',shopVisitorPrice12662,'倍')")
    if not compact:once("Math.round(cafe*4),Math.round(nextCafe*4)","cafeVisitorExtra12662(cafe),cafeVisitorExtra12662(nextCafe)")
    return sorted(changes)

def apply(original,changes):
    at=0;out=[]
    for start,end,insert in changes:
        assert at<=start
        out.extend((original[at:start],insert));at=end
    return b''.join(out+[original[at:]])

if __name__=='__main__':
    a,b=map(Path,sys.argv[1:3]);s=a.read_bytes();b.write_bytes(apply(s,edits(s)))
