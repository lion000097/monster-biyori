"""Build both public editions with the twelve adopted town drawings."""
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
OLD = '1.26.16'
VERSION = '1.26.17'
BASE_WEB = '297d1043e2969057667c27dc63a0a413e0eb244796ce5d01a44dd6b556a6d2a7'
BASE_LAUNCHER = 'cb0682e62af05c8012491ffce768a64ea40000949d02e34225d1a57434e86267'
BASE_ZIP = '636300ba392b8324f85d380a2dcba399fedbdc270471207352188333e0907247'
ACCEPTED_WEB = '78ac07cc5f12051ac44f8438a821e3f20a04ec0f77a689b9c07e28fab1b557e2'
ACCEPTED_OFFLINE = '6486e65cd17d84b0c4d0d8fcd2d24d6b43d63be71590fa91c0ec907c6849b4ff'


def digest(data):
    return sha256(data).hexdigest()


def release_version(source):
    footer = '施設の役割を固定</footer>'
    if source.count(OLD) != 3 or source.count(footer) != 1:
        raise ValueError('Unexpected game version or footer')
    return source.replace(OLD, VERSION).replace(footer, '世界樹と宮殿まわりの施設・装飾12種</footer>')


def patched(source, compact):
    first = runpy.run_path(str(HERE/'first/apply.py'))['apply']
    second = runpy.run_path(str(HERE/'second/apply.py'))['apply']
    artwork = second(first(source, compact, HERE/'first'), HERE/'second')
    expected = ACCEPTED_OFFLINE if compact else ACCEPTED_WEB
    if digest(artwork.encode()) != expected:
        raise ValueError('The game differs from the approved art review')
    return release_version(artwork)


def build(base, codec_path, out):
    web = (base/'game.html').read_bytes()
    old_launcher = (base/'releases'/OLD/'launcher-game.html').read_bytes()
    assert (digest(web), digest(old_launcher)) == (BASE_WEB, BASE_LAUNCHER)
    assert json.loads((base/'latest.json').read_text())['sha256'] == BASE_LAUNCHER
    out.mkdir(parents=True,exist_ok=True)
    public = patched(web.decode(), False)
    (out/'game.html').write_bytes(public.encode())
    codec = runpy.run_path(str(codec_path))
    offline = patched(codec['unpack_launcher'](old_launcher.decode()), True)
    (out/'offline-program.html').write_bytes(offline.encode())
    packed = codec['pack'](offline, binary_assets=True, dictionary=True, zstd_pack=True, wide_words=True, zstd_level=22, embedded_inflater=True)
    assert codec['unpack_launcher'](packed) == offline
    data = packed.encode()
    assert 0 < len(data) <= 4 * 1024**2
    (out/'launcher-game.html').write_bytes(data)
    print('Browser',digest(public.encode()),'launcher',digest(data),'bytes',len(data), flush=True)


if __name__ == '__main__':
    build(*(Path(s).resolve() for s in sys.argv[1:]))
