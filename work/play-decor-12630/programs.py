from pathlib import Path
from hashlib import sha256
import runpy,sys,json
import compact as small
from apply import integrate,one
HERE=Path(__file__).resolve().parent
OLD='1.26.28'
VERSION='1.26.30'
BASE_ZIP='241d3e6a7b39ff33295527f2417a47573b22807c46a5f12e21d3a9d1f1acc1c7'
BANK='play-decor-1.26.30.js'
def digest(b):return sha256(b).hexdigest()
def program(base,decode,out):
    out.mkdir(exist_ok=True,parents=True)
    web=(base/'game.html').read_text()
    old=(base/'releases'/OLD/'launcher-game.html').read_text()
    assert digest(old.encode())=='e5c5cd18ffe41cffd53aa3b113c7c617ae647090e4d57ffec9bb05c569b27a08'
    original=decode(old)
    edits=[]
    def edit(s,a,b,count=1):
        edits.append([a,b]);return one(s,a,b,count)
    small.one=edit
    compact=small.compact(original,review=False)
    for a,b in [(OLD,VERSION),('まもの大劇場を宮殿風に改装</footer>','モンスターが遊ぶ装飾9種</footer>')]:
        assert a in compact
        edits.append([a,b]);compact=compact.replace(a,b)
    web=integrate(web).replace(OLD,VERSION).replace('まもの大劇場を宮殿風に改装</footer>','モンスターが遊ぶ装飾9種</footer>')
    patch=json.dumps(edits,ensure_ascii=False,separators=(',',':'))
    (out/BANK).write_text('globalThis.playDecorRelease='+patch+';\n')
    loader=(HERE/'loader.js').read_text().replace('PATCH_HASH',digest(patch.encode()))
    packed=one(old,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    packed=one(packed,"document.addEventListener('DOMContentLoaded',()=>{","document.addEventListener('DOMContentLoaded',async()=>{")
    packed=one(packed,'const html=decoded;',loader)
    assert len(packed.encode())<=4194304
    for name,body in [('game.html',web),('launcher-game.html',packed),('offline-program.html',compact)]: (out/name).write_text(body)
    (out/'approved.json').write_text(json.dumps(dict(webSHA256=digest(web.encode()),unpackedLauncherSHA256=digest(compact.encode()),launcherSHA256=digest(packed.encode()))))
if __name__=='__main__':
    base,codec,out=map(Path,sys.argv[1:]);program(base,runpy.run_path(str(codec.resolve()))['unpack_launcher'],out)
