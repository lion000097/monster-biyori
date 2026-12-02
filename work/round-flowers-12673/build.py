"""Add the two approved round flower colorways to the current web and launcher games."""
import base64
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = '1.26.72'
VERSION = '1.26.73'
BANK_NAME = f'town-unlocks-{VERSION}.js'
PREFIX = b'globalThis.biyoriTownArt35='
FLOWERS = {'roundFlowerBlockWhite': '白', 'roundFlowerBlockBlue': '青'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def edits(game):
    changes = []

    def replace(old, new, expected=1):
        if game.count(old) != expected:
            raise ValueError(f'Unexpected number of matches for {old[:70]!r}')
        for m in re.finditer(re.escape(old), game):
            changes.append((m.start(), m.end(), new))

    # Both editions use the same original catalog entry and four-frame atlas layout.
    definition, = re.finditer(rb'\broundFlowerBlock:(\{[^{}]*\})', game)
    original = json.loads(definition[1])
    siblings = []
    for item, color in FLOWERS.items():
        spec = dict(original, name=f'{original["name"]}（{color}）',
                    desc=f'まあるく茂った緑の葉に、黄色い花芯の{color}い花が咲くよ。')
        siblings.append(item + ':' + json.dumps(spec, ensure_ascii=False, separators=(',', ':')))
    changes.append((definition.end(), definition.end(), (',\n' + ',\n'.join(siblings)).encode()))

    role = b"'roundFlowerBlock','bench211'"
    ordered = ','.join(map(repr, ('roundFlowerBlock', *FLOWERS, 'bench211'))).encode()
    replace(role, ordered)
    replace(b"type==='roundFlowerBlock'?128:160", b"type.startsWith('roundFlowerBlock')?128:160")
    anchor = b'.roundFlowerBlock.img.src='
    assert game.count(anchor) == 1
    dot = game.index(anchor)
    table = re.search(rb'[A-Za-z_$][\w$]*$', game[max(0, dot-80):dot])[0]
    insert_at = dot-len(table)
    images = []
    for item in FLOWERS:
        atlas = base64.b64encode((HERE/'art'/f'{item}.png').read_bytes())
        images.append(table + b'.' + item.encode() + b".img.src='data:image/png;base64," + atlas + b"';\n")
    changes.append((insert_at, insert_at, b''.join(images)))
    replace(OLD.encode(), VERSION.encode(), 3)
    replace('世界樹の成長と街の飾り付け資金'.encode(), '丸い花咲く花ブロックに白と青を追加'.encode())
    return sorted(changes)


def apply(source, changes):
    chunks = []
    start = 0
    for left, right, value in changes:
        assert start <= left <= right
        chunks.extend((source[start:left], value))
        start = right
    return b''.join([*chunks, source[start:]])


def decode_ops(encoded):
    data = subprocess.check_output(['zstd', '-qdc'], input=base64.b64decode(encoded))
    return [op if isinstance(op, list) else base64.b64decode(op) for op in json.loads(data)]


def build(release, repo, dest, browser_only=False):
    checked = json.loads((release/'checked.json').read_text())
    web = (repo/'game.html').read_bytes()
    assert sha(web) == checked['web_sha256']
    dest.mkdir(parents=True, exist_ok=True)
    web = apply(web, edits(web))
    (dest/'web.html').write_bytes(web)
    if browser_only:
        return

    wrapper = (release/'launcher-game.html').read_bytes()
    bank = (release/f'town-unlocks-{OLD}.js').read_bytes()
    assert sha(wrapper) == checked['launcher_sha256'] and sha(bank) == checked['bank_sha256']
    sys.path[:0] = [str(repo/'tools'), str(repo/'work/shiny-12639')]
    helpers = runpy.run_path(str(repo/'work/shiny-12639/build.py'))
    unpack = runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))['unpack_launcher']
    base = unpack(wrapper.decode()).encode()
    prev_encoded = json.loads(bank.removeprefix(PREFIX).removesuffix(b';\n')).encode()
    ops = decode_ops(prev_encoded)
    previous = helpers['emit'](base, ops)
    assert sha(previous) == checked['launcher_expected_game_sha256']
    (dest/'compact-baseline.html').write_bytes(previous)

    changes = edits(previous)
    updated = apply(previous, changes)
    new_ops = []
    start = 0
    for left, right, data in changes:
        new_ops.extend(helpers['interval'](ops, start, left))
        new_ops.append(data)
        start = right
    new_ops.extend(helpers['interval'](ops, start, len(previous)))
    wire = json.dumps([op if isinstance(op, list) else base64.b64encode(op).decode() for op in new_ops],
                      separators=(',', ':')).encode()
    encoded = base64.b64encode(subprocess.check_output(['zstd', '-q', '-19', '-T1', '-c'], input=wire))
    assert helpers['emit'](base, decode_ops(encoded)) == updated
    assert wrapper.count(OLD.encode()) == 3
    wrapper = wrapper.replace(OLD.encode(), VERSION.encode())
    for old_digest, new_digest in ((sha(prev_encoded), sha(encoded)), (sha(previous), sha(updated))):
        assert wrapper.count(old_digest.encode()) == 1
        wrapper = wrapper.replace(old_digest.encode(), new_digest.encode())
    assert len(wrapper) <= 4 * 1024**2
    bank = PREFIX + json.dumps(encoded.decode()).encode() + b';\n'
    (dest/'compact-test-only.html').write_bytes(updated)
    (dest/'game.html').write_bytes(wrapper)
    (dest/BANK_NAME).write_bytes(bank)
    report = dict(base=OLD, version=VERSION, web_sha256=sha(web), payload_sha256=sha(updated),
                  launcher_sha256=sha(wrapper), bank_sha256=sha(bank), launcher_bytes=len(wrapper))
    (dest/'build.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    build(*(Path(arg).resolve() for arg in sys.argv[1:]))
