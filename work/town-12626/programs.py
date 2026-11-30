from pathlib import Path
from hashlib import sha256
import sys, runpy, subprocess, json
HERE=Path(__file__).resolve().parent
OLD='1.26.25'
VERSION='1.26.26'
BASE_ZIP='74e08d640e0a9bef08658cbe6d30aa695babb50aa6a64bad941add2858ccc949'
def digest(b):return sha256(b).hexdigest()
if __name__=='__main__':
    base,codec_path,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    codec=runpy.run_path(str(codec_path.resolve()))
    previous=base/'releases'/OLD/'launcher-game.html'
    old_program=out/'previous.html'
    old_program.write_text(codec['unpack_launcher'](previous.read_text()))
    for path,delta,name in [(base/'game.html','browser','game.html'),(old_program,'launcher','offline-program.html')]:
        subprocess.run(['zstd','-q','-d','--long=27','--patch-from='+str(path),str(HERE/(delta+'.patch.zst')),'-o',str(out/name)],check=True)
    offline=(out/'offline-program.html').read_text()
    packed=codec['pack'](offline,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==offline
    (out/'launcher-game.html').write_text(packed)
