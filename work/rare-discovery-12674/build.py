"""Apply the discovery feature to both editions of the verified 1.26.73 game."""
import argparse
import base64
import hashlib
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD, VERSION = '1.26.73', '1.26.74'
BANK_NAME = f'town-unlocks-{VERSION}.js'
# Identifiers retained by the published compact edition.
COMPACT = {'state':'Se','TREASURE_ITEMS':'da','MATERIALS211':'Ai',
           'adventureChest':'Kd','exhibitMaterialSheet75':'Wf','audioTown75':'$f'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def edits(game):
    compact = b'function recordTreasure(e)' in game
    changes = []

    def replace(old, new, count=1):
        a, b = old.encode(), new.encode()
        if game.count(a) != count:
            raise ValueError(f'Unexpected number of anchors for {old[:80]!r}')
        changes.extend((m.start(),m.end(),b) for m in re.finditer(re.escape(a),game))

    if compact:
        # The old compact HTML changed two characters inside this WebP's base64.
        # WebKit waits for its successful decode before starting the ranch.
        tower, = re.finditer(rb"compactTowerAtlas\.src = 'data:image/webp;base64,([^']+)'", game)
        atlas = bytearray(tower[1])
        for marker in (b'LK+P+nBkJx', b'2H+P+5Texw'):
            if atlas.count(marker) != 1:
                raise ValueError('Unexpected compact tower atlas')
            index = atlas.index(marker) + 3
            atlas[index] = ord('T')
            start = tower.start(1) + index
            changes.append((start,start+1,b'T'))
        if sha(base64.b64decode(atlas,validate=True)) != '096ee9ccf404c0fddef50e1b6d9867bfdf60bf4af7c07bce4421b7faadf992b7':
            raise ValueError('Restored tower atlas differs from the original browser asset')

    # Insert only into the branch that writes the permanent first-discovery entry.
    for kind, marker, item in (
        ('treasure','Se.treasures.push(e);' if compact else 'state.treasures.push(id);','e' if compact else 'id'),
        ('material','Se.materialSeen211.push(i);message(' if compact else 'state.materialSeen211.push(id);message(','i' if compact else 'id'),
    ):
        pos = marker.index(';') + 1
        replace(marker,marker[:pos] + f"rareDiscovery.record('{kind}',{item});" + marker[pos:])
    # A card can wrap the field header on a phone. Resize the canvas after
    # the observer finishes delivering that layout, at most once per frame.
    observer = 'new ResizeObserver(mobileSizeViewport12521)'
    var_name = 'e' if compact else 'observer'
    replace('const ' + var_name + '=' + observer,
            'let fieldResizeFrame = 0; const ' + var_name + '=new ResizeObserver(() => {\n'
            '  if (!fieldResizeFrame) fieldResizeFrame = requestAnimationFrame(() => {\n'
            '    fieldResizeFrame = 0; mobileSizeViewport12521();\n'
            '  });\n})')
    script = (HERE/'discovery.js').read_text()
    script = script.replace('  // <treasure-scene>',(HERE/'treasure-scene.js').read_text().rstrip())
    script = script.replace('  // <edge-tides>',(HERE/'edge-tides.js').read_text().rstrip())
    if compact:
        script = re.sub(r'\b(?:'+'|'.join(COMPACT)+r')\b',lambda m:COMPACT[m[0]],script)
    replace('claimSave12556();const Tu=load();' if compact else 'claimSave12556();\nconst didLoad=load();',
            script + ('\nclaimSave12556();const Tu=load();' if compact else '\nclaimSave12556();\nconst didLoad=load();'))
    replace('</head>', '<style>\n'+(HERE/'discovery.css').read_text()+'</style>\n</head>')
    replace(OLD,VERSION,3)
    replace('丸い花咲く花ブロックに白と青を追加','レアお宝・素材の発見演出')
    return sorted(changes)


def build(base, repo, dest, web_only=False):
    shared = runpy.run_path(str(repo/'work/round-flowers-12673/build.py'))
    build_editions = shared['build']
    build_editions.__globals__.update(edits=edits,OLD=OLD,VERSION=VERSION,BANK_NAME=BANK_NAME)
    build_editions(base,repo,dest,web_only)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('baseline',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--web-only',action='store_true')
    args=parser.parse_args()
    build(args.baseline.resolve(),ROOT,args.destination.resolve(),args.web_only)
