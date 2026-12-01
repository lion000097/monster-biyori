"""Build opacity corrections from the native four-by-three indexed town sheets."""
import base64
import zlib
from collections import deque
from pathlib import Path

from PIL import Image

# Colours that occur in the old matte can also occur inside the animal.
# Only flood them from clear pixels or a specifically identified antenna gap.
# A shallow limit protects the lighter fur, scales and crystal facets.
MATTE = {
    "wild_花びらアゲハ": ("fef2de fcdfd1 fad2c6", None),
    "wild_炭火ガ": ("fdeac1 fbd187", None),
    "wild_振り子グモ": ("feec84", None),
    "wild_紫晶ヤモリ": ("fcdcca f6c9ca ecb7dd eab8b7 d3a0c9 c59ac0", 2),
    "wild_たねぼうしウズラ": ("feefc2 fadeb2 f5cf99", 2),
    "wild_水晶カブト": ("fdf3e6 eed7d4 d6bfd0 d4b0bd", 1),
    "wild_時計仕掛けのヘビ": ("f7e294 f4d985 e4bf6e", 1),
    "suika": ("fcf6dc faf2d7 f6e3c1 edcbad d8b489", 1),
    "kiri": ("faf2db e9e8c5 d3caad e0e1bb d0e2bb cfddb5 efdbc2 c1b9a3", 1),
}
ANTENNA_GAPS = {
    "wild_花びらアゲハ": {1: (39, 23), 4: (39, 20), 7: (30, 20), 10: (21, 23)},
    "wild_炭火ガ": {0: (51, 29), 3: (50, 25), 9: (12, 30)},
}


def neighbours(point):
    x, y = point
    return ((x-1, y), (x+1, y), (x, y-1), (x, y+1))


def cell_mask(cell, palette_ids, depth, gap):
    width, height = cell.size
    indices = cell.tobytes()
    solid = {(x, y) for y in range(height) for x in range(width) if indices[y*width+x]}
    matte = {p for p in solid if indices[p[1]*width+p[0]] in palette_ids}
    edge = {p for p in solid if any(q not in solid for q in neighbours(p))}
    remove = edge & matte
    if gap is not None:
        if gap not in matte:
            raise ValueError(f"Antenna gap moved at {gap}")
        remove.add(gap)
    queue = deque(remove)
    while queue:
        for p in neighbours(queue.popleft()):
            if p in matte and p not in remove:
                remove.add(p)
                queue.append(p)
    if depth:
        shell = edge
        for _ in range(1, depth):
            shell = shell | {q for p in shell for q in neighbours(p)}
        remove &= shell
    bits = bytearray((width*height+7)//8)
    for x, y in remove:
        pixel = y*width+x
        bits[pixel//8] |= 1 << (pixel%8)
    return bits


def make_masks(atlases):
    masks = {}
    for species, (swatches, depth) in MATTE.items():
        with Image.open(Path(atlases)/(species+".png")) as sheet:
            side = sheet.width//3
            if sheet.mode != "P" or sheet.info.get("transparency") != 0 or sheet.size != (side*3, side*4):
                raise ValueError(f"Unknown town atlas format for {species}")
            palette = bytes(sheet.getpalette())
            colors = set(swatches.split())
            ids = {i for i in range(len(palette)//3) if palette[3*i:3*i+3].hex() in colors}
            bits = bytearray()
            for tile in range(12):
                x, y = (tile%3)*side, (tile//3)*side
                cell = sheet.crop((x, y, x+side, y+side))
                bits.extend(cell_mask(cell, ids, depth, ANTENNA_GAPS.get(species, {}).get(tile)))
            masks[species] = base64.b64encode(zlib.compress(bits, 9)).decode("ascii")
    return masks
