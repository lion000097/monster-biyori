"""Build 1.26.36 from the verified 1.26.35 release."""
import argparse, base64, hashlib, json, re, runpy, subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

OLD, NEW = '1.26.35', '1.26.36'
BANK = 'town-unlocks-1.26.35.js'
WEB_SHA='82ff7195ca388ed37f88f22778759c605de120fce92d1f3f6b4a9aa040a0e121'
LAUNCHER_SHA='52e8e2fd8393fe1383ec86e0e0619c2eaf75be84c326b82b023860f9ebae286d'
BANK_SHA='e068594147f2bb7efd8c8b7ab9bcf8d1b439f8ada9a81ee75dcbafd490972d14'
ZIP_SHA='c5129b42e27abd49f060fd01e5aead41bbab4c2e94b881b73df458daf242b9c1'
INNER_SHA='55c565a20f4eb647f598baa55556ae6e56de2627d18134c77316f5d3957fb811'
NOTES={
 'CHANGELOG.md':'# もんすたー日和 1.26.36\n\n- 世界樹の移設先の6×6マスに木や石がある場合、設置できないようにしました。先に整地してから移設できます。\n',
 'TESTING.md':'# 確認項目\n\n- 木と石を含む候補地点で、プレビューと確定の両方が移設を拒否する。\n- 先に整地すれば移設でき、世界樹の成長レベルは変わらない。\n- ブラウザ版・オフラインランチャー版で確認。最終配布ZIPの全体検査は1回だけ行い、公開後はチェックサムを照合する。\n',
 'PROGRESS.md':'# 1.26.36 作業記録\n\n- 対象：本編の世界樹の移設チェックのみ。1.26.35 を基準とし、既存の絵、道や池の扱い、セーブ形式は変更しない。\n- ソース：work/world-tree-move-12636。確認結果と配布物のハッシュは checked.json と SHA256SUMS を参照。\n'}
COMMON=[
 ('🌳 世界樹の移動：6×6の範囲を選択。移設先の池・道・木・岩は整地されるよ。','🌳 6×6の移設先を選んでね。木や石は先に整地してね。移設先の池・道は取り除かれるよ。'),
 ('移動できないよ。解放済みの6×6マスで、他の施設と重ならない位置を選んでね','移動できないよ。正面が道につながる6×6マスを選んでね。木や石があれば先に整地してね'),
 (f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{NEW}'"),
 (f'Ver.{OLD} |',f'Ver.{NEW} |'),
 (f'Ver.{OLD} — 世界樹の成長としろガオのお届け・街の重なり修正</footer>', f'Ver.{NEW} — 世界樹の移設チェック修正</footer>'),
]
WEB=[('if(!unlocked(cx,cy))return false;\n    const occupant=getBuildingAt(cx,cy);','if(!unlocked(cx,cy)||sceneryAt(cx,cy))return false;\n    const occupant=getBuildingAt(cx,cy);')]+COMMON
INNER=[('if(!unlocked(s,l))return false;const d=getBuildingAt(s,l);if(d&&d.id!==n.id)return false}return true}const Vo=startMoving;', 'if(!unlocked(s,l)||sceneryAt(s,l))return false;const d=getBuildingAt(s,l);if(d&&d.id!==n.id)return false}return true}const Vo=startMoving;')]+COMMON
def sha(x): return hashlib.sha256(x).hexdigest()
def replace(s, pairs):
 for a,b in pairs:
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b,1)
 return s

