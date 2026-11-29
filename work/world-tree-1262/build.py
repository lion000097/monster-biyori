"""Build the approved World Tree from both matching 1.26.1 distributions."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
OLD, VERSION = '1.26.1', '1.26.2'
BASE_WEB = '4ee1702d55b6434d2a0abd0dad9164de0b04097596c18b55ac5ee95fc49d3fb3'
APPROVED = 'a6be2e15a9c7a2ef7b33a9390ceb276bee27215f088ac2e7af1eca01e6f302db'
BANK = 'world-tree-1.26.2.js'
KEY = 'MBWorldTree1262'
TITLE = '星を宿す世界樹とその庭'
NAMES = json.loads((HERE/'images.json').read_text())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def uri(file):
    mime = 'png' if file.suffix == '.png' else 'webp'
    return f'data:image/{mime};base64,' + base64.b64encode(file.read_bytes()).decode()


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Unexpected source near {old[:75]}')
    return text.replace(old, new, 1)


def version(html):
    for a, b in [(f'Ver.{OLD} |',f'Ver.{VERSION} |'),
                 (f"GAME_APP_VERSION='{OLD}'", f"GAME_APP_VERSION='{VERSION}'"),
                 (f'Ver.{OLD} — 街の地面とレンガのタイル</footer>',f'Ver.{VERSION} — {TITLE}</footer>')]:
        html = once(html,a,b)
    return html


def renderer(images=None):
    js = (HERE/'renderer.js').read_text()
    for i, name in enumerate(NAMES):
        mark = '__worldTree/' + name + '__'
        if images is not None:
            js = once(js,mark,images[i])
        else:
            # The JSON row definitions use double quotes; all other URIs use single quotes.
            js, count = re.subn(r"""(['"])""" + re.escape(mark) + r"""\1""", f'images[{i}]', js)
            if count != 1:
                raise ValueError(name)
    return js


def compact_renderer(bank):
    js = renderer()
    # All eight stages now render a new floor. The previous courtyard builder
    # has no callers in the approved game.
    js = once(js,'  let court;\n','')
    start, stop = js.index('  function courtyard()'), js.index('  function art(level, facing)')
    js = js[:start]+js[stop:]
    js = once(js,'return {art, draw, available,courtyard};','return {art, draw, available};')
    js = js.replace('new Image()', 'makeImage()')
    small = [uri(HERE/'compact'/(n+'.webp')) for n in NAMES]
    return '''function makeWorldTreeArt1262(images) {
  const sprites=[];
  function makeImage() { const image=new Image(); sprites.push(image); return image; }
''' + js + '''  return {starTreeFront, growthArt, growingGarden, starGarden,
    decoded:()=>Promise.all(sprites.map(image=>image.decode()))};
}
const firstTreeArt=makeWorldTreeArt1262('''+json.dumps(small,separators=(',',':'))+''');
let {starTreeFront,growthArt,growingGarden,starGarden}=firstTreeArt;
function refreshWorldTree1262(){
  if(state){cachedOverview=null;paintVillageCanvases();renderTreeSummary();renderFacingPicker();}
}
firstTreeArt.decoded().then(refreshWorldTree1262).catch(()=>{});
loadTownArtBank('''+json.dumps(BANK)+','+json.dumps(VERSION)+','+json.dumps(digest(bank))+','+json.dumps(KEY)+''',
  value=>Array.isArray(value)&&value.length==='''+str(len(NAMES))+'''&&value.every(s=>typeof s==='string'&&s.startsWith('data:image/png;base64,')),
  value=>{
    const full=makeWorldTreeArt1262(value);
    full.decoded().then(()=>{
      ({starTreeFront,growthArt,growingGarden,starGarden}=full);
      refreshWorldTree1262();
    }).catch(()=>{});
  }).catch(()=>{});
'''


def integrate(source, block, launcher=False):
    source = once(source, "if(b?.type!=='worldtree'||!(level>=1&&level<5)||!Number.isInteger(day)",
                  "if(b?.type!=='worldtree'||!(level>=10&&level<25)||!Number.isInteger(day)")
    old = "const face=validFacing(facing),basin=worldTreeYardProps[0][face].find(prop=>prop[0]==='basin');"
    source = once(source, old+'\n'+('' if launcher else '  ')+'if(!basin)return null;',
                  "const face=validFacing(facing),water=growingGarden.water[face];")
    start = source.index('const direction=face===1?1:-1;',source.index('function treeBasinBirdFrame125'))
    end = source.index('const waterX=basin[1]+direction,waterY=basin[2]-10;',start) + len('const waterX=basin[1]+direction,waterY=basin[2]-10;')
    assert end-start < 230
    source = source[:start]+'const direction=face<2?-1:1; // Arrive from the side of the crown nearest the real bowl.\n  const [waterX,waterY]=water;'+source[end:]
    anim = "if(b.type==='worldtree')drawTreeGrowth255(b,rect,facing,worldAnimationMs);"
    source = once(source, anim, anim+"\n    if(b.type==='worldtree' && level>=30 && validFacing(facing)===0) starTreeFront.draw(rect.x,rect.y,rect.w,rect.h,worldAnimationMs);\n    else if(b.type==='worldtree') growthArt.effects(rect,level,validFacing(facing),worldAnimationMs);")
    start = "if (type === 'worldtree') {\n"
    if launcher:
        stop = source.index('\n}',source.index(start))
        source = source[:source.index(start)] + start + "return growthArt.frame(level,direction) || previousFacilityArt(type,level);" + source[stop:]
    else:
        source = once(source, start+"    const frame = worldTreeFrames",start+
                      "    const draft = growthArt.frame(level,direction);\n    if (draft) return draft;\n    const frame = worldTreeFrames")
    return once(source,'/* Town monster motion: generated source ends. */\nclaimSave12556();',
                '/* Town monster motion: generated source ends. */\n'+block+'claimSave12556();')


def launcher_sheets(source):
    # The three worldTreeFrames were the only items in these facility-sheet rows.
    # All other pixels are lossless. No game save or game rule is involved.
    source, n = re.subn(r"(facilitySheet\.src\s*=\s*')data:image/webp;base64,[^']+'",
                        lambda m:m[1]+uri(HERE/'compact/other-facilities.webp')+"'",source)
    if n != 1: raise ValueError('Missing facility sheet')
    source, n = re.subn(r'^const treeCrownAtlases=\{[^\n]+\};$', 'const treeCrownAtlases={};',source,flags=re.M)
    if n != 1: raise ValueError('Missing retired crown atlas')
    for target in sorted((HERE/'compact').glob('lossless-*.webp')):
        # Identify each original by its actual digest, independent of the text around it.
        old_hash=target.stem.removeprefix('lossless-')
        matches=[]
        for m in re.finditer(r'data:image/png;base64,([A-Za-z0-9+/=]{30000,})',source):
            if digest(base64.b64decode(m[1]))==old_hash:matches.append(m[0])
        if len(matches)!=1:raise ValueError('Missing original bitmap for '+target.name)
        source=once(source,matches[0],uri(target))
    return source


def build(repo, previous_zip, out):
    release = out/'releases'/VERSION
    release.mkdir(parents=True,exist_ok=True)
    manifest = json.loads((repo/'latest.json').read_text())
    if manifest['version'] != OLD: raise ValueError('The current release changed.')
    raw=(repo/'game.html').read_bytes()
    if digest(raw)!=BASE_WEB:raise ValueError('The browser game changed.')
    images=[uri(HERE/'art'/(n+'.png')) for n in NAMES]
    bank=('globalThis.'+KEY+'='+json.dumps(images,separators=(',',':'))+';\n').encode()
    approved=integrate(raw.decode(), renderer(images))
    if digest(approved.encode())!=APPROVED:raise ValueError('The game differs from the approved preview.')
    public=version(approved).encode()
    (out/'game.html').write_bytes(public)
    (release/'game.html').write_bytes(public)
    (release/BANK).write_bytes(bank)
    codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    previous=(repo/f'releases/{OLD}/launcher-game.html').read_bytes()
    if digest(previous)!=manifest['sha256']: raise ValueError('The preceding launcher changed.')
    # The preceding pack retained the readable source via this reproducible transform.
    full=codec['unpack_launcher']((repo/'releases/1.26.0/launcher-game.html').read_bytes().decode())
    paving=runpy.run_path(str(repo/'work/town-paving-1261/patch.py'))
    readable=paving['patch'](full,launcher=True)
    candidate=version(integrate(launcher_sheets(readable),compact_renderer(bank),launcher=True))
    with tempfile.TemporaryDirectory() as temp:
        before,after=Path(temp)/'input.html',Path(temp)/'min.html'
        before.write_text(candidate)
        subprocess.run(['node',str(HERE/'compact.cjs'),str(before),str(after)],check=True)
        minimized=after.read_text()
    packed=codec['pack'](minimized,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    if codec['unpack_launcher'](packed)!=minimized:raise ValueError('Failed to restore the complete launcher.')
    compact=packed.encode()
    print('Packed update',len(compact),'bytes',flush=True)
    if len(compact)>4*1024**2:raise ValueError('Launcher exceeds the 4 MiB distribution limit.')
    (release/'launcher-game.html').write_bytes(compact)
    notes={name:(HERE/name).read_bytes() for name in ['CHANGELOG.md','TESTING.md','PROGRESS.md']}
    for name,v in notes.items():(release/name).write_bytes(v)
    zipname=f'monster-biyori-{VERSION}.zip'
    with ZipFile(previous_zip) as old, ZipFile(release/zipname,'w') as new:
        if old.read('game.html')!=previous:raise ValueError('Incorrect preceding release ZIP.')
        for entry in old.infolist():
            n=entry.filename
            v=compact if n=='game.html' else notes[n] if n in notes else old.read(entry)
            new.writestr(entry,v)
            if n.endswith('.js') and '/' not in n:(release/n).write_bytes(v)
        atlas_entry=ZipInfo(BANK,(2026,11,29,0,0,0))
        new.writestr(atlas_entry,bank,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(release/zipname) as z:
        assert z.testzip() is None and z.read(BANK)==bank and z.read('game.html')==compact
    manifest.update(version=VERSION,html_url=manifest['html_url'].replace(OLD,VERSION),sha256=digest(compact))
    (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    newrow=re.sub(r'\d+\.\d+ MB',f'{(release/zipname).stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,newrow+'\n'+row.replace(' ・ 現行配布','')))
    (out/'PROGRESS.md').write_bytes(notes['PROGRESS.md']+b'\n'+(repo/'PROGRESS.md').read_bytes())
    print(VERSION,digest(public),digest(compact),digest(bank),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('repo','previous_zip','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    build(a.repo.resolve(),a.previous_zip.resolve(),a.output.resolve())
