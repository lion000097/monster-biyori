import base64,json,hashlib,runpy,subprocess,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path('work/shiny-12639').resolve()))
sha=lambda b:hashlib.sha256(b).hexdigest()
old=Path('bank52.js').read_bytes()
prefix=b'globalThis.biyoriTownArt35='
old_text=json.loads(old.removeprefix(prefix)[:-2])
old_prog=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(old_text)))
old_prog=[b if isinstance(b,list) else base64.b64decode(b) for b in old_prog]
helper=runpy.run_path('work/shiny-12639/build.py')
wrap=Path('launcher52.html').read_text()
base=runpy.run_path('work/scene-camera-12581/build.py')['unpack_launcher'](wrap).encode()
old_inner=helper['emit'](base,old_prog)
new_prog=[]; at=0
for start,end,ins in json.loads(Path('inner-edits.json').read_bytes()):
 new_prog.extend(helper['interval'](old_prog,at,start))
 new_prog.append(base64.b64decode(ins));at=end
new_prog.extend(helper['interval'](old_prog,at,len(old_inner)))
new_inner=helper['emit'](base,new_prog)
assert new_inner==Path('inner53.html').read_bytes()
wire=json.dumps([b if isinstance(b,list) else base64.b64encode(b).decode() for b in new_prog],separators=(',',':')).encode()
packed=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=wire)).decode()
for a,b in [('1.26.52','1.26.53'),(sha(old_text.encode()),sha(packed.encode())),(sha(old_inner),sha(new_inner))]:
 assert a in wrap
 wrap=wrap.replace(a,b)
assert len(wrap.encode())<=4*1024**2
out=Path('preview');out.mkdir(exist_ok=True)
(out/'game.html').write_text(wrap)
(out/'town-unlocks-1.26.53.js').write_bytes(prefix+json.dumps(packed).encode()+b';\n')
with zipfile.ZipFile('public52.zip') as z:
 for n in z.namelist():
  if n not in ('game.html','town-unlocks-1.26.52.js') and (n.startswith('app-icons/') or '/' not in n and n.endswith(('.js','.webmanifest'))):
   p=out/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
print('launcher bundle',len(wrap.encode()),sha(wrap.encode()),sha(new_inner),len(packed))




