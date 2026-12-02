"""Retire herbPlot through the existing old-save refund migration."""
from pathlib import Path
import sys

def edits(source):
    out=[]
    loop=b'e' if b'Object.keys(ee)){if(Z[e]?.cost' in source else b'type'
    for old,new in [
        (b'lanternLine:770});',b'lanternLine:770,herbPlot:850});'),
        (b"'fossilSand','sunChair','lanternLine'].includes("+loop+b')',b"'fossilSand','sunChair','lanternLine','herbPlot'].includes("+loop+b')'),
        (b"herbPlot:'clinic',musicMaker:",b"musicMaker:"),
    ]:
        if source.count(old)!=1:raise ValueError(f'Unexpected facility retirement anchor: {old!r}')
        i=source.index(old);out.append((i,i+len(old),new))
    return sorted(out)

def patch(source):
    pos=0;out=[]
    for start,end,new in edits(source):
        assert pos<=start
        out.extend((source[pos:start],new));pos=end
    return b''.join(out+[source[pos:]])

if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3]);dst.write_bytes(patch(src.read_bytes()))
