"""Test the exact build used by both distribution paths."""
from pathlib import Path
from zipfile import ZipFile
import shutil, sys, tempfile
from playwright.sync_api import sync_playwright
from qa import count_blanks, page, sounds
baseline, web, package=map(Path,sys.argv[1:])
with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
    out=Path(d)
    with ZipFile(package) as z:
        for n in z.namelist():
            if not n.endswith('/') and ('/' not in n and n.endswith(('.html','.js','.webmanifest')) or n.startswith('app-icons/')):
                f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
    engine=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for path,mobile in [(web,True),(web,False),(out/'game.html',True)]:
        ctx,p=page(engine,pw,path,mobile)
        vals=count_blanks(p)
        assert all(all(v) for v in vals),(path,mobile,vals)
        print('PASS thumbnail: ',path,mobile,vals,flush=True)
        ctx.close()
    sounds(engine,pw,baseline,[784,110,82,880])
    sounds(engine,pw,web,[])
    engine.close()
