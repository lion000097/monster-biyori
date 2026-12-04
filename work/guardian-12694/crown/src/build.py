"""Apply only the third-raid changes to private build 1.26.93-regal.2."""
from pathlib import Path as P
import base64,sys,hashlib,json,zlib
root=P(__file__).resolve().parent
read=lambda k:(root/k).read_text()
art=root.parent/'art'
src=P(sys.argv[1]).read_bytes()
assert hashlib.sha256(src).hexdigest()=='9e456c3ff0f22ea2eea81395f0a69012eb9f6a467c665eb83b31eaa22c6523cc'
s=src.decode()
def sub(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:110],s.count(a),n)
 s=s.replace(a,b)
def before(a,b):sub(a,b+'\n'+a)
def uri(name):
 return 'data:image/'+name.split('.')[-1]+';base64,'+base64.b64encode((art/name).read_bytes()).decode()
sub('1.26.93-regal.2','1.26.94-crown.1',3)
sub('【非公開・レイド】','【本人用・レイド】')
sub('非公開確認版　伝説級レイド','非公開確認版　樹冠の守護獣')
s=s.replace('biyori.private.regal93/','biyori.private.crown94/')
before('</head>','<style>'+read('crown.css')+'</style>')
s=s[:s.index('function sealedRaid93(')]+read('locks.js')+s[s.index('function regalPanel()'):]
before('const characterCache = new Map();',read('crown.js').replace('__CROWN_CELLS__',read('atlas.json')).replace('__CROWN_HALL__',uri('atrium.webp')))
before('function paintBossJournal(scene, t) {',read('intro.js'))
before('function regalEvolutionPanel(m){',read('evolve.js'))
before('  function preparePalace(s){',read('reveal.js'))
before(" regalSeal:{name:", """ crownSeal:{name:'樹冠のまもり',rarity:'UR',recipe:equipmentRecipe12513(24,6,70,1),attack:1.11,hp:18,defense:0,heal:0,recovery:{hp:.40,value:160},
  unlockHint:'レイド「樹冠の守護獣」初勝利・再戦・周回でUR型紙を抽選（1%）。習得後は工房で自動製作（素材24個・キラキラ6個、進行70）。',
  detail:'攻撃 +11%・味方HP +18。味方HP40%以下で行動すると味方HPを160回復（同じ装備は1戦に1回）'},""")
