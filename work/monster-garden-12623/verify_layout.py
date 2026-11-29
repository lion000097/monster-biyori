"""Check the release inventory and changed companions before the standard CRC pass."""
import argparse
from pathlib import Path
from zipfile import ZipFile

parser = argparse.ArgumentParser()
parser.add_argument('old', type=Path)
parser.add_argument('release', type=Path)
args = parser.parse_args()
version = '1.26.23'
notes = {'CHANGELOG.md', 'PROGRESS.md', 'TESTING.md'}
new_notes = {f'releases/{version}/{n}' for n in notes}
bank = f'garden-{version}.js'
with ZipFile(args.old) as old, ZipFile(args.release / f'monster-biyori-{version}.zip') as current:
    expected = set(old.namelist()) | {bank} | new_notes
    assert set(current.namelist()) == expected
    for item in old.infolist():
        if item.filename not in notes | {'game.html'}:
            other = current.getinfo(item.filename)
            assert (item.CRC, item.file_size) == (other.CRC, other.file_size), item.filename
    for name in notes | new_notes | {bank}:
        data = (args.release / Path(name).name).read_bytes()
        assert current.read(name) == data, name
    print(f'{len(expected)} required ZIP entries present; versioned companions match.')
