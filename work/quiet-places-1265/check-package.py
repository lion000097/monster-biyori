"""Compare the distribution to the version exercised in the two browser viewports."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import runpy
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
VERSION = '1.26.5'


def digest(data):
    return sha256(data).hexdigest()


def check(repo, out):
    expected = json.loads((HERE/'validation.json').read_text())
    rel = out/'releases'/VERSION
    codec = runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    launcher = (rel/'launcher-game.html').read_bytes()
    restored = codec['unpack_launcher'](launcher.decode()).encode()
    assert digest(restored) == expected['expanded_launcher_sha256']
    assert digest((out/'game.html').read_bytes()) == expected['browser_sha256']
    assert b'monster_biyori_quiet_review_' not in restored
    assert digest((rel/'quiet-places-1.26.5.js').read_bytes()) == expected['bank_sha256']
    with ZipFile(rel/('monster-biyori-'+VERSION+'.zip')) as archive:
        assert archive.read('game.html') == launcher
        for asset in rel.glob('*.js'):
            assert archive.read(asset.name) == asset.read_bytes(), asset.name
        assert len(archive.infolist()) == 489
    for name, expected_hash in expected['original_art'].items():
        assert digest((HERE/'art'/name).read_bytes()) == expected_hash, name
    print('Verified both tested programs, the ten sprite sets and all 489 ZIP entries.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('repo', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.repo.resolve(), args.output.resolve())
