import json,hashlib,runpy,subprocess,base64
from pathlib import Path
OLD='1.26.84'
PREFIX=b'globalThis.biyoriTownArt35='
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack():
 root=Path('base-release');check=json.loads((root/'checked.json').read_bytes())
 web=Path('web.html').read_bytes();wrapper=(root/'launcher-game.html').read_bytes();bank=(root/f'town-unlocks-{OLD}.js').read_bytes()
 for k,b in [('web_sha256',web),('launcher_sha256',wrapper),('bank_sha256',bank)]:assert sha(b)==check[k],k
 base=runpy.run_path('helpers/work/scene-camera-12581/build.py')['unpack_launcher'](wrapper.decode()).encode()
 packed=json.loads(bank.removeprefix(PREFIX)[:-2])
 recipe=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(packed)))
 ops=[x if isinstance(x,list) else base64.b64decode(x) for x in recipe]
 inner=emit(base,ops);assert sha(inner)==check['launcher_expected_game_sha256']
 return web,wrapper,packed,base,ops,inner,check
def emit(base,ops):return b''.join(base[x[0]:x[1]] if isinstance(x,list) else x for x in ops)
if __name__=='__main__':Path('compact-base.html').write_bytes(unpack()[5])

