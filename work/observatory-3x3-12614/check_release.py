"""Run the project's full archive inspection once, then record this exact ZIP."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
from zipfile import ZipFile
import json, runpy, sys
from release import HERE, OLD, VERSION

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def check(base, out):
    v=json.loads((HERE/'reviewed.json').read_text())
    rel=out/'releases'/VERSION
    archive=rel/f'monster-biyori-{VERSION}.zip'
    web=out/'game.html'; launcher=rel/'launcher-game.html'
    assert digest(web)==v['web_sha256'] and digest(launcher)==v['launcher_sha256']
    assert launcher.stat().st_size==v['launcher_bytes']
    with ZipFile(base/'releases'/OLD/f'monster-biyori-{OLD}.zip') as old:
        expected=set(old.namelist())|{f'releases/{VERSION}/{n}' for n in ('PROGRESS.md','CHANGELOG.md','TESTING.md')}
    with ZipFile(archive) as zipped:
        names=zipped.namelist()
        assert len(names)==len(set(names))==len(expected) and set(names)==expected
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names)
        for file in rel.glob('*.js'):
            assert digest(file)==v['banks'][file.name]
            assert zipped.read(file.name)==file.read_bytes()
        for name in ('PROGRESS.md','CHANGELOG.md','TESTING.md'):
            assert zipped.read(name)==(rel/name).read_bytes() and VERSION.encode() in zipped.read(name)
    preflight=runpy.run_path(str(base/'tools/release_preflight.py'))
    version,length,launcher_hash=preflight['check'](lambda n:(out/n).read_bytes())
    assert version==VERSION and length==v['launcher_bytes'] and launcher_hash==v['launcher_sha256']
    zd=digest(archive)
    record={'version':version,'web_sha256':v['web_sha256'],'launcher_sha256':launcher_hash,'launcher_bytes':length,
            'zip_sha256':zd,'zip_entries':len(expected),'zip_bytes':archive.stat().st_size,'banks':v['banks']}
    (rel/'SHA256SUMS').write_text(f"{v['web_sha256']}  game.html\n{launcher_hash}  launcher-game.html\n{zd}  {archive.name}\n")
    (rel/'checked.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Final ZIP passed CRC, required-file, version and entry checks:',len(expected),'entries;',zd,flush=True)

if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
