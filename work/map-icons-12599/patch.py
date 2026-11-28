from pathlib import Path
import hashlib,json,runpy
HERE=Path(__file__).resolve().parent
def patch(text):
 def one(a,b=''):
  nonlocal text
  if text.count(a)!=1: raise ValueError(a[:65])
  text=text.replace(a,b,1)
 one("<title>もんすたー日和 Ver.1.25.98","<title>もんすたー日和 Ver.1.25.99")
 one("GAME_APP_VERSION='1.25.98'","GAME_APP_VERSION='1.25.99'")
 one("Ver.1.25.98 — 市民と旅人の街歩き</footer>","Ver.1.25.99 — 街マップの表示整理</footer>")
 one("if(o.shiny){ctx.fillStyle='#503977';ctx.fillRect(x-16,top-9,33,9);ctx.fillStyle='#fff173';ctx.font='bold 8px monospace';ctx.fillText('★ RARE',x-14,top-2)}")
 one("else if(o.job&&JOBS[o.job]){ctx.font='8px sans-serif';ctx.fillText(JOBS[o.job].icon,left+size-6,foot)}")
 one("top-(o.shiny?31:21)","top-21")
 one("top-(o.shiny?17:8)","top-8")
 return text
if __name__=='__main__':
 base=HERE/'base';out=HERE/'candidate';out.mkdir(exist_ok=True)
 manifest=json.loads((base/'latest.json').read_text());assert manifest['version']=='1.25.98'
 previous=(base/'launcher-game.html').read_bytes()
 assert hashlib.sha256(previous).hexdigest()==manifest['sha256']
 (out/'game.html').write_bytes(patch((base/'game.html').read_bytes().decode()).encode())
 codec=runpy.run_path(str(HERE.parent/'mb-art-12590/work/scene-camera-12581/build.py'))
 raw=patch(codec['unpack_launcher'](previous.decode()))
 packed=codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
 assert codec['unpack_launcher'](packed)==raw
 b=packed.encode(); assert len(b)<=4194304,len(b)
 (out/'launcher-game.html').write_bytes(b)
 print('launcher:',len(b),hashlib.sha256(b).hexdigest())
