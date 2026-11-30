"""Apply the lawn material to a v1.26.36 browser or unpacked launcher HTML."""
from pathlib import Path
import argparse
import base64

def apply(source, sheet, offline=None):
    startup = "(async()=>{'use strict';"
    header = "function gardenFrame(type,face,layer='base'){"
    cache = "  if(gardenFrames.has(id))return gardenFrames.get(id);"
    store = "gardenFrames.set(id,art);return art;"
    symbol = 'const gardenPlayLawnTexture ='
    if source.count(startup) != 1 or source.count(header) != 1 or symbol in source:
        raise ValueError("Expected one original garden renderer and one game entry point.")
    start = source.index(header)
    end = source.index('\n}', start) + 2
    old = source[start:end]
    if old.count(cache) != 1 or old.count(store) != 1:
        raise ValueError("The native garden frame cache differs from the reviewed code.")
    updated = old.replace(cache, """  const lawn = type==='monsterGarden' && (gardenOwned()&4);
  const cacheId = lawn ? id+'/play' : id;
  if(gardenFrames.has(cacheId))return gardenFrames.get(cacheId);""").replace(store,"""if(lawn){
    art.getContext('2d').drawImage(gardenPlayLawnTexture,validFacing(face)*256,0,256,144,0,112,256,144);
  }
  gardenFrames.set(cacheId,art);return art;""")
    loader = """
const gardenPlayLawnTexture = new Image();
gardenPlayLawnTexture.src='data:image/png;base64,LAWN_IMAGE';
await gardenPlayLawnTexture.decode();
""".replace('LAWN_IMAGE', base64.b64encode(sheet).decode('ascii'))
    if "const sheet=gardenFullSheet||gardenSheet;" in old:
        if offline is None:
            offline=Path(__file__).with_name('offline.webp').read_bytes()
        loader += """
const gardenPlayLawnOffline = new Image();
gardenPlayLawnOffline.src='data:image/webp;base64,FULL_FRAMES';
await gardenPlayLawnOffline.decode();
""".replace('FULL_FRAMES',base64.b64encode(offline).decode('ascii'))
        before = '  const sheet=gardenFullSheet||gardenSheet;'
        offline_route = """
  if(lawn && !gardenFullSheet){
    const row = ['base','base-lit','flowers','flowers-lit'].indexOf(layer);
    if(row>=0){
      const art=pixelSprite(256,256,g=>g.drawImage(gardenPlayLawnOffline,validFacing(face)*256,row*144,256,144,0,112,256,144));
      gardenFrames.set(cacheId,art);
      return art;
    }
  }
"""
        updated=updated.replace(before,offline_route+before,1)
    return (source[:start] + updated + source[end:]).replace(startup,startup+loader,1)

if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    args.output.write_text(apply(args.source.read_text(),Path(__file__).with_name('lawn.png').read_bytes()))
