"""Verify the approved game programs and every path and file in the release ZIP."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
VERSION = '1.26.11'


def zip_fingerprint(archive):
    digest = sha256()
    names = sorted(archive.namelist())
    assert len(names) == len(set(names))
    for name in names:
        digest.update(name.encode('utf-8') + b'\0' + sha256(archive.read(name)).digest())
    return digest.hexdigest()


def check(root):
    validation = json.loads((HERE/'validation.json').read_text())
    rel = root/'releases'/VERSION
    web = (root/'game.html').read_bytes()
    launcher = (rel/'launcher-game.html').read_bytes()
    assert sha256(web).hexdigest() == validation['game_sha256']
    assert sha256(launcher).hexdigest() == validation['launcher_sha256']
    assert len(launcher) == validation['launcher_bytes']
    assert (rel/'game.html').read_bytes() == web
    manifest = json.loads((root/'latest.json').read_text())
    assert manifest['version'] == VERSION and manifest['sha256'] == validation['launcher_sha256']
    with ZipFile(rel/f'monster-biyori-{VERSION}.zip') as archive:
        assert len(archive.namelist()) == validation['zip_entries']
        assert zip_fingerprint(archive) == validation['release_zip_contents_sha256']
        assert archive.read('game.html') == launcher
        for path in rel.glob('*.js'):
            assert path.read_bytes() == archive.read(path.name), path.name
    print(f'Verified {VERSION} web, launcher and {validation["zip_entries"]} ZIP entries.')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
