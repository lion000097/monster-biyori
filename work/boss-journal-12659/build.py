"""Build the 1.26.59 browser and compact launcher games from the checked 1.26.58 editions."""
import argparse
import base64
import hashlib
import json
import runpy
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = '1.26.58'
VERSION = '1.26.59'
BANK_NAME = f'town-unlocks-{VERSION}.js'
PREFIX = b'globalThis.biyoriTownArt35='


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patch_game(original, compact):
    edits = []

    def change(before, after):
        before = before.encode()
        assert original.count(before) == 1, before[:130]
        at = original.index(before)
        edits.append((at, at + len(before), after.encode()))

    state, loop_set, enemies = ('Se', 'x', '_e') if compact else ('state', 'loopBossBattles12524', 'ENEMIES')
    script = (HERE / 'arrival.js').read_text().replace('__STATE__', state).replace('__LOOP_BATTLES__', loop_set).replace('__ENEMIES__', enemies)
    if compact:
        portraits = (HERE / 'compact-portraits.js').read_text().replace('__BOSS_MASTERS__', (HERE / 'boss-portraits.json').read_text().strip())
        script = portraits + '\n' + script.replace('const sprite = enemy17(foe.index);', 'const sprite = journalFightSprite(Se.battle, foe.index);')
        change('t.drawImage(enemy17(i.index),u+v,', 't.drawImage(journalFightSprite(n,i.index),u+v,')
        change('n.drawImage(enemy17(e.index),Math.round(d),', 'n.drawImage(journalFightSprite(t,e.index),Math.round(d),')
    for marker, filename in [('__FIELD_ART__', 'field.webp'), ('__SANCTUM_ART__', 'sanctum.webp')]:
        url = 'data:image/webp;base64,' + base64.b64encode((HERE / filename).read_bytes()).decode()
        script = script.replace(marker, json.dumps(url))
    change('</head>', '<style>\n' + (HERE / 'arrival.css').read_text() + '\n</style>\n</head>')
    at_load = 'claimSave12556();const Tu=load();' if compact else 'claimSave12556();\nconst didLoad=load();'
    change(at_load, script + '\n' + at_load)
    if compact:
        change('if(!e&&n){Vd=null;Yd=false}', 'if(!e&&n){if(n.boss&&Se.adventure.auto)journalAutoDepartures.add(n);Vd=null;Yd=false}')
        change('if(e.boss)Ca.start=performance.now();', 'if(e.boss)beginBossJournal(e);')
        change('Ca.start=performance.now();di=0;', 'beginBossJournal(Se.battle);di=0;')
        change('function runFastBattle199(e){if(!Se||Se.speed<=0)', 'function runFastBattle199(e){if(!Se||Se.speed<=0||holdsBossJournal())')
        start = 'if(l&&n&&e-(Ca?.start||0)<1200){'
    else:
        change('if(!before&&b){lastJourney12554=null;journeyWindowClosed12554=false;}',
               'if(!before&&b){if(b.boss&&state.adventure.auto)journalAutoDepartures.add(b);lastJourney12554=null;journeyWindowClosed12554=false;}')
        change('if(b.boss)bossScene161.start=performance.now();', 'if(b.boss)beginBossJournal(b);')
        change('bossScene161.start=performance.now();battleElapsed199=0;', 'beginBossJournal(state.battle);battleElapsed199=0;')
        change('function runFastBattle199(dt){\n  if(!state||state.speed<=0)', 'function runFastBattle199(dt){\n  if(!state||state.speed<=0||holdsBossJournal())')
        start = 'if(boss&&b&&now-(bossScene161?.start||0)<1200){'
    # This superseded, timer-driven banner also used to appear during repeats.
    pos = original.index(start.encode())
    end = original.index(b'}', pos) + 1
    banner = original[pos:end].decode()
    assert "'RAID!':'BOSS!'" in banner
    change(banner, '')
    footer = f'Ver.{OLD} — 地形の連続編集と2回分のUndo'
    change(footer, f'Ver.{VERSION} — 冒険手帳とレイド手帳のボス登場演出')
    version = OLD.encode()
    assert original.count(version) == 3
    footer_number = original.index(footer.encode()) + len(b'Ver.')
    offset = 0
    while (at := original.find(version, offset)) != -1:
        if at != footer_number:
            edits.append((at, at+len(version), VERSION.encode()))
        offset = at+len(version)
    edits.sort()
    chunks = []
    at = 0
    for lo, hi, insert in edits:
        assert lo >= at
        chunks.extend((original[at:lo], insert))
        at = hi
    return b''.join(chunks + [original[at:]]), edits


def build(release, repo, dest, browser_only):
    checks = json.loads((release / 'checked.json').read_text())
    original = (release / 'game.html').read_bytes()
    assert sha(original) == checks['web_sha256']
    web, _ = patch_game(original, False)
    dest.mkdir(parents=True, exist_ok=True)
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
    updated, edits = patch_game(inner, True)
    (dest / 'compact-test-only.html').write_bytes(updated)
    new_ops = []
    at = 0
    for lo, hi, insert in edits:
        new_ops.extend(helpers['interval'](ops, at, lo))
        new_ops.append(insert)
        at = hi
    new_ops.extend(helpers['interval'](ops, at, len(inner)))
    assert helpers['emit'](base, new_ops) == updated
    wire = json.dumps([op if isinstance(op, list) else base64.b64encode(op).decode() for op in new_ops], separators=(',', ':')).encode()
    encoded = base64.b64encode(subprocess.check_output(['zstd', '-q', '-19', '-T1', '-c'], input=wire))
    assert wrapper.count(OLD.encode()) == 3
    wrapper = wrapper.replace(OLD.encode(), VERSION.encode())
    for old, new in [(sha(old_text.encode()), sha(encoded)), (sha(inner), sha(updated))]:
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
    parser.add_argument('release', type=Path, help='the baseline releases/1.26.58 directory')
    parser.add_argument('repo', type=Path, help='the project checkout containing the launcher tools')
    parser.add_argument('dest', type=Path)
    parser.add_argument('--browser-only', action='store_true')
    args = parser.parse_args()
    build(args.release.resolve(), args.repo.resolve(), args.dest.resolve(), args.browser_only)
