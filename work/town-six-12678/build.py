"""Prepare the preview using the project's web and compact entry points. No release or ZIP operations."""
from pathlib import Path
import hashlib, json,re,sys,runpy
HERE=Path(__file__).resolve().parent
OLD='1.26.77'
VERSION='1.26.78'
def sha(b):return hashlib.sha256(b).hexdigest()
def edits(src):
    compact=b'function townBuildingArt(e,t,n,o={}){' in src
    changes=[]
    def edit(before,after,count=1):
        b=before.encode()
        assert src.count(b)==count,(before,src.count(b))
        for m in re.finditer(re.escape(b),src):changes.append((m.start(),m.end(),after.encode()))
    bank=(HERE/'insert.js').read_text().replace('__BANK__',(HERE/'frames.json').read_text())
    # Install before first use. Only the stall is outside the native town registry.
    key='function townBuildingArt(e,t,n,o={}){' if compact else 'function townBuildingArt(type,level,facing,visual={}){'
    call='if(townSixPaint78.has(e))return townSixPaint78.read(e,n,o.phase75||0);' if compact else 'if(townSixPaint78.has(type))return townSixPaint78.read(type,facing,visual.phase75||0);'
    edit(key,bank+'\n'+key+'\n  '+call+'\n')
    key="spriteBuildingV161=function(e,t=1,n=0){if(e==='guild212'" if compact else "spriteBuildingV161=function(type,level=1,facing=0){\n  if(type==='guild212'"
    name,face=('e','n') if compact else ('type','facing')
    edit(key,key.replace('{',"{\n  if("+name+"==='stall')return townSixPaint78.read('stall',"+face+");\n",1))
    obj,face,art=('e','t','m') if compact else ('b','facing','art')
    glow="const glow=courtyardArt.localizedLight("+obj+".type,validFacing("+face+"),"
    edit(glow,"const glow=townSixPaint78.localized("+obj+".type,validFacing("+face+"),"+art+")||"+glow[11:])
    edit(OLD,VERSION,3)
    edit('しろガオのお届け便を改善','施設と装飾6種のドット絵を更新')
    return sorted(changes)
def render(data):
    changes=edits(data)
    for l,r,b in reversed(changes):data=data[:l]+b+data[r:]
    return data

BANK_NAME=f'town-unlocks-{VERSION}.js'
def build(base,repo,dest,web_only=False):
    shared=runpy.run_path(str(repo/'work/round-flowers-12673/build.py'))['build']
    shared.__globals__.update(edits=edits,OLD=OLD,VERSION=VERSION,BANK_NAME=BANK_NAME)
    shared(base,repo,dest,web_only)
