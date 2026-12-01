import json,runpy,base64,subprocess
from pathlib import Path
from zipfile import ZipFile
f=runpy.run_path('work/scene-camera-12581/build.py')
with ZipFile('public44.zip') as z:
 wrapper=z.read('game.html'); bank=z.read('town-unlocks-1.26.44.js')
Path('launcher44.html').write_bytes(wrapper);Path('bank44.js').write_bytes(bank)
base=f['unpack_launcher'](wrapper.decode()).encode()
data=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(json.loads(bank.removeprefix(b'globalThis.biyoriTownArt35=')[:-2]))))
result=b''.join(base[slice(*x)] if isinstance(x,list) else base64.b64decode(x) for x in data)
Path('inner44.html').write_bytes(result)
