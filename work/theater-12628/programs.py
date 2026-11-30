from pathlib import Path
from hashlib import sha256
import base64,re,runpy,sys,json
HERE=Path(__file__).resolve().parent
OLD='1.26.27'
VERSION='1.26.28'
BASE_ZIP='6bd6eb2ba4e50d55788d077af829e4df422f3279ccbb191c959842035519b069'
def digest(b):return sha256(b).hexdigest()
def update(source,kind):
    pattern=r'''(["']?theater["']?:\[320,["'])([0-9a-f]+)(["'],["'])([A-Za-z0-9+/=]+)(["']\])'''
    encoded=base64.b64encode((HERE/(kind+'.bin')).read_bytes()).decode()
    source,count=re.subn(pattern,lambda m:m[1]+(HERE/'palette.txt').read_text()+m[3]+encoded+m[5],source)
    lamps='[[[77,200],[171,237]],[],[],[[152,240],[244,205]]]'
    assert count==1 and source.count(lamps)==1 and source.count(OLD)==3 and source.count('まもの大劇場の高さを調整</footer>')==1
    return source.replace(lamps,'[[[78,202],[167,238]],[],[],[[156,238],[246,204]]]').replace(OLD,VERSION).replace('まもの大劇場の高さを調整</footer>','まもの大劇場を宮殿風に改装</footer>')
if __name__=='__main__':
    base,codec_path,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
    codec=runpy.run_path(str(codec_path.resolve()));web=(base/'game.html').read_bytes();launcher=(base/'releases'/OLD/'launcher-game.html').read_bytes()
    assert digest(web)=='8daf67c2af08bb17783676e4685217c58a50fbd30f82126e5640d3c8d24059d4' and digest(launcher)=='fd34479b67a0a2176da969cf42846d19007f2e4bc2bbc88ff9e5ed5110b64f00'
    offline=update(codec['unpack_launcher'](launcher.decode()),'offline')
    web=update(web.decode(),'web')
    packed=codec['pack'](offline,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==offline and len(packed.encode())<=4194304
    for name,s in [('game.html',web),('offline-program.html',offline),('launcher-game.html',packed)]:(out/name).write_text(s)
    (out/'approved.json').write_text(json.dumps({k:digest(s.encode()) for k,s in [('webSHA256',web),('unpackedLauncherSHA256',offline),('launcherSHA256',packed)]}))
