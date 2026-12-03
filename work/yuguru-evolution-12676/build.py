"""Add the Yuguru debut to both checked editions of v1.26.75."""
import hashlib
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD, VERSION = '1.26.75', '1.26.76'
BANK_NAME = f'town-unlocks-{VERSION}.js'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def edits(game):
    compact = b'function recordTreasure(e)' in game
    changes = []
    def replace(old,new,count=1):
        a,b=old.encode(),new.encode()
        if game.count(a)!=count:
            raise ValueError(f'Unexpected anchor count {game.count(a)} for {old[:60]}')
        changes.extend((m.start(),m.end(),b) for m in re.finditer(re.escape(a),game))
    ranch,actor,adult = ('Se','t','Ar') if compact else ('state','monster','yuguruAdultKind')
    # Keep the event inside the existing inventory + catalog save transaction.
    # Missing key means the old format. An empty array means viewed, even after release.
    change=f'{actor}.kind={adult};'
    replace(change, f"""const debut=!('yuguruDebut' in {ranch}) &&
    !{ranch}.catalog.friends.includes({adult}) && !{ranch}.catalog.shinies.includes({adult}) &&
    !{ranch}.monsters.some(m=>m.kind==={adult}) && !{ranch}.restingMonsters.some(m=>m.kind==={adult});
  if(debut){ranch}.yuguruDebut=[{{kind:'evolution',shiny:!!{actor}.shiny}}];
  """+change)
    revert='t.kind=Lr;if(s===undefined)' if compact else 'monster.kind=yuguruKind;\n    if(stock===undefined)'
    replace(revert,f'if(debut)delete {ranch}.yuguruDebut;\n    '+revert)
    toast=f"toast({actor}.name+'が'+({actor}.shiny?'色違いの':'')+'ユグルの成体に進化したよ！','success');"
    replace(toast, """if(debut){
    hideModal();
    rareDiscovery.showDebut();
  }else """+toast)

    pending='    if (scene) return scene.queue;'
    replace(pending,pending+'\n    if (owner?.yuguruDebut?.length) return owner.yuguruDebut;')
    bind="    if (owner && 'hatchQueue' in owner) {"
    replace(bind,"""    if (owner && 'yuguruDebut' in owner) {
      const entry=Array.isArray(owner.yuguruDebut) && owner.yuguruDebut[0];
      owner.yuguruDebut=entry?.kind==='evolution' && typeof entry.shiny==='boolean' &&
        owner.catalog?.friends?.includes("""+adult+""") ? [entry] : [];
    }
"""+bind)
    replace("""    const title = hatching ? 'たまごがかえった！' : 'レア発見！';
    if (card.dataset.kind !== (hatching ? 'hatch' : 'discovery')) {
      card.dataset.kind = hatching ? 'hatch' : 'discovery';""",
    """    const debut = pending()[0]?.kind === 'evolution';
    const title = debut ? 'ユグルが進化した！' : hatching ? 'たまごがかえった！' : 'レア発見！';
    const type = debut ? 'evolution' : hatching ? 'hatch' : 'discovery';
    if (card.dataset.kind !== type) {
      card.dataset.kind = type;""")
    replace('  return {record,recordHatch,bindRanch,covered,eggshell};',"""  function showDebut(){
    update();
    if(card && !card.hidden && !scene)card.scrollIntoView({block:'nearest',inline:'nearest'});
  }
  return {record,recordHatch,bindRanch,covered,eggshell,showDebut};""")
    replace('    const item=hatch ?',"""    const debut=kind==='evolution';
    const item=debut ? {name:'ユグルの成体',rarity:'UR'} : hatch ?""")
    replace('    if(hatch) {\n      s.open=3040;',"""    if(debut) {
      prepareEvolution(s);
    } else if(hatch) {
      s.open=3040;""")
    replace('    heading.textContent=pattern?',"""    heading.textContent=debut?'ユグルの進化':pattern?""")
    replace('        if(pattern)paintPattern(s,time);',"""        if(debut)paintEvolution(s,time);
        else if(pattern)paintPattern(s,time);""")
    replace("      if(s.kind==='hatch'){hatchSound", """      if(s.kind==='evolution'){evolutionSound(note,scrape,open);return;}
      if(s.kind==='hatch'){hatchSound""")
    replace('    const twoWaves=hatch||pattern;\n    const onset=pattern?420:880,settled=s.open-480;',"""    const growing=s.kind==='evolution',twoWaves=hatch||pattern||growing;
    const onset=growing?700:pattern?420:880,settled=s.open-(growing?720:480);""")
    replace('wave*(pattern?880:800)','wave*(growing?1160:pattern?880:800)')
    replace('(1-wave)*(pattern?890:820)','(1-wave)*(growing?1160:pattern?890:820)')
    replace('const colors=cometColors[hatch||s.ur?(i+wave)%3:0];',
            'const colors=growing?groveLights[(i+wave)%2]:cometColors[hatch||s.ur?(i+wave)%3:0];')
    code=(HERE/'evolution.js').read_text()
    if compact:
        code=re.sub(r'\byuguruKind\b','Lr',code)
        code=re.sub(r'\byuguruAdultKind\b','Ar',code)
    marker='  function showCaption(s) {'
    replace(marker,code+'\n'+marker)
    replace('</head>','<style>\n'+(HERE/'evolution.css').read_text()+'</style>\n</head>')
    replace(OLD,VERSION,3)
    replace('色違いの孵化とSSR装備の型紙発見演出','ユグルの初進化演出')
    return sorted(changes)

def build(base,repo,dest,web_only=False):
    shared=runpy.run_path(str(repo/'work/round-flowers-12673/build.py'))['build']
    shared.__globals__.update(edits=edits,OLD=OLD,VERSION=VERSION,BANK_NAME=BANK_NAME)
    shared(base,repo,dest,web_only)

if __name__=='__main__':
    build(ROOT/'releases'/OLD,ROOT,Path(sys.argv[1]).resolve(),'--web-only' in sys.argv)
