"""Rebuild both 1.26.37 editions and the final release ZIP from 1.26.36."""
import argparse, base64, hashlib, json, re, runpy, subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
import patch as edits

OLD,NEW=edits.OLD,edits.NEW
BANK_OLD='town-unlocks-1.26.35.js'
BANK_NEW='town-unlocks-1.26.37.js'
WEB_SHA='6ad548113b9502b6da403615573b63f4c978900e984bc81ed46b955a895f8a5d'
LAUNCHER_SHA='2d3ff73f3504d6f91c14477cf81691221533e169647d26c1bff386cbdc30a5e0'
BANK_SHA='e068594147f2bb7efd8c8b7ab9bcf8d1b439f8ada9a81ee75dcbafd490972d14'
ZIP_SHA='987433e384abec567a66be03100c3d1dde9132fa6d8ddfd7ba783a1c05b118ae'
INNER35_SHA='55c565a20f4eb647f598baa55556ae6e56de2627d18134c77316f5d3957fb811'
INNER36_SHA='8ca75afe11d94592d51d39b431e900a2a164c8a1e04f532c48cc1ad56a99d32a'
NOTES={
'CHANGELOG.md':'# もんすたー日和 1.26.37\n\n- 世界樹の施設条件を達成したあとは、建て増ししてもその回の成長に追加強化は不要です。成長XP・G・キラキラの条件は従来通りです。\n',
'PROGRESS.md':'# 1.26.37 作業記録\n\n- 対象：本編の世界樹の施設条件のみ。レベルごとに達成時の必要軒数を保存し、建て増しで増やさない。必要な軒数を下回る撤去や、次のレベルへの成長は別に判定。\n- 1.26.36の移設修正、建物グラフィック、既存セーブ形式は維持。再現用ソースとテストは work/tree-growth-12637 を参照。\n',
'TESTING.md':'# 確認項目\n\n- 達成前の強化条件、達成後の建て増し、再読み込み、成長XP・G・キラキラ、次Lvでの再判定。\n- 通常のブラウザ表示およびZIP展開後のオフライン版。配布ZIP全体の検査は最終版に対して1回。\n',
}
def sha(x):return hashlib.sha256(x).hexdigest()
def b64(x):return base64.b64encode(x).decode('ascii')
def materialize(base,ops):
 return b''.join(base[a[0]:a[1]] if isinstance(a,list) else a for a in ops)
def take(ops,lo,hi):
 cursor=0
 for a in ops:
  n=a[1]-a[0] if isinstance(a,list) else len(a)
  left=max(0,lo-cursor);right=min(n,hi-cursor)
  if left<right:
   yield [a[0]+left,a[0]+right] if isinstance(a,list) else a[left:right]
  cursor+=n
  if cursor>=hi:return
def record_updates(s,ops):
 original=edits.replace
 def apply(source,pairs):
  nonlocal ops
  for old,new in pairs:
   assert source.count(old)==1,old
   raw=source.encode(); a,b=old.encode(),new.encode()
   i=raw.index(a)
   ops=[*take(ops,0,i),b,*take(ops,i+len(a),len(raw))]
   source=source.replace(old,new,1)
  return source
 edits.replace=apply
 try:
  s=apply(s,edits.PREVIOUS_LOADER_GUARD)
  assert sha(s.encode())==INNER36_SHA
  return edits.update(s,True),ops
 finally:edits.replace=original

