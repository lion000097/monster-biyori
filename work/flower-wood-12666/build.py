"""Build the official web and launcher editions from the same verified 1.26.65 source."""

from pathlib import Path
import base64, hashlib, json, re, subprocess, sys, runpy

HERE = Path(__file__).resolve().parent
OLD = "1.26.65"
VERSION = "1.26.66"
BANK_NAME = f"town-unlocks-{VERSION}.js"
PREFIX = b"globalThis.biyoriTownArt35="
IDS = ["grassBloomPink", "grassBloomCream", "grassBloomViolet", "roundFlowerBlock"]
sha = lambda b: hashlib.sha256(b).hexdigest()


def alias(source, names):
    return (
        re.sub(r"\b(?:" + "|".join(names) + r")\b", lambda m: names[m[0]], source)
        if names
        else source
    )


def edits(src, web, compact):
    out = []
    names = (
        {
            "state": "Se",
            "B": "Q",
            "pavingPrices": "k",
            "meadowTerrain": "Bt",
            "clearMode": "Ee",
            "terrainMode": "ua",
            "ranchSheets130": "gn",
        }
        if compact
        else {}
    )

    def native(js):
        return alias(js, names)

    def change(old, new, count=1):
        a = old.encode()
        b = new.encode()
        hits = src.count(a)
        if hits != count:
            raise ValueError(f"{hits}/{count}: {old[:96]}")
        at = 0
        for _ in range(count):
            at = src.index(a, at)
            out.append((at, at + len(a), b))
            at += len(a)

    def span(b, start, end):
        i = b.index(start.encode())
        return b[i : b.index(end.encode(), i)].decode()

    def section(start, end, new):
        change(span(src, start, end), new)

    base = (
        "const k=Object.freeze({stone:100"
        if compact
        else "const pavingPrices=Object.freeze({stone:100"
    )
    section(
        base, "function loadStoneTiles(", native((HERE / "surfaces.js").read_text())
    )
    change(
        "(t[i]===true||t[i]==='brick'||t[i]==='white')"
        if compact
        else "(surfaces[key]===true||surfaces[key]==='brick'||surfaces[key]==='white')",
        "normalizePaving(t[i])" if compact else "normalizePaving(surfaces[key])",
    )
    change(
        "e.stoneTiles[i]=t[i]}" if compact else "save.stoneTiles[key]=surfaces[key];",
        "e.stoneTiles[i]=normalizePaving(t[i])}"
        if compact
        else "save.stoneTiles[key]=normalizePaving(surfaces[key]);",
    )
    change(
        "'woodFence','stoneWall','flowerGrassBlock','bench211'",
        "'woodFence','stoneWall','flowerGrassBlock',"
        + ",".join(map(repr, IDS))
        + ",'bench211'",
    )
    mark = "小花が点々と咲く、効果のない草ブロック'}"
    defs = {}
    for name, color in zip(IDS, ["桃色", "クリーム色", "青紫"]):
        defs[name] = {
            "name": f"花咲く草ブロック（{color}）",
            "icon": "🌿",
            "unlock": 1,
            "cost": 40,
            "width": 64,
            "pivot": 40,
            "desc": f"{color}の小花が咲く草ブロック。ほかの花色と並べても草がつながるよ。",
        }
    defs[IDS[-1]] = {
        "name": "丸い花咲く花ブロック",
        "icon": "🌼",
        "unlock": 2,
        "cost": 50,
        "width": 64,
        "pivot": 40,
        "desc": "まあるく茂った緑の葉に、桃色やクリーム色の小花が咲くよ。",
    }
    change(
        mark,
        mark
        + ",\n"
        + ",\n".join(
            k + ":" + json.dumps(v, ensure_ascii=False) for k, v in defs.items()
        ),
    )
    mark = (
        ".filter(e=>e!=='picnic257').map(e=>[e,160])"
        if compact
        else ".filter(type=>type!=='picnic257').map(type=>[type,160])"
    )
    change(
        mark,
        ".filter(type=>type!=='picnic257').map(type=>[type,type==='roundFlowerBlock'?128:160])",
    )
    tag = native("ranchSheets130.woodFence.img.src=")
    change(
        tag,
        "".join(
            native("ranchSheets130")
            + "."
            + k
            + ".img.src='data:image/png;base64,"
            + base64.b64encode((HERE / "art" / (k + ".png")).read_bytes()).decode()
            + "';\n"
            for k in IDS
        )
        + tag,
    )
    old = span(web, "const joinedGrassFrames=new Map();", "// The 768px bath")
    new = (
        old.replace("let grassTopTexture;", "const grassCanopies=new Map();")
        .replace("grassCanopyTexture(){", "grassCanopyTexture(type){")
        .replace(
            "const leaves=ranchFrame130('flowerGrassBlock',0,0);",
            "const leaves=ranchFrame130(type,0,0);",
            1,
        )
    )
    new = (
        new.replace(
            "base=ranchFrame130('flowerGrassBlock',face,0)",
            "base=ranchFrame130(b.type,face,0)",
        )
        .replace(
            "if(!tiles)return base;",
            "if(!tiles||!ranchSheets130[b.type].img.naturalWidth)return base;",
        )
        .replace(
            "key=(face*16+mask)*2+phase;", "key=b.type+'/'+((face*16+mask)*2+phase);"
        )
        .replace(
            "if(!grassTopTexture)grassTopTexture=grassCanopyTexture();",
            "if(!grassCanopies.has(b.type))grassCanopies.set(b.type,grassCanopyTexture(b.type));\n  const grassTopTexture=grassCanopies.get(b.type);",
        )
        .replace(
            "const leaves=ranchFrame130('flowerGrassBlock',0,0);",
            "const leaves=ranchFrame130(b.type,0,0);",
        )
    )
    if compact:
        section("const vn=new Map;let Mn;", "const onsenTime130=", native(new))
    else:
        change(old, new)
    for b in (
        ["e.type", "Re", "n?.type", "b.type"]
        if compact
        else ["b.type", "buildMode", "moving?.type"]
    ):
        a = b + "==='flowerGrassBlock'"
        change(a, "flowerGrassTypes.has(" + b + ")", src.count(a.encode()))
    # The same sampler is used by the map, painted facility aprons, sills, and bridge approaches.
    mark = "const roadLayer = kind => kind === 'white' ? 6 : kind === 'brick' ? 5 : kind === 'stone' ? 2 : 1;"
    change(
        mark,
        """const roadLayer = kind => pavingCatalog[kind]?.layer || 1;
  function materialPixel(layer,pos,wx,wy){
    return layer>=7 ? plankPixel(layer,wx,wy) : material[layer*area+pos];
  }""",
    )
    x, y = ("x_$43", "y_$43") if compact else ("x", "y")
    mark = f"function tile({x}, {y}, season, kind, palaces = [])"
    change(mark, mark[:-1] + ", previewMask=null)")
    change(
        f"open ? 0 : neighbours({x},{y},pond)",
        f"open ? 0 : previewMask ?? neighbours({x},{y},pond)",
    )
    change(
        f"open ? 0 : oppositeSurface({x},{y},pond)",
        f"open||previewMask!==null ? 0 : oppositeSurface({x},{y},pond)",
    )
    change(
        native("if(!open&&!pond&&state.bridges?.length)"),
        native("if(previewMask===null&&!open&&!pond&&state.bridges?.length)"),
    )
    change(
        f"const sill = open ? threshold({x},{y}) : null;",
        f"const sill = open && previewMask===null ? threshold({x},{y}) : null;",
    )
    change(
        "material[roadLayer(kind)*area+pos]",
        "materialPixel(roadLayer(kind),pos,left+p.i,top+p.j)",
        2,
    )
    change(
        "material[sill.layer*area+pos]",
        "materialPixel(sill.layer,pos,left+p.i,top+p.j)",
    )
    a = (
        "function groundArt(e,t,n,o){"
        if compact
        else "function groundArt(x,y,season,kind) {"
    )
    change(
        a,
        a
        + (
            "\n  if(pavingCatalog[o]?.layer>=7)return fallbackPaving(e,t,n,o);"
            if compact
            else "\n  if(pavingCatalog[kind]?.layer>=7)return fallbackPaving(x,y,season,kind);"
        ),
    )
    # Reuse all existing transaction and movement paths; lock both planning and direct placement.
    mark = "...bridgeNames,road:'道の設置'"
    change(
        mark,
        "...bridgeNames,...Object.fromEntries(Object.entries(pavingNames).map(([id,name])=>[id,name+'の設置'])),road:'道の設置'",
    )
    mark = (
        "let v=d>f?'置けないマスがあります':'',M=0"
        if compact
        else "let error=n>limit?'置けないマスがあります':'',gold=0"
    )
    change(
        mark,
        mark.replace(
            "'置けないマスがあります':''",
            "'置けないマスがあります':pavingLock(" + ("n" if compact else "mode") + ")",
        ),
    )
    mark = "const i=k[e]||0;" if compact else "const price=pavingPrices[mode]||0;"
    var = "e" if compact else "mode"
    change(
        mark,
        "if(pavingLock("
        + var
        + "))return toast(pavingLock("
        + var
        + "),'error');"
        + mark,
    )
    change(
        "("
        + var
        + "==='white'?'宮殿の白いタイル':"
        + var
        + "==='brick'?'レンガのタイル':'石のタイル')",
        "pavingNames[" + var + "]",
    )
    mark = "const terrainModeLabel12657=Object.freeze({"
    change(mark, mark + "\n  ...pavingNames,")
    # All terrain tools use images from their actual renderer.
    section(
        "function bridgeTools(){",
        "function rotateBridgePlacement()",
        native((HERE / "menu.js").read_text()),
    )
    block = span(src, '`<div id="terrainTools12612"><p class="help">', "`:'';") + "`"
    change(block, "terrainMenu()")
    change(
        "</head>", "<style>\n" + (HERE / "menu.css").read_text() + "</style>\n</head>"
    )
    var = "id_$43" if compact else "id"
    mode = native("terrainMode")
    mark = "if(a==='terrain'){stopTerrainEditing();"
    change(
        mark,
        "if(a==='terrain'){if(pavingLock("
        + var
        + "))return toast(pavingLock("
        + var
        + "),'error');stopTerrainEditing();",
    )
    start = "({'road':'🛣️ 道','stone'"
    end = ")[" + var + "]"
    a = span(src, start, end) + end
    change(
        a,
        "(pavingCatalog["
        + var
        + "]?pavingNames["
        + var
        + "]+'（1マス'+"
        + native("pavingPrices")
        + "["
        + var
        + "]+'G）':terrainModeLabel12657["
        + var
        + "])",
    )
    start = "({'road':'🛣️ 道を配置中'"
    end = ")[" + mode + "]"
    a = span(src, start, end) + end
    change(
        a,
        "(pavingCatalog["
        + mode
        + "]?pavingNames["
        + mode
        + "]+'を配置中（1マス'+"
        + native("pavingPrices")
        + "["
        + mode
        + "]+'G）':terrainModeLabel12657["
        + mode
        + "])",
    )
    # Use the same presentation, ordering, and per-ranch acknowledgment as buildings.
    mark = "function treeUnlockGroups91(level) {"
    change(mark, native((HERE / "terrain-ceremony.js").read_text()) + mark)
    mark = "{label: '装飾', types: decorations}"
    change(
        mark,
        mark
        + ",\n    {label: '地形', types: [...terrainUnlocks91].filter(([,s])=>s.unlock===level).map(([key])=>key)}",
    )
    mark = "function ceremonyArt91(type,level) {"
    change(
        mark,
        mark
        + "\n  const terrain=terrainUnlocks91.get(type);\n  if(terrain)return ceremonyTerrainArt91(terrain);",
    )
    change(
        "const m=buildingMeta(type);\n  const wide=",
        "const m=terrainUnlocks91.get(type)||buildingMeta(type);\n  const wide=",
    )
    for old, new in [
        (
            "const type=types[index],spec=B[type];",
            "const type=types[index],spec=ceremonySpec91(type);",
        ),
        (
            ".map(type=>B[type].name).join('、');\n  const notice=",
            ".map(type=>ceremonySpec91(type).name).join('、');\n  const notice=",
        ),
        (
            "group.types.map(type=>B[type].name).join('・')",
            "group.types.map(type=>ceremonySpec91(type).name).join('・')",
        ),
        (
            "facilityCountCap193(type, B[type].unlock) > 0);",
            "facilityCountCap193(type, B[type].unlock) > 0).concat(newTerrainKeys91);",
        ),
        (
            "current.includes(type) && B[type].unlock <= level",
            "current.includes(type) && ceremonySpec91(type).unlock <= level",
        ),
        (
            "!previousUnlockNames.has(B[type].name)",
            "!previousUnlockNames.has(ceremonySpec91(type).name)",
        ),
        (
            ".sort((a, b) => B[a].unlock - B[b].unlock);",
            ".sort((a, b) => ceremonySpec91(a).unlock - ceremonySpec91(b).unlock);",
        ),
        (
            "treeUnlockGroups91(B[type].unlock).find(g=>g.types.includes(type))",
            "treeUnlockGroups91(ceremonySpec91(type).unlock).find(g=>g.types.includes(type))",
        ),
    ]:
        change(native(old), native(new))
    change(
        "アップデートで追加された施設を送るね！", "新しく牧場に加わったものを届けるね！"
    )
    count = src.count(OLD.encode())
    assert count == 3, count
    change(OLD, VERSION, count)
    change("— 旅人が道を優先して歩く", "— 花ブロックと木床・地形の解放演出")
    return sorted(out)