def build(repo, out, previous, precheck=False):
 old=repo/'releases'/OLD
 d=out/'releases'/NEW
 d.mkdir(parents=True,exist_ok=True)
 web=(repo/'game.html').read_bytes()
 launcher=(old/'launcher-game.html').read_bytes()
 bank=(old/BANK).read_bytes()
 assert [sha(x) for x in (web,launcher,bank)]==[WEB_SHA,LAUNCHER_SHA,BANK_SHA]
 parsed=json.loads((repo/'latest.json').read_text())
 assert parsed['version']==OLD and parsed['sha256']==LAUNCHER_SHA
 codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
 base=codec['unpack_launcher'](launcher.decode()).encode()
 bank64=json.loads(bank.decode().removeprefix('globalThis.biyoriTownArt35=').removesuffix(';\n'))
 ops=json.loads(subprocess.run(['zstd','-qdc'],input=base64.b64decode(bank64),capture_output=True,check=True).stdout)
 inner=b''.join(base[o[0]:o[1]] if isinstance(o,list) else base64.b64decode(o) for o in ops)
 assert sha(inner)==INNER_SHA
 target=replace(inner.decode(),INNER).encode()
 patched_web=replace(web.decode(),WEB).encode()
 # Keep the verified art bank and packed base bytes. Apply the small checked patch
 # after the launcher reconstructs and verifies the 1.26.35 game.
 changes=json.dumps(INNER,ensure_ascii=False,separators=(',',':'))
 changes=changes.replace('</','<\\/')
 code="for(const [a,b] of "+changes+"){if(html.indexOf(a)<0||html.indexOf(a)!==html.lastIndexOf(a))throw Error('Move patch mismatch');html=html.replace(a,b)}"
 # JSON parses escaped slashes; the loop receives the literal closing tags.
 loader=replace(launcher.decode(),[
   COMMON[2],
   (f'/releases/{OLD}/\'+bank',f'/releases/{NEW}/\'+bank'),
   ('html=text.decode(joined);','html=text.decode(joined);'+code),
 ]).encode()
 assert len(loader)<=4*1024**2,len(loader)
 (out/'game.html').write_bytes(patched_web)
 (d/'game.html').write_bytes(patched_web)
 (d/'launcher-game.html').write_bytes(loader)
 (d/BANK).write_bytes(bank)
 (out/'expected-launcher-inner.html').write_bytes(target)
 parsed.update(version=NEW,sha256=sha(loader),html_url=parsed['html_url'].replace(OLD,NEW))
 (out/'latest.json').write_text(json.dumps(parsed,indent=2)+'\n')
 for name,v in NOTES.items(): (d/name).write_text(v)
 assert sha(previous.read_bytes())==ZIP_SHA
 zname=f'monster-biyori-{NEW}.zip'
 zip_path=d/zname
 with ZipFile(previous) as src,ZipFile(zip_path,'x',ZIP_DEFLATED,compresslevel=9) as dst:
  assert src.read('game.html')==launcher and src.read(BANK)==bank
  for item in src.infolist():
   value=loader if item.filename=='game.html' else NOTES[item.filename].encode() if item.filename in NOTES else src.read(item)
   dst.writestr(item,value)
  for name,v in NOTES.items():
   info=ZipInfo(f'releases/{NEW}/{name}',(2026,11,30,0,0,0))
   info.external_attr=0o100644<<16
   dst.writestr(info,v.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
 with ZipFile(zip_path) as z:
  assert len(z.namelist())==len(set(z.namelist()))
  if not precheck: assert z.testzip() is None
  assert z.read('game.html')==loader and z.read(BANK)==bank
  entries=len(z.namelist())
 summary=dict(version=NEW,zip_name=zname,zip_sha256=sha(zip_path.read_bytes()),zip_entries=entries,zip_bytes=zip_path.stat().st_size,full_zip_crc_passes=int(not precheck),previous_zip_sha256=ZIP_SHA,web_sha256=sha(patched_web),launcher_sha256=sha(loader),launcher_bytes=len(loader),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(target))
 (d/'checked.json').write_text(json.dumps(summary,indent=2)+'\n')
 archive=(repo/'archive.html').read_text()
 row=re.search(r'<li data-version="'+OLD.replace('.','\\.')+r'">.*?</li>',archive)[0]
 newrow=re.sub(r'\d+\.\d+ MB',f'{zip_path.stat().st_size/10**6:.2f} MB',row.replace(OLD,NEW))
 (out/'archive.html').write_text(replace(archive,[(row,newrow+'\n'+row.replace(' ・ 現行配布',''))]))
 print(json.dumps(summary,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('repo',type=Path); p.add_argument('out',type=Path); p.add_argument('--zip',type=Path,required=True)
 p.add_argument('--precheck',action='store_true')
 a=p.parse_args();build(a.repo.resolve(),a.out.resolve(),a.zip.resolve(),a.precheck)
