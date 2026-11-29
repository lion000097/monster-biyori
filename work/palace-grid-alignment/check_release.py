"""Match a distribution to the game tested with existing saves and all packaged files."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def archive_digest(archive):
    result = sha256()
    for name in sorted(archive.namelist()):
        result.update(name.encode('utf-8') + b'\0')
        result.update(sha256(archive.read(name)).digest())
    return result.hexdigest()


def verify(out):
    expected = json.loads((HERE / 'validation.json').read_text())
    version = expected['candidate']
    rel = out / 'releases' / version
    for file, key in ((out / 'game.html', 'browser_sha256'), (rel / 'launcher-game.html', 'launcher_sha256')):
        if sha256(file.read_bytes()).hexdigest() != expected[key]:
            raise ValueError('The reviewed game differs from ' + str(file))
    with ZipFile(rel / f'monster-biyori-{version}.zip') as archive:
        if len(archive.infolist()) != expected['zip_entries'] or archive_digest(archive) != expected['zip_contents_sha256']:
            raise ValueError('ZIP contents differ from the checked distribution')
        for sidecar in rel.glob('*.js'):
            if archive.read(sidecar.name) != sidecar.read_bytes():
                raise ValueError('ZIP art differs from ' + sidecar.name)
    print('Verified both reviewed games and all files in the ZIP.')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('out', type=Path)
    verify(parser.parse_args().out)