def build(repo,out,previous,precheck):
 old=repo/'releases'/OLD; d=out/'releases'/NEW; d.mkdir(parents=True,exist_ok=True)
 web=(repo/'game.html').read_bytes(); launcher=(old/'launcher-game.html').read_bytes(); bank=(old/BANK_OLD).read_bytes()
 assert [sha(x) for x in (web,launcher,bank)]==[WEB_SHA,LAUNCHER_SHA,BANK_SHA]
 manifest=json.loads((repo/'latest.json').read_text());assert manifest['version']==OLD and manifest['sha256']==LAUNCHER_SHA
 codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
 base=codec['unpack_launcher'](launcher.decode()).encode()
 prefix='globalThis.biyoriTownArt35='
 bank64=json.loads(bank.decode().removeprefix(prefix).removesuffix(';\n'))
 orig=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(bank64)))
 ops=[x if isinstance(x,list) else base64.b64decode(x) for x in orig]
 inner=materialize(base,ops)
 assert sha(inner)==INNER35_SHA
 new_inner_s,ops=record_updates(inner.decode(),ops)
 new_inner=new_inner_s.encode();assert materialize(base,ops)==new_inner
 bank_arch=json.dumps([x if isinstance(x,list) else b64(x) for x in ops],separators=(',',':')).encode()
 zdata=subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=bank_arch)
 bank_new64=b64(zdata); bank_new=(prefix+json.dumps(bank_new64)+';\n').encode()
 outer=launcher.decode()
 start=outer.index('html=text.decode(joined);for(const [a,b]')
 end=outer.index('\n}catch{document.body.textContent=',start)
 outer=outer[:start]+'html=text.decode(joined);'+outer[end:]
 assert outer.count(OLD)==2
 outer=outer.replace(OLD,NEW)
 outer=edits.replace(outer,[(BANK_OLD,BANK_NEW),(sha(bank64.encode()),sha(bank_new64.encode())),(INNER35_SHA,sha(new_inner))])
 ln=outer.encode(); assert len(ln)<=4*1024**2
 wb=edits.update(web.decode()).encode()
 for f,data in [(out/'game.html',wb),(d/'game.html',wb),(d/'launcher-game.html',ln),(d/BANK_NEW,bank_new),(out/'expected-launcher-inner.html',new_inner)]:
  f.write_bytes(data)
 manifest.update(version=NEW,sha256=sha(ln),html_url=manifest['html_url'].replace(OLD,NEW))
 (out/'latest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for name,data in NOTES.items():(d/name).write_text(data)
 assert sha(previous.read_bytes())==ZIP_SHA
 zipfile=d/f'monster-biyori-{NEW}.zip'
 with ZipFile(previous) as src,ZipFile(zipfile,'x',ZIP_DEFLATED,compresslevel=9) as dst:
  assert src.read('game.html')==launcher and src.read(BANK_OLD)==bank
  for item in src.infolist():
   filename=item.filename
   if filename==BANK_OLD:item.filename=BANK_NEW
   value=ln if filename=='game.html' else bank_new if filename==BANK_OLD else NOTES[filename].encode() if filename in NOTES else src.read(item)
   dst.writestr(item,value)
  for name,data in NOTES.items():
   zi=ZipInfo(f'releases/{NEW}/{name}',(2026,11,30,0,0,0));zi.external_attr=0o100644<<16
   dst.writestr(zi,data.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
 with ZipFile(zipfile) as z:
  assert len(z.namelist())==len(set(z.namelist()))
  if not precheck:assert z.testzip() is None
  assert z.read('game.html')==ln and z.read(BANK_NEW)==bank_new
  entries=len(z.namelist())
 result=dict(version=NEW,zip_name=zipfile.name,zip_sha256=sha(zipfile.read_bytes()),zip_entries=entries,zip_bytes=zipfile.stat().st_size,full_zip_crc_passes=int(not precheck),previous_zip_sha256=ZIP_SHA,web_sha256=sha(wb),launcher_sha256=sha(ln),launcher_bytes=len(ln),bank_sha256=sha(bank_new),launcher_expected_game_sha256=sha(new_inner))
 (d/'checked.json').write_text(json.dumps(result,indent=2)+'\n')
 archive=(repo/'archive.html').read_text()
 row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
 newrow=re.sub(r'\d+\.\d+ MB',f'{zipfile.stat().st_size/10**6:.2f} MB',row.replace(OLD,NEW))
 (out/'archive.html').write_text(edits.replace(archive,[(row,newrow+'\n'+row.replace(' ・ 現行配布',''))]))
 print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('repo',type=Path);p.add_argument('out',type=Path);p.add_argument('--zip',type=Path,required=True);p.add_argument('--precheck',action='store_true')
 a=p.parse_args();build(a.repo.resolve(),a.out.resolve(),a.zip.resolve(),a.precheck)
