"""Apply the scoped Monster Biyori shop checkout adjustment to a verified game source."""
import argparse,re
from pathlib import Path

MARKER = 'function shopSalePayout12668(gross, treeLevel)'
JS = '''// Preserve small purchases and the value of better stock, without letting the
// midgame combinations of shop level, research and service multiply the whole payout.
function shopSalePayout12668(gross, treeLevel) {
 const extraShare = [100,82,68,55,45,42,40];
 const step = Math.min(6, Math.max(0, Math.floor(treeLevel)-9));
 if (step===0 || gross<=180) return gross;
 return 180+Math.round((gross-180)*extraShare[step]/100);
}
'''
def edits(data):
    assert MARKER.encode() not in data
    # This anchor also exists in the launcher's precompiled game; its local names differ.
    m = next(iter(re.finditer(rb'function checkoutGuest211\s*\(',data)))
    assert data.count(m[0])==1
    item = re.search(rb'\bconst\s+([\w$]+)=gainCoins\(([\w$]+)\+([\w$]+)\);',data[m.start():m.start()+6500])
    assert item
    st, end = m.start()+item.start(),m.start()+item.end()
    old = data[st:end]
    scope = data[m.start():st]
    levels = set(re.findall(rb'([\w$]+)\.villageLv',scope))
    assert len(levels)==1, levels
    level = levels.pop()
    # The shop's existing opening bonus is independent of sale revenue.
    sale,bonus=item[2],item[3]
    new = old.replace(b'gainCoins('+sale+b'+'+bonus+b')',b'gainCoins(shopSalePayout12668('+sale+b','+level+b'.villageLv)+'+bonus+b')')
    assert new!=old
    return [(m.start(),m.start(),JS.encode()),(st,end,new)]

def patch(data):
    for lo,hi,insert in reversed(edits(data)):
        data = data[:lo]+insert+data[hi:]
    return data

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('destination',type=Path)
    a=ap.parse_args()
    a.destination.write_bytes(patch(a.source.read_bytes()))
