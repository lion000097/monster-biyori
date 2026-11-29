"""Build a review candidate from the verified 1.26.10 web and standalone editions."""
from pathlib import Path
from hashlib import sha256
import argparse
import base64
import re
import runpy

HERE = Path(__file__).resolve().parent
OLD = '1.26.10'
VERSION = '1.26.11'
TITLE = '宮殿の白いタイルと夜の街灯'
WEB_HASH = 'f75356a7ebffce0befec173a045ae684358f7580f38321ed5390fc3b7ffd5461'
LAUNCHER_HASH = '7d76938d1baee60d540605ea820aa504de8c81aeb86d8b2c47f8e8afc13bc5dd'


def patch(source, compact=False):
    def one(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f'{source.count(old)} occurrences of {old[:150]!r}')
        source = source.replace(old, new, 1)

    def editions(web, launcher, new_web, new_launcher):
        one(launcher, new_launcher) if compact else one(web, new_web)

    one("GAME_APP_VERSION='"+OLD+"'", "GAME_APP_VERSION='"+VERSION+"'")
    one('Ver.'+OLD+' |', 'Ver.'+VERSION+' |')
    footer = re.search(r'Ver\.'+re.escape(OLD)+r' — [^<>]+</footer>', source)[0]
    one(footer, 'Ver.'+VERSION+' — '+TITLE+'</footer>')

    # Prices and the reversible save representation feed both single and row placement.
    one('Object.freeze({stone:100,brick:500})', 'Object.freeze({stone:100,brick:500,white:100})')
    var = 'n' if compact else 'value'
    one(f"{var}==='brick'?'brick':'road'", f"({var}==='brick'||{var}==='white')?{var}:'road'")
    var = 'e' if compact else 'mode'
    one(f"{var}==='brick'?'brick':false", f"({var}==='brick'||{var}==='white')?{var}:false")
    var = 't[i]' if compact else 'surfaces[key]'
    one(f"({var}===true||{var}==='brick')",
        f"({var}===true||{var}==='brick'||{var}==='white')")
    mode = 'e' if compact else 'mode'
    one(f"({mode}==='brick'?'レンガ':'石')+'のタイルを置くには'",
        f"({mode}==='white'?'宮殿の白いタイル':{mode}==='brick'?'レンガのタイル':'石のタイル')+'を置くには'")
    one("brick:'レンガのタイルの設置'", "brick:'レンガのタイルの設置',white:'宮殿の白いタイルの設置'")
    for message in ['（1マス500G）', 'を配置中（1マス500G）']:
        key = 'brick' if compact else "'brick'"
        original = key + ":'🧱 レンガのタイル" + message + "'"
        one(original, original + ",white:'⬜ 宮殿の白いタイル" + message.replace('500G','100G') + "'")
    control = re.search(r'<button [^<>]*data-v16-action="terrain" data-id="brick">[^<]+</button>', source)[0]
    one(control, control + control.replace('brick','white').replace('🧱 レンガのタイル（500G）','⬜ 宮殿の白いタイル（100G）'))
    one('石のタイルは1マス100G、レンガのタイルは1マス500G。どちらも道として使えるよ。',
        '石のタイルと宮殿の白いタイルは1マス100G、レンガのタイルは1マス500G。どれも道として使えるよ。')

    modules = (HERE/'paving.js').read_text() + (HERE/'lamps.js').read_text()
    if compact:
        modules = '\n'.join(line.strip() for line in modules.splitlines()
                            if line.strip() and not line.lstrip().startswith('//'))
    one('async function loadMeadowTerrain(', modules + '\nasync function loadMeadowTerrain(')
    # Capture palace origins once per terrain rebuild. A cache entry under a transparent
    # threshold must be invalidated when the neighbouring palace is turned or moved.
    editions('function paintGround(g,season,bounds,objects){', 'function paintGround(e,t,n,o){',
             "function paintGround(g,season,bounds,objects){\n  const palaces=state.buildings.filter(b=>b.type==='palace');",
             "function paintGround(e,t,n,o){const palaces=Se.buildings.filter(b=>b.type==='palace');")
    editions('function tile(x, y, season, kind) {', 'function tile(e,t,n,o){',
             "function tile(x, y, season, kind, palaces = []) {\n    if(kind==='white')return palaceRoadTile(x,y,palaces).canvas;",
             "function tile(e,t,n,o,palaces=[]){if(o==='white')return palaceRoadTile(e,t,palaces).canvas;")
    editions("kind => kind === 'brick' ? 5", "e=>e==='brick'?5",
             "kind => kind === 'white' ? 6 : kind === 'brick' ? 5", "e=>e==='white'?6:e==='brick'?5")
    editions('const sill = open ? threshold(x,y) : null;', 'const x=f?threshold(e,t):null;',
             'const sill = open ? threshold(x,y) : null;\n    const whiteSill=sill?.layer===6?palaceRoadTile(x,y,palaces):null;',
             'const x=f?threshold(e,t):null;const whiteSill=x?.layer===6?palaceRoadTile(e,t,palaces):null;')
    editions('sill?.side,sill?.layer,sill?.minus,sill?.plus]', 'x?.side,x?.layer,x?.minus,x?.plus]',
             'sill?.side,sill?.layer,sill?.minus,sill?.plus,whiteSill?.key]', 'x?.side,x?.layer,x?.minus,x?.plus,whiteSill?.key]')
    editions('color=material[sill.layer*area+pos]', 'E=h[x.layer*l+m]',
             'color=whiteSill?whiteSill.pixels[p.at]:material[sill.layer*area+pos]',
             'E=whiteSill?whiteSill.pixels[g.at]:h[x.layer*l+m]')
    editions("meadowTerrain.tile(x,y,season,kind):groundArt(x,y,season,kind==='brick'?'road':kind)",
             "Bt.tile(s,n,t,l):groundArt(s,n,t,l==='brick'?'road':l)",
             "meadowTerrain.tile(x,y,season,kind,palaces):kind==='white'?palaceRoadTile(x,y,palaces).canvas:groundArt(x,y,season,kind==='brick'?'road':kind)",
             "Bt.tile(s,n,t,l,palaces):l==='white'?palaceRoadTile(s,n,palaces).canvas:groundArt(s,n,t,l==='brick'?'road':l)")
    editions("if(!meadowTerrain){\n       g.strokeStyle=kind==='stone'", "if(!Bt){e.strokeStyle=l==='stone'",
             "if(!meadowTerrain&&kind!=='white'){\n       g.strokeStyle=kind==='stone'", "if(!Bt&&l!=='white'){e.strokeStyle=l==='stone'")

    # Apply the same tiny registered cutouts to the embedded and downloadable art banks.
    rects = (HERE/'trim-rects.json').read_text().strip()
    png = base64.b64encode((HERE/'palace-trim.png').read_bytes()).decode('ascii')
    marker = 'const townFacilities1263 = (() => {'
    one(marker, marker + '\n  const trimRects='+rects+";\n  const trim=new Image();trim.src='data:image/png;base64,"+png+"';")
    if compact:
        one('Promise.all([image.decode(),strip?.decode()])', 'Promise.all([image.decode(),strip?.decode(),trim.decode()])')
    else:
        start = source.index(marker)
        end = source.index('function paste(', start)
        original = source[start:end]
        one(original, original.replace('return image.decode().then(', 'return Promise.all([image.decode(),trim.decode()]).then('))
    one('      paste(g,base);', "      paste(g,base);\n      const cut=entry==='palace'&&trimRects[face];\n      if(cut)g.drawImage(trim,...cut,cut[2],cut[3]);")

    # Preserve the acorn observation clock but restrict the map's light to the actual glass.
    editions('phase75:villageAdditions75[site.type]&&!preview?phase75(site):0',
             'phase75:K[e.type]&&!n?phase75(e):0',
             "phase75:villageAdditions75[site.type]&&!preview&&site.type!=='acornLamp'?phase75(site):0",
             "phase75:K[e.type]&&!n&&e.type!=='acornLamp'?phase75(e):0")
    editions('ctx.drawImage(art,rect.x,rect.y,rect.w,rect.h);\n  if(!preview){\n    if(facility)townFacilities1263.place(ctx,facility,rect);',
             'z.drawImage(m,f.x,f.y,f.w,f.h);if(!o){if(facility)townFacilities1263.place(z,facility,f);',
             """const lamp=!preview&&(state.hour>=18||state.hour<6)&&streetLampFrame(b.type,facing,art);
  if(lamp)streetLampHalo(ctx,rect,lamp);
  ctx.drawImage(lamp?lamp.art:art,rect.x,rect.y,rect.w,rect.h);
  if(!preview){
    if(facility||lamp)townFacilities1263.place(ctx,facility||lamp,rect);""",
             "const lamp=!o&&(Se.hour>=18||Se.hour<6)&&streetLampFrame(e.type,t,m);if(lamp)streetLampHalo(z,f,lamp);z.drawImage(lamp?lamp.art:m,f.x,f.y,f.w,f.h);if(!o){if(facility||lamp)townFacilities1263.place(z,facility||lamp,f);")
    if compact:
        # This block contains straight-line JavaScript with no multi-line strings.
        # Its standalone comments and indentation can be omitted in the packed edition.
        start = source.index(marker)
        end = source.index('// Thumbnail canvases', start)
        block = source[start:end]
        block = '\n'.join(line.strip() for line in block.splitlines()
                          if line.strip() and not line.lstrip().startswith('//'))
        source = source[:start]+block+'\n'+source[end:]
    return source


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path, help='1.26.10 root with game.html and releases/')
    parser.add_argument('out', type=Path)
    parser.add_argument('--repo', type=Path, default=HERE.parents[1])
    parser.add_argument('--raw-launcher', type=Path)
    args = parser.parse_args()
    web = (args.base/'game.html').read_bytes()
    launcher = (args.base/'releases'/OLD/'launcher-game.html').read_bytes()
    assert sha256(web).hexdigest() == WEB_HASH and sha256(launcher).hexdigest() == LAUNCHER_HASH
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'game.html').write_text(patch(web.decode()))
    codec = runpy.run_path(str(args.repo/'work/scene-camera-12581/build.py'))
    raw = patch(codec['unpack_launcher'](launcher.decode()), True)
    if args.raw_launcher: args.raw_launcher.write_text(raw)
    packed = codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,
                           zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed) == raw
    data = packed.encode()
    (args.out/'launcher-game.html').write_bytes(data)
    print('Standalone HTML:', len(data), 'bytes', flush=True)
    assert len(data) <= 4*1024**2

if __name__=='__main__': main()