def apply(src, changes):
    at = 0
    result = []
    for a, b, raw in changes:
        if a < at:
            raise ValueError("overlapping patches")
        result.extend((src[at:a], raw))
        at = b
    return b"".join(result + [src[at:]])


def build(repo, out):
    out.mkdir(parents=True, exist_ok=True)
    release = repo / "releases" / OLD
    checked = json.loads((release / "checked.json").read_text())
    web = (repo / "game.html").read_bytes()
    assert sha(web) == checked["web_sha256"]
    changes = edits(web, web, False)
    preview = apply(web, changes)
    (out / "game.html").write_bytes(preview)
    sys.path[:0] = [str(repo / "tools"), str(repo / "work/shiny-12639")]
    helpers = runpy.run_path(str(repo / "work/shiny-12639/build.py"))
    unpack = runpy.run_path(str(repo / "work/scene-camera-12581/build.py"))[
        "unpack_launcher"
    ]
    outer = (release / "launcher-game.html").read_bytes()
    bank = (release / f"town-unlocks-{OLD}.js").read_bytes()
    assert (
        sha(outer) == checked["launcher_sha256"] and sha(bank) == checked["bank_sha256"]
    )
    base = unpack(outer.decode()).encode()
    oldEncoded = json.loads(bank.removeprefix(PREFIX)[:-2])
    ops = [
        op if isinstance(op, list) else base64.b64decode(op)
        for op in json.loads(
            subprocess.check_output(
                ["zstd", "-qdc"], input=base64.b64decode(oldEncoded)
            )
        )
    ]
    inner = helpers["emit"](base, ops)
    assert sha(inner) == checked["launcher_expected_game_sha256"]
    ed = edits(inner, web, True)
    new = apply(inner, ed)
    up = []
    at = 0
    for lo, hi, blob in ed:
        up.extend(helpers["interval"](ops, at, lo))
        up.append(blob)
        at = hi
    up.extend(helpers["interval"](ops, at, len(inner)))
    assert helpers["emit"](base, up) == new
    wire = json.dumps(
        [op if isinstance(op, list) else base64.b64encode(op).decode() for op in up],
        separators=(",", ":"),
    ).encode()
    encoded = base64.b64encode(
        subprocess.check_output(["zstd", "-q", "-10", "-c"], input=wire)
    ).decode()
    # Check the playable bytes recovered from the final compressed data, independently of the zstd version.
    decoded_ops = json.loads(
        subprocess.check_output(["zstd", "-qdc"], input=base64.b64decode(encoded))
    )
    replay = [
        op if isinstance(op, list) else base64.b64decode(op) for op in decoded_ops
    ]
    assert helpers["emit"](base, replay) == new
    wrapped = outer.replace(OLD.encode(), VERSION.encode())
    for a, b in (
        (sha(oldEncoded.encode()), sha(encoded.encode())),
        (sha(inner), sha(new)),
    ):
        assert wrapped.count(a.encode()) == 1
        wrapped = wrapped.replace(a.encode(), b.encode())
    assert len(wrapped) <= 4194304
    ld = out / "launcher"
    ld.mkdir(exist_ok=True)
    (ld / "game.html").write_bytes(wrapped)
    (ld / BANK_NAME).write_bytes(PREFIX + json.dumps(encoded).encode() + b";\n")
    (out.parent / "compact-preview.html").write_bytes(new)
    report = dict(
        web_sha256=sha(preview),
        payload_sha256=sha(new),
        launcher_sha256=sha(wrapped),
        bank_sha256=sha((ld / BANK_NAME).read_bytes()),
        launcher_bytes=len(wrapped),
    )
    (out / "build.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Browser and launcher editions built", sha(preview), sha(new), flush=True)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
