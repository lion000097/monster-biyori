"""Build browser and launcher candidates on the verified 1.26.70 base."""
import argparse, base64, hashlib, json, runpy, subprocess, sys
from role_fold import edits as role_edits
from land_adventure import edits as land_edits
from tree_growth_ui import edits as growth_edits
from paved_buildings import edits as paving_edits
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD='1.26.70'
VERSION='1.26.71'
BANK_NAME=f'town-unlocks-{VERSION}.js'
PREFIX=b'globalThis.biyoriTownArt35='
def sha(data):
    return hashlib.sha256(data).hexdigest()
def version_edits(original):
    import re
    edits=[]
    for m in re.finditer(re.escape(OLD.encode()),original):
        edits.append((m.start(),m.end(),VERSION.encode()))
    assert len(edits)>=1
    old='森の木飾り6種の高さと枝幅を調整'.encode()
    i=original.index(old, original.index(b'<footer'))
    edits.append((i,i+len(old),'施設の配置・開拓・世界樹の表示を更新'.encode()))
    return edits
def apply(original,edits):
    out=[];at=0
    for lo,hi,blob in edits:
        assert lo>=at
        out.extend([original[at:lo],blob]);at=hi
    return b''.join(out+[original[at:]])
def build(release, repo, dest, browser_only):
    checks = json.loads((release / 'checked.json').read_text())
    original = (release / 'game.html').read_bytes()
    assert sha(original) == checks['web_sha256']
    dest.mkdir(parents=True, exist_ok=True)
    data = apply(original, role_edits(original))
    data = apply(data, land_edits(data))
    data = apply(data, growth_edits(data))
    data = apply(data, paving_edits(data))
    web = apply(data, sorted(version_edits(data)))
    (dest / 'web.html').write_bytes(web)
    if browser_only:
        return
    wrapper = (release / 'launcher-game.html').read_bytes()
    old_bank = (release / f'town-unlocks-{OLD}.js').read_bytes()
    assert sha(wrapper) == checks['launcher_sha256'] and sha(old_bank) == checks['bank_sha256']
    sys.path[:0] = [str(repo / 'tools'), str(repo / 'work/shiny-12639')]
    helpers = runpy.run_path(str(repo / 'work/shiny-12639/build.py'))
    unpack = runpy.run_path(str(repo / 'work/scene-camera-12581/build.py'))['unpack_launcher']
    base = unpack(wrapper.decode()).encode()
    old_text = json.loads(old_bank.removeprefix(PREFIX)[:-2])
    recipe = json.loads(subprocess.check_output(['zstd', '-qdc'], input=base64.b64decode(old_text)))
    ops = [op if isinstance(op, list) else base64.b64decode(op) for op in recipe]
    inner = helpers['emit'](base, ops)
    assert sha(inner) == checks['launcher_expected_game_sha256']
    original_inner=inner
    for change in (role_edits, land_edits, growth_edits, paving_edits, lambda b: sorted(version_edits(b))):
        edits = change(inner)
        new_ops = []
        at = 0
        for lo, hi, insert in edits:
            new_ops.extend(helpers['interval'](ops, at, lo))
            new_ops.append(insert)
            at = hi
        new_ops.extend(helpers['interval'](ops, at, len(inner)))
        inner = apply(inner, edits)
        ops = new_ops
    updated=inner
    assert helpers['emit'](base, new_ops) == updated
    (dest / 'compact-test-only.html').write_bytes(updated)
    (dest / 'compact-baseline.html').write_bytes(original_inner)
    wire = json.dumps([op if isinstance(op, list) else base64.b64encode(op).decode() for op in new_ops], separators=(',', ':')).encode()
    encoded = base64.b64encode(subprocess.check_output(['zstd', '-q', '-19', '-T1', '-c'], input=wire))
    assert wrapper.count(OLD.encode()) == 3
    wrapper = wrapper.replace(OLD.encode(), VERSION.encode())
    for old, new in [(sha(old_text.encode()), sha(encoded)), (sha(original_inner), sha(updated))]:
        assert wrapper.count(old.encode()) == 1
        wrapper = wrapper.replace(old.encode(), new.encode())
    assert len(wrapper) <= 4 * 1024**2
    (dest / 'game.html').write_bytes(wrapper)
    bank = PREFIX + json.dumps(encoded.decode()).encode() + b';\n'
    (dest / BANK_NAME).write_bytes(bank)
    report = dict(base=OLD,version=VERSION, web_sha256=sha(web), launcher_sha256=sha(wrapper), bank_sha256=sha(bank), payload_sha256=sha(updated), launcher_bytes=len(wrapper))
    (dest / 'build.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path, help='the baseline releases/1.26.70 directory')
    parser.add_argument('repo', type=Path, help='the project checkout containing the launcher tools')
    parser.add_argument('dest', type=Path)
    parser.add_argument('--browser-only', action='store_true')
    args = parser.parse_args()
    build(args.release.resolve(), args.repo.resolve(), args.dest.resolve(), args.browser_only)
