"""Apply the accepted main-map terrain, stone artwork and priced brick road."""
from pathlib import Path
import base64
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
OLD, NEW = '1.26.0', '1.26.1'
BANK = f'town-terrain-{NEW}.js'
KEY = 'MBTownTerrain1261'

def uri(file):
    return 'data:image/png;base64,' + base64.b64encode((HERE/file).read_bytes()).decode()

def bank_bytes():
    return ('globalThis.' + KEY + '=' + json.dumps({'materials': uri('materials.png')},separators=(',', ':')) + ';\n').encode()

def patch(source, launcher=False):
    def one(old, new):
        nonlocal source
        if source.count(old) == 1:
            source = source.replace(old, new)
            return
        # The launcher trims indentation without changing these statements.
        pattern = r'[ \t]*\n[ \t]*'.join(re.escape(line.strip()) for line in old.splitlines())
        source, n = re.subn(pattern, lambda _: new, source)
        if n != 1:
            raise ValueError(f'{n} matches for {old[:100]}')
    one('もんすたー日和 Ver.1.26.0 |','もんすたー日和 Ver.1.26.1 |')
    one("GAME_APP_VERSION='1.26.0'", "GAME_APP_VERSION='1.26.1'")
    one('Ver.1.26.0 — おやすみ牧舎と街の表示</footer>', 'Ver.1.26.1 — 街の地面とレンガのタイル</footer>')
    one('const STONE_PRICE=100;', """const pavingPrices=Object.freeze({stone:100,brick:500});
function roadSurface(x,y){
  const value=state.stoneTiles[keyXY(x,y)];
  return value===true?'stone':value==='brick'?'brick':'road';
}
function storedSurface(mode){return mode==='stone'?true:mode==='brick'?'brick':false;}""")
    one('if(surfaces[key]===true&&', "if((surfaces[key]===true||surfaces[key]==='brick')&&")
    one('save.stoneTiles[key]=true;', 'save.stoneTiles[key]=surfaces[key];')
    one("stone:state.stoneTiles[key]===true", "stone:state.stoneTiles[key]||false")
    one("if(t.stone)state.stoneTiles[t.key]=true;", "if(t.stone)state.stoneTiles[t.key]=t.stone;")
    one("}else if(mode==='road'||mode==='stone'){\n   if(mode==='stone'&&from.stone)continue;", """}else if(mode==='road'||pavingPrices[mode]){
   const surface=storedSurface(mode);
   if(surface&&from.stone===surface)continue;""")
    one("to.stone=mode==='stone';\n   if(to.stone)gold+=STONE_PRICE;", "to.stone=surface;\n   gold+=pavingPrices[mode]||0;")
    one("(mode==='road'||mode==='stone'||mode==='roadErase')","(mode==='road'||pavingPrices[mode]||mode==='roadErase')")
    one("(stroke.mode==='road'||stroke.mode==='stone')","(stroke.mode==='road'||pavingPrices[stroke.mode])")
    one("['road','stone','roadErase'].includes(mode)", "(mode==='road'||mode==='roadErase'||pavingPrices[mode])")
    one("if(mode==='stone'&&state.stoneTiles[tile])return;\n if(mode==='stone'&&state.coins<STONE_PRICE)return toast('石のタイルを置くには100G必要だよ','error');",
        """const price=pavingPrices[mode]||0;
 if(price&&state.stoneTiles[tile]===storedSurface(mode))return;
 if(price&&state.coins<price)return toast((mode==='brick'?'レンガ':'石')+'のタイルを置くには'+price+'G必要だよ','error');""")
    one("terrainBeforeRoads(mode==='stone'?'road':mode,x,y)", "terrainBeforeRoads(price?'road':mode,x,y)")
    one("if(mode==='stone'&&isPath(x,y)){\n  state.stoneTiles[tile]=true;state.coins-=STONE_PRICE;bookExpense(STONE_PRICE);",
        "if(price&&isPath(x,y)){\n  state.stoneTiles[tile]=storedSurface(mode);state.coins-=price;bookExpense(price);")
    one("stone:'石のタイルの設置',roadErase:", "stone:'石のタイルの設置',brick:'レンガのタイルの設置',roadErase:")
    one("'stone':'🧱 石のタイル（1マス100G）'", "'stone':'🪨 石のタイル（1マス100G）','brick':'🧱 レンガのタイル（1マス500G）'")
    one("'stone':'🧱 石のタイルを配置中（1マス100G）'", "'stone':'🪨 石のタイルを配置中（1マス100G）','brick':'🧱 レンガのタイルを配置中（1マス500G）'")
    button='<button class="small-button ${terrainMode===\'stone\'?\'primary\':\'secondary\'}" data-v16-action="terrain" data-id="stone">🧱 石のタイル（100G）</button>'
    one(button,button.replace('🧱','🪨')+button.replace('stone','brick').replace('石のタイル','レンガのタイル').replace('100G','500G'))
    one('石のタイルは道として使えて1マス100G。','石のタイルは1マス100G、レンガのタイルは1マス500G。どちらも道として使えるよ。')
    one("const kind=isPath(x,y)?(state.stoneTiles[keyXY(x,y)]?'stone':'road'):isPond(x,y)?'pond':'grass';",
        "const kind=isPath(x,y)?roadSurface(x,y):isPond(x,y)?'pond':'grass';")
    one("g.drawImage(groundArt(x,y,season,kind),p.x-T,p.y);",
        "g.drawImage(meadowTerrain?meadowTerrain.tile(x,y,season,kind):groundArt(x,y,season,kind==='brick'?'road':kind),p.x-T,p.y);")
    one("if(kind==='road'||kind==='stone'){\n       g.strokeStyle=", "if(kind==='road'||pavingPrices[kind]){\n       if(!meadowTerrain){\n       g.strokeStyle=")
    one("}g.stroke();\n       if(wet&&rainPuddleAt", "}g.stroke();\n       }\n       if(wet&&rainPuddleAt")
    one("function drawSceneryAt(kind,x,y){","function drawSceneryAt(kind,x,y){\n  if(meadowTerrain){meadowTerrain.drawObstacle(ctx,kind,x,y);return;}")
    renderer=(HERE/'terrain.js').read_text()
    scenery=uri('scenery.png')
    initial=uri('materials-compact.png' if launcher else 'materials.png')
    decl=f"\nconst townScenery1261='{scenery}';\nlet meadowTerrain=await loadMeadowTerrain('{initial}',townScenery1261);\n"
    hook='const groundCache=new Map(),sceneryCache=new Map(),hitMasks=new WeakMap();'
    one(hook, renderer+decl+hook)
    if launcher:
        original="""function install(bank) {
    if (!valid(bank)) return false;
    for (const [id, asset] of Object.entries(bank)) townMotionSpecies.set(id, {...asset});
    return true;
  }"""
        one(original, """function install(bank) {
    if(!valid(bank))return false;
    apply(bank);
    return true;
  }""")
        one('async function loadTownArtBank(filename, version, digest, key, valid) {',
            '''function installTownMotion(bank){
  for(const [id,asset] of Object.entries(bank))townMotionSpecies.set(id,{...asset});
}
async function loadTownArtBank(filename, version, digest, key, valid, apply=installTownMotion) {''')
        sha=hashlib.sha256(bank_bytes()).hexdigest()
        anchor="loadTownArtBank('town-motion-1.25.96.js'"
        terrain_load=f"""loadTownArtBank('{BANK}','{NEW}','{sha}','{KEY}',
  bank=>typeof bank?.materials==='string' && bank.materials.startsWith('data:image/png;base64,'),
  async bank=>{{
    const full=await loadMeadowTerrain(bank.materials,townScenery1261);
    if(full){{meadowTerrain=full;nearGround=null;cachedOverview=null;}}
  }}).catch(()=>{{}});
"""
        one(anchor,terrain_load+anchor)
    return source
