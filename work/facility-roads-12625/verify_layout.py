"""Verify expected layout and exact metadata before one final CRC pass."""
import sys
from pathlib import Path
from zipfile import ZipFile
from build import NOTES, VERSION, ZIP
previous, release = map(Path, sys.argv[1:])
with ZipFile(previous) as old, ZipFile(release / ZIP) as new:
    notes=set(NOTES)
    versioned={f'releases/{VERSION}/{name}' for name in notes}
    required=set(old.namelist())|notes|versioned
    assert len(new.namelist())==len(required) and set(new.namelist())==required
    for item in old.infolist():
        if item.filename not in notes | {'game.html'}:
            copied = new.getinfo(item.filename)
            assert (item.file_size,item.CRC)==(copied.file_size,copied.CRC),item.filename
    for name in notes|versioned:
        assert new.read(name)==(release/Path(name).name).read_bytes()
    print(f'{len(required)} required ZIP entries present.')