sub("...bossEquipment12513,'regalSeal'];","...bossEquipment12513,'regalSeal','crownSeal'];")
sub("...craftableEquipment12513.slice(0,-1),'yuguruBand','regalSeal'","...craftableEquipment12513.slice(0,-2),'yuguruBand','regalSeal','crownSeal'")
sub("if (id!=='regalSeal'&&!bossEquipment12513.includes(id))", "if (id!=='regalSeal'&&id!=='crownSeal'&&!bossEquipment12513.includes(id))")
sub("if(id==='regalSeal'&&!regalOpen())","if(id==='crownSeal')return crownOpen()?item.unlockHint:'未解放のレイド（3戦目）';if(id==='regalSeal'&&!regalOpen())")
before(" if(id==='regalSeal')return '<span class=", """ if(id==='crownSeal')return '<span class="equipment-pixel12514" data-equipment-art="crownSeal" aria-hidden="true" style="background-image:url("""+uri('talisman.png')+""");background-size:100% 100%"></span>';""")
sub("const source=e.source139==='regal'?", "const source=e.source139==='crown'?'レイドで発見 ・ 樹冠の守護獣のたまご ・ ':e.source139==='regal'?")
sub('placeRaidEggs();placeRegalEggs();','placeRaidEggs();placeRegalEggs();placeCrownEggs();')
sub("battle?.raid==='regal'?'👑", "battle?.raid==='crown'?'🌳 レイド　木漏れ日の拝殿':battle?.raid==='regal'?'👑")
sub("b.raid==='regal'?'伝説級", "b.raid==='crown'?'伝説級レイド ・ 樹冠の守護獣':b.raid==='regal'?'伝説級")
sub("b.raid==='regal'?'　レガルHP", "b.raid==='crown'?'　樹冠の守護獣HP ':b.raid==='regal'?'　レガルHP")
sub("stage==='regal'?'レガル'", "stage==='crown'?'樹冠の守護獣':stage==='regal'?'レガル'")
sub("(b.raid==='regal'?finishRegal:finishYuguru)", "(b.raid==='crown'?finishCrown:b.raid==='regal'?finishRegal:finishYuguru)",2)
sub("b.raid==='regal'?'蒼冠の咆哮！", "b.raid==='crown'?'根脈のうねり！ ':b.raid==='regal'?'蒼冠の咆哮！")
sub("b?.raid==='regal'?'RAID  REGAL'", "b?.raid==='crown'?'RAID  CROWN':b?.raid==='regal'?'RAID  REGAL'")
sub("if(b?.raid==='regal'&&regalHall.naturalWidth)", "if(b?.raid==='crown'&&crownHall.naturalWidth)g.drawImage(crownHall,0,143,896,238,0,0,400,106);else if(b?.raid==='regal'&&regalHall.naturalWidth)")
before("  if(kind===regalCub)return regalFrame","  if(kind===crownCub)return crownFrame(shiny?'cubShinyPortrait':'cubPortrait');if(kind===crownKind)return crownFrame(shiny?'shinyPortrait':'normalPortrait');")
before("  if(index===regalEnemy)return regalFrame","  if(index===crownEnemy)return crownFrame('battle');")
before('function townMotionAsset(monster) {',"townMotionSpecies.set('crownCub',{side:96,motion:'pair',four:true});townMotionSpecies.set('crown',{side:96,motion:'pair',four:true});")
sub('monster.kind===regalKind||monster.kind===regalCub','monster.kind===crownKind||monster.kind===crownCub||monster.kind===regalKind||monster.kind===regalCub')
before('  if(asset.four)return regalFrame',"""  if(monster.kind===crownCub||monster.kind===crownKind)return crownFrame((monster.kind===crownCub?(monster.shiny?'cubShiny':'cub'):(monster.shiny?'shiny':'normal'))+pose.facing+(state.speed>0?(pose.frame||0)%4:0));""")
sub("battle.raid==='regal'?3950", "battle.raid==='crown'?4250:battle.raid==='regal'?3950")
before("  if(scene.battle.raid==='regal'){paintRegalIntro", "  if(scene.battle.raid==='crown'){paintCrownIntro(g,t,reduced);copyCrownView(g.canvas);return}")
sub("if(scene.battle.raid==='regal'&&scene.battle===state.battle)", "if(['regal','crown'].includes(scene.battle.raid)&&scene.battle===state.battle)")
sub("(b.raid==='regal'||b.repeatRaid||b.raidRun12551)","(b.raid==='crown'||b.raid==='regal'||b.repeatRaid||b.raidRun12551)")
sub("biome:b.raid==='regal'?regal.biome", "biome:b.raid==='crown'?crown.biome:b.raid==='regal'?regal.biome")
sub("S.b.raid==='regal'?'レガル　戦闘を見る'", "S.b.raid==='crown'?'樹冠の守護獣　戦闘を見る':S.b.raid==='regal'?'レガル　戦闘を見る'")
sub("S.b.raid==='regal'?'蒼冠の咆哮'", "S.b.raid==='crown'?'根脈のうねり':S.b.raid==='regal'?'蒼冠の咆哮'",2)
sub("S.b.raid==='regal'?'レガルを撃破！'", "S.b.raid==='crown'?'樹冠の守護獣を撃破！':S.b.raid==='regal'?'レガルを撃破！'")
sub("let im=m.index===regalEnemy?", "let im=m.index===crownEnemy?crownFrame('battle'):m.index===regalEnemy?")
before("  if(S.b?.raid==='regal'&&regalHall.naturalWidth)", "  if(S.b?.raid==='crown'&&crownHall.naturalWidth)return [crownHall,0,0,crownHall.naturalWidth,crownHall.naturalHeight];")
sub("bg(g,F,B,S.b?.raid==='regal'?.5", "bg(g,F,B,S.b?.raid==='crown'?.56:S.b?.raid==='regal'?.5")
sub("else if(S.b?.raid!=='regal'&&[0,1,6,10,14].includes(a)", "else if(S.b?.raid!=='crown'&&S.b?.raid!=='regal'&&[0,1,6,10,14].includes(a)")
sub("const method=t.raid==='yuguru'","const method=t.raid==='crown'&&!crownOpen()?'未解放のレイド（3戦目）':t.raid==='yuguru'")
sub("found=owned.has(i)&&(t.raid!=='yuguru'", "found=owned.has(i)&&(t.raid!=='crown'||crownOpen())&&(t.raid!=='yuguru'")
before("    (found && t.raid==='yuguru'?", """    (found&&t.raid==='crown'?'<div class="relic-source192">'+(t.rarity==='UR'?'色違い':'通常色')+'の樹冠の守護獣の進化に使用（消費なし） ・ 所持 '+treasureCopies(i)+'個</div>':'')+""")
sub("  return item?.art?raidSprite(item.art)", "  if(item?.raid==='crown')return crownFrame(item.art);return item?.art?raidSprite(item.art)")
sub("...yuguruRelics.map(r=>treasureCopies(r.id))","...yuguruRelics.map(r=>treasureCopies(r.id)),...crownRelics.map(r=>state.treasures.includes(r.id))")
sub('${regalEvolutionPanel(m)}','${crownEvolutionPanel(m)}${regalEvolutionPanel(m)}')
sub('+regalEvolutionPanel(m)+yuguruEvolutionPanel(m)', '+crownEvolutionPanel(m)+regalEvolutionPanel(m)+yuguruEvolutionPanel(m)')
before("  if(category==='friend'&&(regalOpen()||isSeen(i))", """  if(category==='friend'&&(crownOpen()||isSeen(i))&&(i===crownCub||i===crownKind)){
    const hint=document.createElement('small');hint.className='relic-source192';
    hint.textContent=(i===crownKind?'入手：幼体から進化':'入手：樹冠の守護獣のたまご')+' ／ 通常色：SSR 根守りの石紋 ／ 色違い：UR 世界樹の金枝冠（入手済みで進化・消費なし）';card.appendChild(hint);
  }""")
