"""Build both official 1.26.25 game editions and optionally package their release."""
import argparse
import hashlib
import json
import re
import runpy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from patch import apply

HERE = Path(__file__).resolve().parent
OLD = '1.26.24'
VERSION = '1.26.25'
OLD_WEB = '0c2cbf96d830cc0b1b83bae353352808464cd912cebad7a72639556723737b98'
OLD_LAUNCHER = 'e9493b82863e3620c7f102ee7a3693c74027d43ce982700bf8ad122dabe85c84'
OLD_ZIP = 'b765c8f6d76d805daf110aaf922774a145305e088abdbf54467cc417acd3dfd2'
ZIP = f'monster-biyori-{VERSION}.zip'
NOTES = ('CHANGELOG.md', 'TESTING.md', 'PROGRESS.md')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def editions(repo, out, unpacked):
    release = out / 'releases' / VERSION
    release.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((repo / 'latest.json').read_text())
    original = (repo / 'game.html').read_bytes()
    launcher = (repo / 'releases' / OLD / 'launcher-game.html').read_bytes()
    assert manifest['version'] == OLD and sha(original) == OLD_WEB
    assert sha(launcher) == manifest['sha256'] == OLD_LAUNCHER
    web = apply(original.decode()).encode()
    assert sha(web) == 'bcee0e27df3665d886ec51f7e555f41289f2ac6a97e9e5f8e12e63eb1f8a0508'
    (out / 'game.html').write_bytes(web)
    (release / 'game.html').write_bytes(web)
    codec = runpy.run_path(str(repo / 'work/scene-camera-12581/build.py'))
    source = apply(codec['unpack_launcher'](launcher.decode()))
    if unpacked:
        (out / 'unpacked.html').write_text(source)
    packed = codec['pack'](source, binary_assets=True, dictionary=True, zstd_pack=True,
                           wide_words=True, zstd_level=22, embedded_inflater=True)
    assert codec['unpack_launcher'](packed) == source
    data = packed.encode()
    assert len(data) <= 4 * 1024**2
    assert sha(data) == '016ff8acde4e2d5921febe2ef4add5b18ce3a9197c41c94f19ce9830d4f43a16'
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
    new_row = re.sub(r'\d+\.\d+ MB', f'{target.stat().st_size / 10**6:.2f} MB', old_row.replace(OLD, VERSION))
    assert archive.count(old_row)==1 and f'data-version="{VERSION}"' not in archive
    (out / 'archive.html').write_text(archive.replace(old_row, new_row + '\n' + old_row.replace(' ・ 現行配布', ''), 1))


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
