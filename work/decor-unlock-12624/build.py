"""Build both official 1.26.24 game editions and optionally package their release."""
import argparse
import hashlib
import json
import re
import runpy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from patch import apply, replace_once

HERE = Path(__file__).resolve().parent
OLD = '1.26.23'
VERSION = '1.26.24'
TITLE = '世界樹の成長で装飾も解放'
OLD_WEB = '4b5e364568ec15e04519652e1bdeee193b1a346ab1b7cb1abc25283bc8e9a9c4'
OLD_LAUNCHER = '89039a183d1a031cd3e8895c4de54c842eed117b969aa38e6e51dcdd224aa972'
OLD_ZIP = '8e9afae2e2a8392a541244953b226b13c225d91f3bc0a792c8d6deb6f7ec7b2d'
ZIP = f'monster-biyori-{VERSION}.zip'
NOTES = ('CHANGELOG.md', 'TESTING.md', 'PROGRESS.md')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def update(source, compact=False):
    source = apply(source, compact)
    for old, new in [
        (f"GAME_APP_VERSION='{OLD}'", f"GAME_APP_VERSION='{VERSION}'"),
        (f'Ver.{OLD} |', f'Ver.{VERSION} |'),
        (f'Ver.{OLD} — まものの庭園と六つの装飾</footer>', f'Ver.{VERSION} — {TITLE}</footer>'),
    ]:
        source = replace_once(source, old, new)
    return source


def editions(repo, out, unpacked):
    release = out / 'releases' / VERSION
    release.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((repo / 'latest.json').read_text())
    original = (repo / 'game.html').read_bytes()
    launcher = (repo / 'releases' / OLD / 'launcher-game.html').read_bytes()
    assert manifest['version'] == OLD and sha(original) == OLD_WEB
    assert sha(launcher) == manifest['sha256'] == OLD_LAUNCHER
    web = update(original.decode()).encode()
    (out / 'game.html').write_bytes(web)
    (release / 'game.html').write_bytes(web)
    codec = runpy.run_path(str(repo / 'work/scene-camera-12581/build.py'))
    source = update(codec['unpack_launcher'](launcher.decode()), compact=True)
    if unpacked:
        (out / 'unpacked.html').write_text(source)
    packed = codec['pack'](source, binary_assets=True, dictionary=True, zstd_pack=True,
                           wide_words=True, zstd_level=22, embedded_inflater=True)
    assert codec['unpack_launcher'](packed) == source
    data = packed.encode()
    assert len(data) <= 4 * 1024**2
    (release / 'launcher-game.html').write_bytes(data)
    manifest.update(version=VERSION, sha256=sha(data), html_url=manifest['html_url'].replace(OLD, VERSION))
    (out / 'latest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Browser {sha(web)}; launcher {sha(data)}, {len(data):,} bytes.', flush=True)


def package(repo, out, previous):
    assert sha(previous.read_bytes()) == OLD_ZIP
    release = out / 'releases' / VERSION
    target = release / ZIP
    notes = {name: (HERE / name).read_bytes() for name in NOTES}
    for name, data in notes.items():
        (release / name).write_bytes(data)
    compact = (release / 'launcher-game.html').read_bytes()
    with ZipFile(previous) as old, ZipFile(target, 'x', ZIP_DEFLATED, compresslevel=9) as new:
        for item in old.infolist():
            if item.filename == 'game.html':
                value = compact
            elif item.filename in notes:
                value = notes[item.filename]
            else:
                value = old.read(item)
            new.writestr(item, value)
        for name, data in notes.items():
            info = ZipInfo(f'releases/{VERSION}/{name}', (2026, 11, 30, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            new.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    archive = (repo / 'archive.html').read_text()
    old_row = re.search(r'<li data-version="' + re.escape(OLD) + r'">.*?</li>', archive)[0]
    new_row = re.sub(r'\d+\.\d+ MB', f'{target.stat().st_size / 1024**2:.2f} MB', old_row.replace(OLD, VERSION))
    (out / 'archive.html').write_text(replace_once(archive, old_row, new_row + '\n' + old_row.replace(' ・ 現行配布', '')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('repo', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--zip', type=Path)
    parser.add_argument('--unpacked', action='store_true')
    args = parser.parse_args()
    editions(args.repo.resolve(), args.out.resolve(), args.unpacked)
    if args.zip:
        package(args.repo, args.out, args.zip)
