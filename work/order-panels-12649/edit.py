"""Align the two guild panels without altering rewards, delivery, or saves."""
from pathlib import Path
import re,sys,json,base64

raw=Path(sys.argv[1]).read_text()
launcher=sys.argv[2]=='launcher'
changes=[]
def edit(old,new):
    assert raw.count(old)==1,(old[:160],raw.count(old))
    at=raw.index(old)
    changes.append((at,at+len(old),new))
def style():
    return """<style>
#guildTreasureOrder .guild-treasure-item12649{display:grid;grid-template-columns:28px minmax(0,1fr);align-items:center;gap:6px;min-width:0}
#guildTreasureOrder .guild-treasure-title12649{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;overflow-wrap:anywhere;line-height:1.35;block-size:2.7em;min-width:0}
#guildTreasureOrder .guild-treasure-stock12649{display:block;line-height:1.35;font-size:11px;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
#guildOrders .guild-deliver12649,#guildTreasureOrder .guild-deliver12649{display:grid;place-content:center;justify-items:center;gap:2px;line-height:1.2}
.guild-deliver12649 small{font-size:11px;white-space:nowrap;font-variant-numeric:tabular-nums}
</style>
"""
edit('</head>',style()+'</head>')
order='t' if launcher else 'order'
thumb,item,available,gold,fame=('e','t','o','i','s') if launcher else ('id','item','available','reward','fame')
old='<div class="stat-row"><strong>${treasureThumbnail('+thumb+')} ${esc('+item+'.name)}（${'+item+'.rarity}）</strong><span>納品可能 ${'+available+'} / 1個</span></div>'
title='${esc('+item+'.name)}（${'+item+'.rarity}）'
new='<div class="guild-treasure-item12649">${treasureThumbnail('+thumb+')}<strong class="guild-treasure-title12649" title="'+title+'">'+title+'</strong></div><span class="guild-treasure-stock12649">納品可能 ${'+available+'} / 1個</span>'
edit(old,new)
for action in ['completeOrder','treasureOrder']:
    needle='class="wide-button" data-action="'+action+'"'
    edit(needle,'class="wide-button guild-deliver12649" data-action="'+action+'"')
def button(gold,fame):
    return '<span>納品する</span><small>報酬 ${'+gold+'}G・評判＋${smallValue1256(fameAward1256('+fame+'))}</small></button>'
edit('納品する　報酬 ${'+order+'.reward}G</button>',button(order+'.reward',order+'.fame'))
edit('納品する　報酬 ${'+gold+'}G・評判＋${smallValue1256(fameAward1256('+fame+'))}</button>',button(gold,fame))
edit('仲間の行き先と建築の目印','商隊と特別注文の表示改善')
versions=list(re.finditer(r'1\.26\.47',raw))
assert len(versions)==3,len(versions)
changes.extend((m.start(),m.end(),'1.26.49') for m in versions)
changes.sort()
for prev,nxt in zip(changes,changes[1:]):assert prev[1]<=nxt[0]
s=raw
for a,b,c in reversed(changes):s=s[:a]+c+s[b:]
Path('inner49.html' if launcher else 'web49.html').write_text(s)
if launcher:
    Path('inner-edits.json').write_text(json.dumps([[len(raw[:a].encode()),len(raw[:b].encode()),base64.b64encode(c.encode()).decode()] for a,b,c in changes],separators=(',',':')))
