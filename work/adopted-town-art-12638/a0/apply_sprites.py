"""Apply the two reviewed sprites to a v1.26.35 web or unpacked launcher HTML."""
from pathlib import Path
import argparse
import base64

def apply(source, atlas):
    # Facility thumbnails, the unlock cards and the map use these same four canvases.
    # The source image uses the existing 192/128-square frames and their original ground pivots.
    code = """
const nurseryAndFountainViews = await (async () => {
  const sheet = new Image();
  sheet.src = 'data:image/png;base64,ATLAS_BYTES';
  await sheet.decode();
  function frames(size, row) {
    return Array.from({length: 4}, (_, facing) => {
      const canvas = document.createElement('canvas');
      canvas.width = canvas.height = size;
      const paint = canvas.getContext('2d');
      paint.imageSmoothingEnabled = false;
      paint.drawImage(sheet, facing * size, row, size, size, 0, 0, size, size);
      return canvas;
    });
  }
  return new Map([['greenhouse212', frames(192, 0)], ['fountain211', frames(128, 192)]]);
})();
""".replace('ATLAS_BYTES', base64.b64encode(atlas).decode('ascii'))
    web = 'const previousFacilityArt = spriteBuildingV161;'
    small = 'const Kl=spriteBuildingV161;'
    if web in source:
        anchor = web
        match = '  const direction = validFacing(facing);\n  if (ranchSheets130[type]'
        replacement = '  const direction = validFacing(facing);\n  if (nurseryAndFountainViews.has(type)) return nurseryAndFountainViews.get(type)[direction];\n  if (ranchSheets130[type]'
    else:
        anchor = small
        match = 'const o=validFacing(n);if(gn[e]&&Object.hasOwn(Kt,e))'
        replacement = 'const o=validFacing(n);if(nurseryAndFountainViews.has(e))return nurseryAndFountainViews.get(e)[o];if(gn[e]&&Object.hasOwn(Kt,e))'
    if source.count(anchor) != 1 or source.count(match) != 1 or 'const nurseryAndFountainViews =' in source:
        raise ValueError('The expected original artwork entry point was not found exactly once.')
    start = "(async()=>{'use strict';"
    if source.count(start) != 1:
        raise ValueError('The game startup entry point is ambiguous.')
    return source.replace(start, start + code, 1).replace(match, replacement, 1)

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    a.output.write_text(apply(a.source.read_text(),Path(__file__).with_name('sheet.png').read_bytes()))
