"""Register the native PNGs in a lossless atlas and make its embedded offline miniature."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
WIDTH = 768
NAMES = ('down', 'left', 'up', 'right')
ALIGN = 4


def align(n):
    return (n + ALIGN - 1) // ALIGN * ALIGN


def make(out):
    layout = json.loads((HERE / 'src/anchors.json').read_text())
    places = json.loads((HERE / 'src/places.json').read_text())
    frames = {}
    tiles = []
    for place, spec in sorted(places.items()):
        with ZipFile(HERE / 'art' / (place + '.zip')) as archive:
            assert all(face + '.png' in archive.namelist() for face in NAMES)
            for name in sorted(archive.namelist()):
                face, _, layer = Path(name).stem.partition('-')
                img = Image.open(BytesIO(archive.read(name))).convert('RGBA')
                side = spec['w'] * 64
                assert img.size == (side, side)
                left, top, right, bottom = img.getbbox()
                rect = [0, 0, right-left, bottom-top, left, top, side]
                frames[f'{place}/{NAMES.index(face)}/{layer or "day"}'] = rect
                tiles.append((img.crop((left, top, right, bottom)), rect))
    x = y = row = 0
    for tile, rect in sorted(tiles, key=lambda pair: -pair[0].height):
        if x + tile.width > WIDTH:
            x = 0
            y += align(row) + ALIGN
            row = 0
        rect[:2] = [x, y]
        x += align(tile.width) + ALIGN
        row = max(row, tile.height)
    height = align(y + row)
    atlas = Image.new('RGBA', (WIDTH, height))
    for tile, rect in tiles:
        atlas.paste(tile, rect[:2])
    out.mkdir(parents=True, exist_ok=True)
    atlas.save(out / 'full.webp', lossless=True, exact=True, method=6)
    small = atlas.resize((WIDTH//ALIGN,height//ALIGN), Image.Resampling.NEAREST)
    small.save(out / 'small.webp', 'WEBP', quality=47, method=6)
    layout.update(width=WIDTH, height=height, frames=frames)
    (out / 'layout.json').write_text(json.dumps(layout, separators=(',', ':'))+'\n')
    print(len(places), 'places,', len(frames), 'layers,', (out/'full.webp').stat().st_size, (out/'small.webp').stat().st_size, flush=True)


if __name__ == '__main__':
    make(HERE / 'atlas')
