from pathlib import Path as P
import base64, hashlib, re, zlib, subprocess,json,sys
D=P(__file__).resolve().parent
sha=lambda s:hashlib.sha256(s).hexdigest()
data=P(sys.argv[1]).read_bytes()
assert sha(data)=='6d4d5989254598d301d5c686ef6dae0ca31f41ea3e9ee726beb5ff0382edd418'
# Work on ordinary code only, keeping all large art blobs byte-for-byte intact.
blobs=[]
def slot(m):
 blobs.append(m[0]);return b'@@asset'+str(len(blobs)-1).encode()+b'@@'
s=re.sub(rb'[A-Za-z0-9+/]{10000,}',slot,data).decode()
def sub(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:110],s.count(a),n)
 s=s.replace(a,b)
def span(a,b,c):
 global s
 i=s.index(a);j=s.index(b,i+1);s=s[:i]+c+s[j:]
rates=(.05,.01)
yuguru=None
mode='treasure'
def lit(x):return str(x).lstrip('0')
sub('1.26.95','1.26.96',3)
s=s.replace('樹冠の守護獣','シルヴァ')
sub('木漏れ日の拝殿<br><strong>シルヴァ','樹冠の守護獣<br><strong>シルヴァ')
sub("const crown={name:'シルヴァ'","const crown={name:'樹冠の守護獣・シルヴァ'")
sub('レイド「シルヴァ」','レイド「樹冠の守護獣・シルヴァ」',2)
sub('シルヴァ　UR','樹冠の守護獣・シルヴァ　UR')
sub('がシルヴァに進化したよ','が樹冠の守護獣・シルヴァに進化したよ')
# Keep the canonical item records and their per-victory rates as the only source of probabilities.
js=(D/'guardian.js').read_text().replace('__SSR__',lit(rates[0])).replace('__UR__',lit(rates[1]))
evodesc='卵からはSRの幼体が孵ります。通常色はSSR、色違いはURのお宝を入手すると、仲間の詳細から進化できます。Lv制限はなく、お宝は残ります。'
if mode=='level':evodesc="${seal==='regalSeal'?'卵からはSRの幼体が孵ります。Lv.100で無料進化できます。':'"+evodesc+"'}"
js=js.replace('__EVODESC__',evodesc)
sub('function regalOpen(){',js+'\nfunction regalOpen(){')
sub('restoreYuguruEggDiscovery();','restoreYuguruEggDiscovery();restoreGuardianDrops96();')
sub("const regalCells={","const regalCells={"+','.join('"'+key+'":"'+base64.b64encode(zlib.compress(subprocess.check_output(['convert',str(D/f'loot{i}.png'),'-depth','8','RGBA:-']),9)).decode()+'"' for i,key in enumerate(['azureHorn','starCrown']))+',')
sub('const side=/[0-3]$/.test(key)?96:192;', "const side=(key==='azureHorn'||key==='starCrown')?64:/[0-3]$/.test(key)?96:192;")
sub("if(item?.raid==='crown')return crownFrame(item.art);","if(item?.raid==='regal')return regalFrame(item.art);\n  if(item?.raid==='crown')return crownFrame(item.art);")
if yuguru:
 sub("art:'antler', rate:BOSS_SSR_TREASURE_RATE12513","art:'antler', rate:"+lit(yuguru[0]))
 sub("art:'dew', rate:.0001","art:'dew', rate:"+lit(yuguru[1]))
for key,val,orig in [('stone',rates[0],'.05'),('branch',rates[1],'.01')]:
 i=s.index("art:'"+key+"'",s.index("const crownRelics="));j=s.index('}',i)
 s=s[:i]+s[i:j].replace("rate:"+orig,"rate:"+lit(val))+s[j:]
sub("+(r.rate*100)+'%）'","+raidPercent96(r.rate)+'）'")
sub("+(r.rate*100)+'%）。Lv制限", "+raidPercent96(r.rate)+'）。Lv制限")
sub("pattern:'UR 樹冠のまもりの型紙',egg:","pattern:'型紙を入手したら止める',egg:")
sub("tab='treasure';renderUI(true);\n    requestAnimationFrame(()=>document.querySelector('[data-treasure-index=", "const previous=readTreasureFilters138();\n    if(![item,item-1].every(id=>treasureMatches138(id,previous,new Set(state.treasures))))state.treasureFilters138={discovery:'all',source:'boss',rarity:'all'};\n    tab='treasure';renderUI(true);\n    requestAnimationFrame(()=>document.querySelector('[data-treasure-index=")
sub("const regalGoals={any:'手動で止めるまで',","const regalGoals={any:'手動で止めるまで',ssr:'SSR レガルの蒼角',ur:'UR 宮殿の星冠',")
sub("for(const key of [drops.egg,drops.pattern?'pattern':null])","for(const key of [drops.egg,...['ssr','ur','pattern'].filter(key=>drops[key])])")
sub("p.clears++;\n    if(drops.pattern){","""p.clears++;
    for(const [i,key] of ['ssr','ur'].entries()){
      if(!drops[key])continue;
      const r=regalRelics[i];recordTreasure(r.id);awards.push(r.rarity+' '+r.name);
    }
    if(drops.pattern){""")
