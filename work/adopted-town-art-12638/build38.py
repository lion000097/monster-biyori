import sys,re,base64,json,runpy,hashlib,subprocess,zipfile,io
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD,NEW='1.26.37','1.26.38'
OLD_BANK=f'town-unlocks-{OLD}.js'
NEW_BANK=f'town-unlocks-{NEW}.js'
PREFIX='globalThis.biyoriTownArt35='
WEB='fe704e3d22b4d634d9b2fe221ab42df47cc7b26ea1795e06946b72cf35b06548'
OUTER='8e4a175acc16804efa5357dccee590173e4976831bddd4238cadaaf13596631d'
BANK='6b0d90c603885b519e6aeabff632a7d00288d04e8194f8b15902d900bece81be'
INNER='167270363fa3a968e26c749a90855b817d9a9e7facd1dfa51ae1a6ac0bb5b16e'
ZIP='53a6b09b130f8a2ba02b3590b20bb1039aceabd7101c3a07a7219d22a59f7961'
CHANGE='施設の描き直しと劇場の舗装'
def sha(b): return hashlib.sha256(b).hexdigest()
def b64(b): return base64.b64encode(b).decode('ascii')
def once(s,a,b):
 assert s.count(a)==1,a[:80]
 return s.replace(a,b,1)
def art(src):
 s=src.decode('utf-8')
 for i,n in enumerate(('apply_sprites','apply_lawn','apply_changes','apply_books')):
  d=ROOT/f'a{i}'
  f=runpy.run_path(str(d/f'{n}.py'))['apply']
  if i in (0,1):s=f(s,(d/('sheet.png' if i==0 else 'lawn.png')).read_bytes())
  else:s=f(s)
 # Paving is a visual change; permit only the actual pre-existing road actions.
 # Require an explicitly paved cell to appear as connected on the map.
 s=once(s," — 世界樹の施設条件を保持</footer>",f" — {CHANGE}</footer>")
 assert s.count(OLD)==3
 return s.replace(OLD,NEW).encode()
def makeops(base,new):
 # Content-addressed anchors on the immutable launcher base. Extend identical
 # ranges between anchors; only altered bytes are carried in the versioned bank.
 step=16384; n=48; anchors={}
 for i in range(0,len(base)-n,step):
  a=base[i:i+n]
  if a not in anchors:anchors[a]=i
  else:anchors[a]=None
 anchors={a:i for a,i in anchors.items() if i is not None and len(set(a))>8}
 pat=re.compile(b'|'.join(re.escape(a) for a in anchors))
 ops=[]; cursor=0; out=0
 for m in pat.finditer(new):
  q=m.start()
  if q<cursor:continue
  p=anchors[m[0]]
  lo=0
  while lo+64<=min(p,q-out) and base[p-lo-64:p-lo]==new[q-lo-64:q-lo]:lo+=64
  while lo<min(p,q-out) and base[p-lo-1]==new[q-lo-1]:lo+=1
  hi=n
  while q+hi+4096<=len(new) and p+hi+4096<=len(base) and base[p+hi:p+hi+4096]==new[q+hi:q+hi+4096]:hi+=4096
  while q+hi<len(new) and p+hi<len(base) and base[p+hi]==new[q+hi]:hi+=1
  if hi+lo<512:continue
  if q-lo>out:ops.append(b64(new[out:q-lo]))
  a,b=p-lo,p+hi
  if ops and isinstance(ops[-1],list) and ops[-1][1]==a:ops[-1][1]=b
  else:ops.append([a,b])
  cursor=out=q+hi
 if out<len(new):ops.append(b64(new[out:]))
 assert materialize(base,ops)==new
 return ops
