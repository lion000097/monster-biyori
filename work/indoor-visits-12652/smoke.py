"""Verify the browser file, the exact embedded renderer and offline launcher."""
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
import shutil,sys,tempfile,runpy,json,base64,subprocess,hashlib
from time_qa import ROOT,test
from rooms_qa import examine
web,package=map(Path,sys.argv[1:])
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
    out=Path(d)
    with ZipFile(package) as z:
        for n in z.namelist():
            if not n.endswith('/') and ('/' not in n and n.endswith(('.html','.js','.webmanifest')) or n.startswith('app-icons/')):
                f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
    wrapper=out/'game.html'
    base=runpy.run_path(str(ROOT/'work/scene-camera-12581/build.py'))['unpack_launcher'](wrapper.read_text()).encode()
    bank=(out/'town-unlocks-1.26.52.js').read_bytes()
    prog=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(json.loads(bank.removeprefix(b'globalThis.biyoriTownArt35=')[:-2]))))
    inner=b''.join(base[slice(*p)] if isinstance(p,list) else base64.b64decode(p) for p in prog)
    assert hashlib.sha256(inner).hexdigest()==json.loads((package.parent/'checked.json').read_text())['launcher_expected_game_sha256']
    raw=out/'inner52.html';raw.write_bytes(inner)
    engine=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    examine(engine,pw,web,False);examine(engine,pw,raw,True)
    test(engine,pw,web,wrapper)
    engine.close()
