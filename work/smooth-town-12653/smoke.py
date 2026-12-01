from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
import shutil,sys,tempfile,subprocess
from time_qa import test
old,web,package=map(Path,sys.argv[1:])
chrome=shutil.which('google-chrome') or shutil.which('chromium')
subprocess.run([sys.executable,str(Path(__file__).with_name('pixel_qa.py')),str(old),str(web),chrome],check=True)
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
    out=Path(d)
    with ZipFile(package) as z:
        for n in z.namelist():
            if not n.endswith('/') and ('/' not in n and n.endswith(('.html','.js','.webmanifest')) or n.startswith('app-icons/')):
                f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
    engine=pw.chromium.launch(executable_path=chrome,args=['--no-sandbox','--disable-dev-shm-usage'])
    test(engine,pw,web,out/'game.html')
    engine.close()
