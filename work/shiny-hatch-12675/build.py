"""Build the approved shiny egg scenes and SSR equipment patterns on top of the shipped discovery presenter."""
import hashlib
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD, VERSION = '1.26.74', '1.26.75'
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
    actor,notice=('i','s') if compact else ('m','hatchNotice')
    replace(f"message({notice},'success');if({actor}.shiny)recordImportantNews12558('shiny',{notice});",
            f"if({actor}.shiny)rareDiscovery.recordHatch({actor});else message({notice},'success');")
    key,quiet,store,gear=('e','t','Se','Ke') if compact else ('id','silent','state','equipmentInfo12512')
    learned=f"{store}.equipmentBlueprints12513[{key}]=true;"
    replace(learned, f"const firstSSR=!hasEquipmentBlueprint12513({key})&&{gear}[{key}].rarity==='SSR';"+
            learned+f"if(firstSSR)rareDiscovery.record('pattern',{key});")
    # Keep the ranch history but let the waiting card be the single popup for a new SSR.
    notice=f"if(!{quiet})message('📜 「'+{gear}[{key}].name+'」の型紙を見つけたよ！','success');"
    replace(notice,notice.replace("'success'","firstSSR?undefined:'success'"))
    # A hatchling continues to move and work. Its map portrait stays inside a shell until the reveal.
    obj,canvas=('o_$43','z') if compact else ('o','ctx')
    marker=f'  const onsen=monster&&onsenVisual130({obj});'
    replace(marker,f"""  if(monster && {obj}.shiny && rareDiscovery.covered({obj}.id)){{
    const point=projectGround({obj}.x+.5,{obj}.y+.5);
    {canvas}.drawImage(rareDiscovery.eggshell().whole,Math.round(point.x)-10,
      Math.round(point.y-22-bridgeRise({obj}.x,{obj}.y)),20,25);
    return;
  }}
"""+marker)
    previous=HERE.parent/'rare-discovery-12674'
    chest=(previous/'treasure-scene.js').read_text().replace('startChestSound','startSceneSound')
    chest=chest.replace('      const open=s.open/1000;',"""      const open=s.open/1000;
      if(s.kind==='hatch'){hatchSound(note,scrape,open);return;}
      if(s.kind==='pattern'){patternSound(note,scrape,open);return;}""")
    script=(HERE/'discovery.js').read_text()
    for key,part in [('treasure-scene',chest),('edge-tides',(HERE/'edge-tides.js').read_text()),
                     ('hatch-scene',(HERE/'hatch.js').read_text()),
                     ('pattern-scene',(HERE/'pattern.js').read_text())]:
        marker=f'  // <{key}>'
        assert script.count(marker)==1
        script=script.replace(marker,part.rstrip())
    if compact:
        aliases=dict(runpy.run_path(str(previous/'build.py'))['COMPACT'],SPECIES='J',equipmentInfo12512='Ke',bossEquipment12513='tt')
        script=re.sub(r'\b(?:'+'|'.join(aliases)+r')\b',lambda m:aliases[m[0]],script)
    start=game.index(b'// The queue belongs to the ranch save.')
    end=game.index(b'claimSave12556();',start)
    assert game[start:end].rstrip().endswith(b'return result;\n};')
    changes.append((start,end,script.encode()+b'\n'))
    replace('</head>','<style>\n'+(HERE/'hatch.css').read_text()+(HERE/'pattern.css').read_text()+'</style>\n</head>')
    replace(OLD,VERSION,3)
    replace('レアお宝・素材の発見演出','色違いの孵化とSSR装備の型紙発見演出')
    return sorted(changes)

def build(base,repo,dest,web_only=False):
    shared=runpy.run_path(str(repo/'work/round-flowers-12673/build.py'))['build']
    shared.__globals__.update(edits=edits,OLD=OLD,VERSION=VERSION,BANK_NAME=BANK_NAME)
    shared(base,repo,dest,web_only)

if __name__=='__main__':
    build(ROOT/'releases'/OLD,ROOT,Path(sys.argv[1]).resolve(),'--web-only' in sys.argv)
