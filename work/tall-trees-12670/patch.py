"""Apply the tall, ground-anchored woodland art to either uncompressed game edition."""
import re
from pathlib import Path

ATLAS_PATTERN = rb"(?m)^const woodlandTreeArt = (\{[^\n]+\});"
OLD_SCALER = rb"// Draw the original four-way art at a larger pixel scale\.[\s\S]*?(?=function gardenMapFrame\()"
VIEW = b"""
const woodlandTreeView = {size:96, groundY:88};
function woodlandPlotRect(origin, tileWidth) {
  const unit = tileWidth / 64, size = woodlandTreeView.size * unit;
  return {x:origin.x - size / 2, y:origin.y + tileWidth / 4 - woodlandTreeView.groundY * unit, w:size, h:size};
}"""
WEB_RECT = b"    return {x:origin.x-m.h*T,y:origin.y-size/2,w:size,h:size};"
WEB_TREE_RECT = b"    if (Object.hasOwn(woodlandTreeArt,b.type)) return woodlandPlotRect(origin,size);\n"
COMPACT_RECT = b"return{x:n.x-t.h*P,y:n.y-o/2,w:o,h:o}"
COMPACT_TREE_RECT = b"if(Object.hasOwn(woodlandTreeArt,e.type))return woodlandPlotRect(n,o);"
OLD_LOOKUP = b"return woodlandTreeFrame(b.type, validFacing(f));"
NEW_LOOKUP = b"return townNativeFrame(b.type, validFacing(f), woodlandTreeArt).canvas;"
OLD_GLOW = b"  g.translate(rect.x, rect.y);\n  g.scale(rect.w / 64, rect.h / 64);"
NEW_GLOW = b"""  const unit = rect.w / woodlandTreeView.size;
  g.translate(rect.x + rect.w / 2, rect.y + woodlandTreeView.groundY * unit);
  g.scale(unit, unit);
  g.translate(-32, -48);"""

def edits(data, atlas):
    def one(old, new):
        if data.count(old) != 1:
            raise ValueError(f"Unexpected number of matching code sections: {old[:55]!r}")
        start = data.index(old)
        return start, start + len(old), new

    match, = re.finditer(ATLAS_PATTERN, data)
    scaler, = re.finditer(OLD_SCALER, data)
    rect, tree_rect = (WEB_RECT, WEB_TREE_RECT) if WEB_RECT in data else (COMPACT_RECT, COMPACT_TREE_RECT)
    return sorted([
        (match.start(1), match.end(), atlas + b";" + VIEW),
        (scaler.start(), scaler.end(), b""),
        one(OLD_LOOKUP, NEW_LOOKUP),
        one(rect, tree_rect + rect),
        one(OLD_GLOW, NEW_GLOW)
    ])

def apply(data, changes):
    pieces = []
    cursor = 0
    for lo, hi, replacement in changes:
        if lo < cursor:
            raise ValueError("Overlapping changes")
        pieces.extend([data[cursor:lo], replacement])
        cursor = hi
    return b"".join([*pieces,data[cursor:]])

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("input", "atlas", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    original = args.input.read_bytes()
    args.output.write_bytes(apply(original, edits(original, args.atlas.read_bytes())))
