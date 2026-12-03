import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.79'
def interval(ops,a,b):
 out=[];i=0
 for op in ops:
  n=op[1]-op[0] if isinstance(op,list) else len(op)
  lo,hi=max(a-i,0),min(b-i,n)
  if lo<hi:out.append([op[0]+lo,op[0]+hi] if isinstance(op,list) else op[lo:hi])
  i+=n
  if i>=b:break
 return out
def edits(x,minified):
 E=[]
 def sub(old,new):
  b=old.encode();p=x.find(b);assert p>=0 and x.find(b,p+1)==-1,(old,p)
  E.append((p,p+len(b),new.encode()))
 S='J' if minified else 'SPECIES'
 row='e' if minified else 'm'
 raw=f'{S}[{row}.kind].rarity'
 sub('</head>','<style id="monster-tier79">\n'+Path('rarity.css').read_text()+'</style>\n</head>')
 marker=f"const GAME_APP_VERSION='{OLD}';"
 sub(marker,Path('rarity.js').read_text()+marker.replace(OLD,VERSION))
 for m in re.finditer(OLD.encode(),x):
  if not any(a<=m.start()<b for a,b,_ in E):E.append((m.start(),m.end(),VERSION.encode()))
 sub('施設と装飾6種のドット絵を更新</footer>','モンスターのレアリティ表記を整理</footer>')
 if minified:
  sub("ic.monster==='rarity'?' ・ '+t.rarity:''","ic.monster==='rarity'?' ・ '+monsterTierBadge79(t.rarity):''")
  sub("${o?e.rarity:'未発見'}","${o?monsterTierBadge79(e.rarity):'未発見'}")
  sub("${o?t.rarity:'未発見'}","${o?monsterTierBadge79(t.rarity):'未発見'}")
  sub("for(const e of[...new Set(J.map(e=>e.rarity))])g.push(['rarity:'+e,e+'のみ']);","for(const e of Object.keys(monsterTiers79))g.push(['rarity:'+e,monsterTierLabel79(e)+'のみ']);")
  sub("J[t].rarity===sc.slice(7)","monsterTier79(J[t].rarity)===sc.slice(7)")
  sub("J[e.kind].rarity===t.rarity","monsterTier79(J[e.kind].rarity)===t.rarity")
  sub("...[...new Set(J.map(e=>e.rarity).filter(Boolean))].sort((e,t)=>(Ic[t]??-1)-(Ic[e]??-1)).map(e=>[e,e])","...Object.keys(monsterTiers79).reverse().map(e=>[e,monsterTierLabel79(e)])")
  sub("${J[i.kind].name}の「${i.name}」が仲間に！","[${monsterTierLabel79(monsterTier79(J[i.kind].rarity))}] ${J[i.kind].name}の「${i.name}」が仲間に！")
 else:
  sub("listOrder137.monster==='rarity'?' ・ '+kind.rarity:''","listOrder137.monster==='rarity'?' ・ '+monsterTierBadge79(kind.rarity):''")
  assert x.count("${seen?s.rarity:'未発見'}".encode())==2
  for m in re.finditer(re.escape("${seen?s.rarity:'未発見'}".encode()),x):
   E.append((m.start(),m.end(),"${seen?monsterTierBadge79(s.rarity):'未発見'}".encode()))
  sub("for(const rarity of [...new Set(SPECIES.map(s=>s.rarity))])choices.push(['rarity:'+rarity,rarity+'のみ']);","for(const rarity of Object.keys(monsterTiers79))choices.push(['rarity:'+rarity,monsterTierLabel79(rarity)+'のみ']);")
  sub("SPECIES[i].rarity===atlasFilter137.slice(7)","monsterTier79(SPECIES[i].rarity)===atlasFilter137.slice(7)")
  sub("SPECIES[m.kind].rarity===view.rarity","monsterTier79(SPECIES[m.kind].rarity)===view.rarity")
  sub("...[...new Set(SPECIES.map(s=>s.rarity).filter(Boolean))]\n     .sort((a,b)=>(rarityRank[b]??-1)-(rarityRank[a]??-1)).map(v=>[v,v])","...Object.keys(monsterTiers79).reverse().map(v=>[v,monsterTierLabel79(v)])")
  sub("${SPECIES[m.kind].name}の「${m.name}」が仲間に！","[${monsterTierLabel79(monsterTier79(SPECIES[m.kind].rarity))}] ${SPECIES[m.kind].name}の「${m.name}」が仲間に！")
 sub(f"${{[...new Set({S}.map(k=>k.rarity).filter(Boolean))].map(r=>'<option>'+esc(r)+'</option>').join('')}}", """${Object.keys(monsterTiers79).map(r=>'<option value="'+r+'">'+monsterTierLabel79(r)+'</option>').join('')}""")
 sub(f'esc({raw})',f'monsterTierBadge79({raw})')
 sub(f"戦闘能力 ・ '+{raw}+",f"戦闘能力 ・ '+monsterTierBadge79({raw},true)+")
 sub(f"const partyRarity94={row}=>{S}[{row}.kind]?.rarity||'';",f"const partyRarity94={row}=>monsterTier79({S}[{row}.kind]?.rarity);")
 sub(f"esc(partyRarity94({row}))",f"monsterTierBadge79({raw})")
 sub("showCaption(s);\n    const tag=document.createElement('span');",f"showCaption(s);\n    rank.insertAdjacentHTML('beforeend',' ・ '+monsterTierBadge79({S}[s.id].rarity));\n    const tag=document.createElement('span');")
 return sorted(E)
def splice(ops,ee,size):
 p=0;new=[]
 for lo,hi,v in ee:
  assert p<=lo
  new.extend(interval(ops,p,lo));new.append(v);p=hi
 return new+interval(ops,p,size)
if __name__=='__main__':
 web,wrapper,packed,base,ops,inner,check=unpack()
 out=Path('out');out.mkdir(exist_ok=True)
 W=emit(web,splice([[0,len(web)]],edits(web,False),len(web)))
 (out/'web.html').write_bytes(W)
 ee=edits(inner,True);updated=emit(inner,splice([[0,len(inner)]],ee,len(inner)))
 newops=splice(ops,ee,len(inner));assert emit(base,newops)==updated
 (out/'compact-dev.html').write_bytes(updated)
 wire=json.dumps([x if isinstance(x,list) else base64.b64encode(x).decode() for x in newops],separators=(',',':')).encode()
 encoded=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=wire))
 wrapper=wrapper.replace(OLD.encode(),VERSION.encode())
 for a,b in [(sha(packed.encode()),sha(encoded)),(sha(inner),sha(updated))]:
  assert wrapper.count(a.encode())==1;wrapper=wrapper.replace(a.encode(),b.encode())
 assert len(wrapper)<=4194304
 bank=PREFIX+json.dumps(encoded.decode()).encode()+b';\n'
 (out/'game.html').write_bytes(wrapper);(out/f'town-unlocks-{VERSION}.js').write_bytes(bank)
 report=dict(base=OLD,version=VERSION,web_sha256=sha(W),launcher_sha256=sha(wrapper),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(updated),launcher_bytes=len(wrapper))
 (out/'tested.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report)
