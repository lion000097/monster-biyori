"""Mirror the tested UI in the compact launcher; return original byte spans."""
from pathlib import Path
import re,sys

def edits_compact(original,web):
    s=original.decode()
    out=[]
    def once(old,new):
        assert s.count(old)==1,old[:125]
        at=len(s[:s.index(old)].encode())
        out.append((at,at+len(old.encode()),new.encode()))
    def span(string,start,end):
        i=string.index(start)
        return string[i:string.index(end,i)]
    anchor='.tree-growth-notice1257 li,.tree-growth-facilities1257 li{margin-top:2px}'
    added_css=span(web,'.tree-gap-jump12662{','.tree-growth-facilities1257{margin:')
    once(anchor,anchor+'\n'+added_css)
    start='function treeGrowthNotice1257('
    end='function treeGrowthTotals1257('
    once(span(s,start,end),re.sub(r'\bB\[','Q[',span(web,start,end)))
    start='function treeGrowthFacilities1257('
    once(span(s,start,'let No;'),span(web,start,'let lastSidebarTreeArt;'))
    old="e.querySelectorAll('button,select')"
    once(old,"e.querySelectorAll('button,select,[data-tree-gap-detail12662]')")
    return sorted(out)

def apply(original,edits):
    at=0;result=[]
    for start,end,insert in edits:
        assert at<=start
        result.extend((original[at:start],insert));at=end
    return b''.join(result+[original[at:]])

if __name__=='__main__':
    old,web,dst=map(Path,sys.argv[1:4])
    source=old.read_bytes()
    dst.write_bytes(apply(source,edits_compact(source,web.read_text())))
