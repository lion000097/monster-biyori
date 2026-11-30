from pathlib import Path
from hashlib import sha256
import base64,sys,runpy,re,json
HERE=Path(__file__).resolve().parent
OLD='1.26.26'
VERSION='1.26.27'
BASE_ZIP='d164841321e8a620983bcc688d739ec70b398d48c8b7856ee6cb6eed1d752adb'
def digest(b):return sha256(b).hexdigest()
if __name__=='__main__':
    base,codec_path,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    codec=runpy.run_path(str(codec_path.resolve()))
    reviewed=json.loads((HERE/'reviewed.json').read_text())
    previous=base/'releases'/OLD/'launcher-game.html'
    for kind,source,reference,target in [('web',(base/'game.html').read_text(),'candidateWebSHA256','game.html'),('offline',codec['unpack_launcher'](previous.read_text()),'candidateLauncherProgramSHA256','offline-program.html')]:
        pattern=r'''(["']?theater["']?:\[320,["'][a-f0-9]+["'],["'])([A-Za-z0-9+/=]+)(["']\])'''
        encoded=base64.b64encode((HERE/(kind+'.bin')).read_bytes()).decode()
        source,count=re.subn(pattern,lambda m:m[1]+encoded+m[3],source)
        assert count==1
        source=source.replace('[[[74,185],[153,220]],[],[],[[171,218],[245,183]]]','[[[77,200],[171,237]],[],[],[[152,240],[244,205]]]')
        assert digest(source.encode())==reviewed[reference]
        assert source.count(OLD)==3
        source=source.replace(OLD,VERSION).replace('街の施設と装飾を描き直し</footer>','まもの大劇場の高さを調整</footer>')
        (out/target).write_text(source)
    packed=codec['pack'](source,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==source and len(packed.encode())<=4194304
    (out/'launcher-game.html').write_text(packed)
    (out/'approved.json').write_text(json.dumps({k:digest((out/n).read_bytes()) for k,n in [('webSHA256','game.html'),('unpackedLauncherSHA256','offline-program.html'),('launcherSHA256','launcher-game.html')]}))
