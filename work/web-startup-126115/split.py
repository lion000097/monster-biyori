import re,base64,hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(src).hexdigest()=='417bdd06ed605ad94d7800a03af6079297bf420b204f9dbbeebcd636ae0d29d8'
root=Path(sys.argv[2]); assets=root/'releases/1.26.115/web-core';assets.mkdir(parents=True,exist_ok=True)
def store(b,ext):
 n=hashlib.sha256(b).hexdigest()[:24]+'.'+ext
 (assets/n).write_bytes(b)
 return './releases/1.26.115/web-core/'+n
s=src.decode()
s=s.replace('もんすたー日和 Ver.1.26.114 |','もんすたー日和 Ver.1.26.115 |',1)
# Keep PNGs consumed synchronously by the game's embedded byte decoder, plus small icon assets.
keep=set()
for m in re.finditer(r"(?:indexImage|lionImage)\.src\s*=\s*['\"](data:image/png;base64,[A-Za-z0-9+/=]+)",s): keep.add(m[1])
m=re.search(r'const guardianShells97\s*=\s*\{.*?\};',s,re.S)
if m: keep.update(re.findall(r'data:image/png;base64,[A-Za-z0-9+/=]+',m[0]))
def media(m):
 if m[0] in keep: return m[0]
 return store(base64.b64decode(m[2],validate=True),m[1])
s,k=re.subn(r'data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/=]{4096,})',media,s)
# Lazy-load exact soundtrack bytes only when the engine requests a track.
s,a=re.subn(r'(?<="music":")[A-Za-z0-9+/=]{10000,}',lambda x:store(base64.b64decode(x[0],validate=True),'mp3'),s)
assert a==9,a
s=s.replace('function decode(encoded){','async function decode(encoded){\n  if(encoded.startsWith("./releases/")){\n   const res=await fetch(encoded);if(!res.ok)throw Error("Audio load failed");\n   const buf=await res.arrayBuffer();return new Promise((ok,fail)=>audioTown75.decodeAudioData(buf,ok,fail));\n  }',1)
def script(m):
 return '<script src="'+store(m[1].encode(),'js')+'"></script>' if len(m[1])>10000 else m[0]
s=re.sub(r'<script>([\s\S]*?)</script>',script,s)
(root/'game.html').write_text(s)
print('media refs',k,'audio tracks',a,'html',len(s.encode()),'js',[p.stat().st_size for p in assets.glob('*.js')],'media sum',sum(p.stat().st_size for p in assets.iterdir() if p.suffix!='.js'),'asset count',len(list(assets.iterdir())))
