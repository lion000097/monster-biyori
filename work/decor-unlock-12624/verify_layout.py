"""Verify the required files and unchanged prior assets before the single CRC pass."""
import sys
from pathlib import Path
from zipfile import ZipFile

from build import NOTES, VERSION, ZIP

previous, release = map(Path, sys.argv[1:])
with ZipFile(previous) as old, ZipFile(release / ZIP) as final:
    notes = set(NOTES)
    versioned = {f'releases/{VERSION}/{name}' for name in notes}
    required = set(old.namelist()) | versioned
    assert set(final.namelist()) == required
    for item in old.infolist():
        if item.filename not in notes | {'game.html'}:
            copied = final.getinfo(item.filename)
            assert (item.file_size, item.CRC) == (copied.file_size, copied.CRC), item.filename
    for name in notes | versioned:
        assert final.read(name) == (release / Path(name).name).read_bytes()
    print(f'{len(required)} required ZIP entries present.')