sub("if(drops.egg){\n      const shiny=drops.egg", "if(drops.egg){\n      p.eggSeen=true;\n      const shiny=drops.egg",2)
span('  for(const canvas of panel.querySelectorAll(\'[data-raid-relic]\')){','  for(const [key,found,name] of [','  paintRaidRelics96(panel);\n')
span('.regal-drops{','.regal-panel [hidden]',(D/'loot.css').read_text())
for key,name in [('regal','レガル'),('crown','シルヴァ')]:
 cap=key.title()
 span('function roll'+cap+'Drops(','const '+key+'Goals=',f'function roll{cap}Drops(known,draw=Math.random){{return rollGuardian96({key}Relics,known,draw)}}\n')
 button='進化用のお宝を図鑑で見る' if key=='crown' or mode!='level' else 'お宝を図鑑で見る'
 span('      <h3>討伐報酬　<small>',"    root.querySelector('canvas')",f"""      ${{guardianLoot96({key}Relics,'{key}Seal')}}<p data-eggs></p><button type="button" class="small-button secondary" data-{key}-relics>{button}</button></div>`;
""")
 span("  put('[data-pattern]',","  put('[data-eggs]',",f"  updateGuardianLoot96(root,p,{key}Relics,'{key}Seal','{name}',known,goal);\n")
sub("if(e.target.closest('[data-crown-relics]')){","if(e.target.closest('[data-crown-relics],[data-regal-relics]')){\n    const item=e.target.closest('[data-regal-relics]')?-5:-3;")
sub('document.querySelector(\'[data-treasure-index="-3"]\')','document.querySelector(\'[data-treasure-index="\'+item+\'"]\')')
sub("found=owned.has(i)&&(t.raid!=='crown'","found=owned.has(i)&&(t.raid!=='regal'||regalOpen())&&(t.raid!=='crown'")
sub("const method=t.raid==='crown'","const method=t.raid==='regal'&&!regalOpen()?'未解放のレイド（2戦目）':t.raid==='crown'")
hint="(t.rarity==='UR'?'色違い':'通常色')+'のレガルの進化に使用（消費なし） ・ 所持 '" if mode!='level' else "'所持 '"
sub("(found&&t.raid==='crown'?","(found&&t.raid==='regal'?'<div class=\"relic-source192\">'+"+hint+"+treasureCopies(i)+'個</div>':'')+\n    (found&&t.raid==='crown'?")
sub("...crownRelics.map(r=>state.treasures.includes(r.id))","...[...regalRelics,...crownRelics].map(r=>state.treasures.includes(r.id))")
if mode!='level':
 sub("const regalEvolutionLevel=100;","function regalRelicFor(m){return regalRelics[m.shiny?1:0]}\nfunction canEvolveRegal(m){return m.kind===regalCub && state.treasures.includes(regalRelicFor(m).id)}")
 old=s[s.index(' const r=crownRelicFor(m),ok='):s.index('function evolveCrown(id)')]
 span(" return '<section class=\"talent-card\"><strong>レガルの進化","function evolveRegal(id)",old.replace('crown','regal').replace('Crown','Regal').replace('シルヴァ','レガル'))
 sub('m.lv<regalEvolutionLevel','!canEvolveRegal(m)')
 sub("hint.textContent=i===regalKind?'入手：幼体から進化':'入手：レガルのたまご';","hint.textContent=(i===regalKind?'入手：幼体から進化':'入手：レガルのたまご')+' ／ 通常色：SSR レガルの蒼角 ／ 色違い：UR 宮殿の星冠（入手済みで進化・消費なし）';")
 sub('レガルの幼体はLv.100から仲間の詳細で無料進化できるよ。','レガルの幼体は通常色ならレガルの蒼角、色違いなら宮殿の星冠を入手すると進化できるよ。')
# Preserve records and nicknames. Only update old generated labels.
for k,old,new in [('regal','レガル（幼体）','レガル'),('crown','シルヴァ（幼体）','シルヴァ')]:
 sub(' m.kind='+k+'Kind;addCatalogMonster(m);'," const oldName=m.name;if(m.name==='"+old+"')m.name='"+new+"';\n m.kind="+k+"Kind;addCatalogMonster(m);")
 sub('m.kind='+k+'Cub;c.friends.length','m.kind='+k+'Cub;m.name=oldName;c.friends.length')
assert 'loopClear?null:' in s and s.count('撃破ドロップ')==2 and 'regal-drops' not in s
result=re.sub(rb'@@asset(\d+)@@',lambda m:blobs[int(m[1])],s.encode())
P(sys.argv[2]).write_bytes(result)
print('1.26.96',len(result),sha(result))