before("    if (owner?.regalDebut?.length)", "    if(owner?.crownDebut?.length)return owner.crownDebut;")
before("    if(owner&&'regalDebut' in owner){","""    if(owner&&'crownDebut' in owner){
      const entry=Array.isArray(owner.crownDebut)&&owner.crownDebut[0];
      owner.crownDebut=entry?.id==='crown'&&entry.kind==='evolution'&&typeof entry.shiny==='boolean'&&owner.catalog?.friends?.includes(crownKind)?[entry]:[];
    }""")
sub("pending()[0].id==='regal'?", "pending()[0].id==='crown'?'樹冠の守護獣が進化した！':pending()[0].id==='regal'?")
sub("name:id==='regal'?regal.name","name:id==='crown'?crown.name:id==='regal'?regal.name")
sub("if(id==='regal')preparePalace(s);","if(id==='crown')prepareCrown(s);else if(id==='regal')preparePalace(s);")
sub("id==='regal'?'レガルの進化'", "id==='crown'?'樹冠の守護獣の進化':id==='regal'?'レガルの進化'")
sub("if(debut&&id==='regal')paintPalace(s,time);","if(debut&&id==='crown')paintCrown(s,time);else if(debut&&id==='regal')paintPalace(s,time);")
sub("if(state?.regalDebut?.length)rareDiscovery.refresh();","if(state?.regalDebut?.length||state?.crownDebut?.length)rareDiscovery.refresh();")
sub("if(id==='regalSeal'){\n      for(const r", """if(id==='crownSeal'){
      strokes.push([[-19,-16],[0,-23],[19,-16],[17,6],[0,22],[-17,6],[-19,-16]],[[0,14],[0,-13]],[[-13,-10],[0,0],[12,-12]],[[-12,0],[0,8],[13,0]],[[0,-8],[-6,-14]],[[0,-8],[6,-14]]);
    }else if(id==='regalSeal'){
      for(const r""")
sub('レガルの幼体はLv.100から仲間の詳細で無料進化できるよ。\'',"""レガルの幼体はLv.100から仲間の詳細で無料進化できるよ。'+(crownOpen()?' 樹冠の守護獣は通常色なら根守りの石紋、色違いなら世界樹の金枝冠の入手で進化できるよ。':' レガル初討伐と冒険15-5クリアで3体目のレイドが解放されるよ。')""")
sub('if(root.hidden||document.hidden||!belowTown86.onScreen())return;', '''const mirror=S.b?.raid==='crown'&&S.win===null?visibleCrownView():null;
  if(root.hidden||document.hidden||(!mirror&&!belowTown86.onScreen()))return;''')
sub('if(now-lastPaint>=1000/40||now<lastPaint){lastPaint=now;paintNow()}', '''if(now-lastPaint>=1000/40||now<lastPaint){lastPaint=now;paintNow();if(mirror)copyCrownView(root.querySelector('canvas'),mirror)}''')
P(sys.argv[2]).write_text(s)
