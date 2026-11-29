"""Stage the approved-format files locally; this script does not publish them."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from release import OLD, VERSION, LAUNCHER_HASH, HERE

BASE_ZIP = 'd9dd00cb9889d7c7bf6003c1b4b063c969c1db59a5fe415811f0210d602b3d2e'

def stage(base, candidate, out):
    previous = base/'releases'/OLD
    rel = out/'releases'/VERSION
    rel.mkdir(parents=True, exist_ok=True)
    copyfile(candidate/'game.html', out/'game.html')
    copyfile(candidate/'game.html', rel/'game.html')
    copyfile(candidate/'launcher-game.html', rel/'launcher-game.html')
    compact = (rel/'launcher-game.html').read_bytes()
    name = 'monster-biyori-'+VERSION+'.zip'
    old_zip = previous/('monster-biyori-'+OLD+'.zip')
    assert sha256(old_zip.read_bytes()).hexdigest() == BASE_ZIP
    notes = {n:(HERE/n).read_bytes() for n in ('PROGRESS.md','CHANGELOG.md','TESTING.md')}
    with ZipFile(old_zip) as old, ZipFile(rel/name,'w') as new:
        assert sha256(old.read('game.html')).hexdigest() == LAUNCHER_HASH
        for info in old.infolist():
            filename = info.filename
            content = compact if filename == 'game.html' else notes.get(filename)
            if content is None: content = old.read(info)
            new.writestr(info, content)
            if '/' not in filename and filename.endswith('.js'):
                (rel/filename).write_bytes(content)
        for n, content in notes.items():
            info = ZipInfo('releases/'+VERSION+'/'+n, old.getinfo('game.html').date_time)
            new.writestr(info, content, compress_type=ZIP_DEFLATED)
            (rel/n).write_bytes(content)
    manifest = json.loads((base/'latest.json').read_text())
    assert manifest['version']==OLD and manifest['sha256']==LAUNCHER_HASH
    manifest.update(version=VERSION,html_url=manifest['html_url'].replace('/'+OLD+'/', '/'+VERSION+'/'),
                    sha256=sha256(compact).hexdigest())
    (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive = (base/'archive.html').read_text()
    old_row = re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    new_row = re.sub(r'\d+\.\d+ MB', f'{(rel/name).stat().st_size/1024**2:.2f} MB', old_row.replace(OLD,VERSION))
    (out/'archive.html').write_text(archive.replace(old_row,new_row+'\n'+old_row.replace(' ・ 現行配布',''),1))

if __name__ == '__main__':
    p=ArgumentParser()
    for key in ('base','candidate','out'):p.add_argument(key,type=Path)
    a=p.parse_args();stage(a.base,a.candidate,a.out)