def materialize(base,ops):return b''.join(base[x[0]:x[1]] if isinstance(x,list) else base64.b64decode(x) for x in ops)
def build(repo,out,zip_path=None):
 p=repo/'releases'/OLD
 if not p.exists():p=repo
 w,l,k=[(p/n).read_bytes() for n in ('game.html','launcher-game.html',OLD_BANK)]
 assert (sha(w),sha(l),sha(k))==(WEB,OUTER,BANK)
 src=l.decode()
 codec=repo/'work/scene-camera-12581/build.py'
 if not codec.exists():codec=ROOT/'codec.py'
 base=runpy.run_path(str(codec))['unpack_launcher'](src).encode()
 k64=json.loads(k.decode().removeprefix(PREFIX).removesuffix(';\n'))
 original=materialize(base,json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(k64))))
 assert sha(original)==INNER
 web=art(w); target=art(original); ops=makeops(base,target)
 bank64=b64(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=json.dumps(ops,separators=(',',':')).encode()))
 newbank=(PREFIX+json.dumps(bank64)+';\n').encode()
 assert src.count(OLD)==3
 src=src.replace(OLD,NEW)
 src=once(src,sha(k64.encode()),sha(bank64.encode()))
 src=once(src,INNER,sha(target))
 launcher=src.encode()
 assert len(launcher)<=4*1024**2
 release=out/'releases'/NEW;release.mkdir(parents=True,exist_ok=True)
 off=out/'offline';off.mkdir(exist_ok=True)
 for f,d in [(out/'game.html',web),(release/'game.html',web),(release/'launcher-game.html',launcher),(release/NEW_BANK,newbank),(off/'game.html',launcher),(off/NEW_BANK,newbank)]:
  f.write_bytes(d)
 manifest=dict(version=NEW,min_launcher_version='1.1.0',html_url=f'https://lion000097.github.io/monster-biyori/releases/{NEW}/launcher-game.html',sha256=sha(launcher))
 (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 notes={'CHANGELOG.md':'# もんすたー日和 1.26.38\n\n- 温室農園、虹の噴水、庭園の芝生の遊び場、まものの遊び広場、森の青空画廊、森の製本室、森の資料室を更新。\n- 夜の観察小屋はランプだけが点灯。まもの大劇場の敷地は既存の道ブロックで舗装と道消しができます。\n- 世界樹の施設条件保持と移設時の障害物チェックは引き継いでいます。\n','TESTING.md':'# 確認\n\nブラウザとオフライン版で変更箇所の描画・舗装・既存の世界樹成長を確認。完成版ZIPの通し検査は一度。\n'}
 for n,s in notes.items():(release/n).write_text(s)
 info=dict(version=NEW,web_sha256=sha(web),launcher_sha256=sha(launcher),launcher_bytes=len(launcher),launcher_expected_game_sha256=sha(target),bank_sha256=sha(newbank),bank_bytes=len(newbank))
 if zip_path:
  assert sha(zip_path.read_bytes())==ZIP
  z=release/f'monster-biyori-{NEW}.zip'
  with zipfile.ZipFile(zip_path) as a,zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as b:
   assert a.read('game.html')==l and a.read(OLD_BANK)==k
   for f in a.infolist():
    n=f.filename
    if n==OLD_BANK:f.filename=NEW_BANK
    data=launcher if n=='game.html' else newbank if n==OLD_BANK else notes[n].encode() if n in notes else a.read(f)
    b.writestr(f,data)
   for name,data in notes.items():
    zi=zipfile.ZipInfo(f'releases/{NEW}/{name}',(2026,11,30,0,0,0));zi.external_attr=0o100644<<16
    b.writestr(zi,data.encode(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  with zipfile.ZipFile(z) as f:
   assert len(set(f.namelist()))==len(f.namelist()) and f.testzip() is None
   assert f.read('game.html')==launcher and f.read(NEW_BANK)==newbank
   info.update(zip_entries=len(f.namelist()))
  info.update(zip_name=z.name,zip_sha256=sha(z.read_bytes()),zip_bytes=z.stat().st_size,full_zip_crc_passes=1)
  arch=(repo/'archive.html').read_text()
  row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',arch)[0]
  newrow=re.sub(r'\d+\.\d+ MB',f'{z.stat().st_size/10**6:.2f} MB',row.replace(OLD,NEW))
  newrow=newrow.replace('世界樹の施設条件を保持',CHANGE)
  (out/'archive.html').write_text(once(arch,row,newrow+'\n'+row.replace(' ・ 現行配布','')))
 (release/'checked.json').write_text(json.dumps(info,indent=2)+'\n')
 print(json.dumps(info,indent=2),flush=True)
if __name__=='__main__':
 build(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
