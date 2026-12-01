"""Prepare both game editions from the same published baseline, without publishing."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys

from masks import make_masks

HERE = Path(__file__).resolve().parent
OLD, VERSION = "1.26.52", "1.26.53"
PREFIX = b"globalThis.biyoriTownArt35="


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def edition(raw, mask_js, compact):
    edits = []

    def change(old, new):
        old = old.encode()
        if raw.count(old) != 1:
            raise ValueError(f"Unrecognised integration point: {old[:120]!r}")
        start = raw.index(old)
        edits.append((start, start+len(old), new.encode()))

    ctx, x, selected, actor, roster = ("z", "x_$43", "Ie", "o_$43", "J") if compact else ("ctx", "x", "selectedMonster", "o", "SPECIES")
    quiet = 'const quietTownInsects = new Set(["wild_振り子グモ","wild_花びらアゲハ","wild_炭火ガ"]);'
    old_quiet = "const zn={wild_振り子グモ:[0xfeec84],wild_花びらアゲハ:[0xfef2de],wild_炭火ガ:[0xfdeac1]};" if compact else (
        "const insectContour100={\n 'wild_振り子グモ':[0xfeec84],\n 'wild_花びらアゲハ':[0xfef2de],\n 'wild_炭火ガ':[0xfdeac1]\n};")
    change(old_quiet, quiet)
    old_name = "zn" if compact else "insectContour100"
    change(f"const clearInsect=!!{old_name}[{roster}[{actor}.kind]?.id];",f"const quietInsect=quietTownInsects.has({roster}[{actor}.kind]?.id);")
    change("(!clearInsect||activity===", "(!quietInsect||activity===")
    fill = f"{ctx}.fillStyle='#fff6d6';{ctx}.fillRect({x}-5,foot+2,11,2);{ctx}.fillRect({x}-3,foot+4,7,1);"
    old_select = f"if({selected}==={actor}.id){{\n      if(clearInsect){{{fill}}}\n      else{{{ctx}.strokeStyle='#fff6d6';{ctx}.lineWidth=2;{ctx}.strokeRect(left,top,size,height);}}\n    }}"
    change(old_select, f"if({selected}==={actor}.id){{\n      {fill}\n    }}")

    change("const reviewedShinyCache = new Map();", mask_js+"\nconst reviewedShinyCache = new Map();")
    change("    reviewedShinyCache.set(id, art);", "    clearTownMatte(id, art.indices, entry[1], entry[0] * entry[0]);\n    reviewedShinyCache.set(id, art);")
    if compact:
        end = "t.indices=inflateCharacter12523(Uint8Array.from(atob(t.pixels),e=>e.charCodeAt(0)))"
        change(end,end+";if(t===townMotionAsset(e))clearTownMatte(J[e.kind]?.id,t.indices,1,0)")
        change("const h=zn[J[e.kind]?.id],m=t.indices;", "")
        change("if(h?.includes(t.normal[n])&&(e%l===0||e%l===l-1||e<l||e>=f-l||!m[u+e-1]||!m[u+e+1]||!m[u+e-l]||!m[u+e+l]))continue;", "")
    else:
        end = "    asset.indices = inflateCharacter12523(Uint8Array.from(atob(asset.pixels), c => c.charCodeAt(0)));"
        change(end,end+"\n    if (asset === townMotionAsset(monster)) clearTownMatte(SPECIES[monster.kind]?.id, asset.indices, 1, 0);")
        change("  const fringe=insectContour100[SPECIES[monster.kind]?.id],data=asset.indices;\n","")
        change("      if(fringe?.includes(asset.normal[index])&&(i%side===0||i%side===side-1||i<side||i>=area-side||\n         !data[start+i-1]||!data[start+i+1]||!data[start+i-side]||!data[start+i+side]))continue;\n","")
    change("屋根付き施設の入室表示とプレイ時間の計測", "街のモンスターの切り抜きと選択表示を修正")
    versions = list(re.finditer(re.escape(OLD.encode()), raw))
    if len(versions) != 3:
        raise ValueError("Unexpected baseline version markers")
    edits.extend((m.start(),m.end(),VERSION.encode()) for m in versions)
    edits.sort()
    pieces = []
    start = 0
    for lo,hi,value in edits:
        if lo < start:
            raise ValueError("Overlapping edits")
        pieces.extend([raw[start:lo],value])
        start = hi
    pieces.append(raw[start:])
    return b"".join(pieces), edits


def build(repo, out):
    old = repo/"releases"/OLD
    checked = json.loads((old/"checked.json").read_text())
    web = (old/"game.html").read_bytes()
    boot = (old/"launcher-game.html").read_bytes()
    bank = (old/f"town-unlocks-{OLD}.js").read_bytes()
    if (sha(web),sha(boot),sha(bank)) != tuple(checked[k] for k in ("web_sha256","launcher_sha256","bank_sha256")):
        raise ValueError("Baseline files differ from the published edition")
    masks = make_masks(repo/"work/town-monster-motion/atlases")
    js = (HERE/"cutout.js").read_text().replace("__TOWN_CUTOUTS__", json.dumps(masks,ensure_ascii=False,separators=(",",":")))
    new_web,_ = edition(web,js,False)

    # Retain the existing compact launcher's authenticated bootstrap and asset cache.
    sys.path.insert(0,str(repo/"work/shiny-12639"))
    helpers = runpy.run_path(str(repo/"work/shiny-12639/build.py"))
    unpack = runpy.run_path(str(repo/"work/scene-camera-12581/build.py"))["unpack_launcher"]
    base = unpack(boot.decode()).encode()
    old_text = json.loads(bank.removeprefix(PREFIX)[:-2])
    data = json.loads(subprocess.check_output(["zstd","-qdc"],input=base64.b64decode(old_text)))
    ops = [x if isinstance(x,list) else base64.b64decode(x) for x in data]
    inner = helpers["emit"](base,ops)
    if sha(inner) != checked["launcher_expected_game_sha256"]:
        raise ValueError("Launcher game differs from published edition")
    new_inner, edits = edition(inner,js,True)
    new_ops = []
    at = 0
    for lo,hi,ins in edits:
        new_ops.extend(helpers["interval"](ops,at,lo))
        if ins:
            new_ops.append(ins)
        at = hi
    new_ops.extend(helpers["interval"](ops,at,len(inner)))
    if helpers["emit"](base,new_ops) != new_inner:
        raise ValueError("Compact patch did not reproduce the game")
    wire = json.dumps([x if isinstance(x,list) else base64.b64encode(x).decode() for x in new_ops],separators=(",",":")).encode()
    new_text = base64.b64encode(subprocess.check_output(["zstd","-q","-19","-T1","-c"],input=wire)).decode()
    for before,after in [(OLD,VERSION),(sha(old_text.encode()),sha(new_text.encode())),(sha(inner),sha(new_inner))]:
        if before.encode() not in boot:
            raise ValueError("Missing launcher manifest field")
        boot = boot.replace(before.encode(),after.encode())
    if len(boot)>4*1024**2:
        raise ValueError("Launcher limit exceeded")
    dest = out/"releases"/VERSION
    dest.mkdir(exist_ok=True,parents=True)
    (out/"game.html").write_bytes(new_web)
    (dest/"game.html").write_bytes(new_web)
    (dest/"launcher-game.html").write_bytes(boot)
    new_bank = PREFIX+json.dumps(new_text).encode()+b";\n"
    (dest/f"town-unlocks-{VERSION}.js").write_bytes(new_bank)
    print(json.dumps(dict(version=VERSION,web=sha(new_web),launcher=sha(boot),bank=sha(new_bank),inner=sha(new_inner),changed_species=len(masks)),indent=2))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    build(args.repo.resolve(),args.out.resolve())
