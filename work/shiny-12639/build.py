"""Reproduce the approved 127-species art, assemble v1.26.39 and build its distribution."""
import argparse
import base64
import copy
import hashlib
import json
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from archives import rotate

HERE=Path(__file__).resolve().parent
OLD,VERSION='1.26.38','1.26.39'
PREVIOUS_BANK='town-unlocks-'+OLD+'.js'
BANK='town-unlocks-'+VERSION+'.js'
PREFIX='globalThis.biyoriTownArt35='
OLD_WEB='d75302891c24f2ee25aee3a90c2b1009f61634eb29527cfd8eefd71b67b181ec'
OLD_LAUNCHER='7b66e25046bad582fa08facf99e9322f78f88101f01ca2c530886deb0b1a0e26'
OLD_INNER='54a17490e26ddb62dc2fd7999c56a10c7d4261b7495235af8224da590dacda90'
OLD_ZIP='391079787d8700cbabe732853058d80a77a9a0178863b1aba6b951f437d8a260'
NORMAL_RGBA='ad81b578adb07021338071489e5ed4eca4bb87251afe302ef962adbf0216ed57'
APPROVED_RGBA='6c4224a5276ac3f7fdd491d5bdf41d15b5e32a2e4f4cb8a74f166104e4aca211'
CHANGELOG='''# もんすたー日和 1.26.39

本編全127種の色違いを描き直しました。図鑑でも街でも、毛の重なり、羽先の光、鱗や結晶の陰影が見えるように、部位ごとに配色を調整しました。既存の色違いにも反映されます。
'''
NOTES={'CHANGELOG.md':CHANGELOG,'PROGRESS.md':'''# 1.26.39 作業記録

対象は本編全127種の色違い。v1.26.38を基準に図鑑127枚・街1,524コマを反映した。制作と再現用ソースは work/shiny-12639。配布物のSHA-256はSHA256SUMSに記録。
''','TESTING.md':'''# 1.26.39 確認項目

図鑑と街4方向の全コマを、採用済みのRGBAと照合した。通常色・足元・サイズ・輪郭は基準版と一致。移動・停止のコマ順、出現抽選、旧セーブの読み込みと再保存を確認した。配布ZIPは最終ビルドで全件検査する。
'''}

def sha(buf):return hashlib.sha256(buf).hexdigest()
def write_json(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def b64(buf):return base64.b64encode(buf).decode('ascii')
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('Unexpected release input: '+a[:80])
    return s.replace(a,b,1)

def build_art(repo,work,browser):
    buffers=work/'buffers'
    (work/'pack').mkdir(parents=True)
    subprocess.run(['node',str(HERE/'extract.cjs'),str(repo/'game.html'),str(buffers),browser],check=True)
    def fingerprint(pattern):
        files=sorted(buffers.glob(pattern))
        if len(files)!=127:raise ValueError('Incomplete roster')
        digest=hashlib.sha256()
        for f in files:digest.update(f.read_bytes())
        return digest.hexdigest()
    assert fingerprint('[0-9][0-9][0-9].rgba')==NORMAL_RGBA
    subprocess.run(['node',str(HERE/'author/paint.cjs'),str(work)],check=True)
    assert fingerprint('*-new.rgba')==APPROVED_RGBA
    return (work/'pack/shiny-bank.json').read_text(encoding='utf-8')

def edition(source,assets,replace=once):
    install=runpy.run_path(str(HERE/'pack/apply.py'))['apply']
    s=install(source,bank=assets,substitute=replace)
    for old,new in [(f'Ver.{OLD} |',f'Ver.{VERSION} |'),
                    (f'Ver.{OLD} — 施設の描き直しと劇場の舗装',f'Ver.{VERSION} — 全127種の色違いを描き直し'),
                    (f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'")]:
        s=replace(s,old,new)
    return s

def emit(base,ops):
    return b''.join(base[x[0]:x[1]] if isinstance(x,list) else x for x in ops)

def interval(ops,lo,hi):
    start=0
    for op in ops:
        size=op[1]-op[0] if isinstance(op,list) else len(op)
        a,b=max(0,lo-start),min(hi-start,size)
        if a<b:yield [op[0]+a,op[0]+b] if isinstance(op,list) else op[a:b]
        start+=size
        if start>=hi:break

def build_launcher(repo,outer,old_bank,assets):
    decoder=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))['unpack_launcher']
    base=decoder(outer.decode()).encode()
    old_encoded=json.loads(old_bank.decode().removeprefix(PREFIX).removesuffix(';\n'))
    data=subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(old_encoded))
    ops=[x if isinstance(x,list) else base64.b64decode(x) for x in json.loads(data)]
    original=emit(base,ops)
    assert sha(original)==OLD_INNER
    def record(s,a,b):
        nonlocal ops
        updated=once(s,a,b)
        binary=s.encode();left=binary.index(a.encode());right=left+len(a.encode())
        ops=[*interval(ops,0,left),b.encode(),*interval(ops,right,len(binary))]
        return updated
    inner=edition(original.decode(),assets,record).encode()
    assert emit(base,ops)==inner
    data=json.dumps([x if isinstance(x,list) else b64(x) for x in ops],separators=(',',':')).encode()
    packed=b64(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=data))
    bank=(PREFIX+json.dumps(packed)+';\n').encode()
    wrapper=outer.decode()
    for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),
                (PREVIOUS_BANK,BANK),('/releases/'+OLD+'/','/releases/'+VERSION+'/'),
                (sha(old_encoded.encode()),sha(packed.encode())),(OLD_INNER,sha(inner))]:
        wrapper=once(wrapper,a,b)
    wrapper=once(wrapper,"const encoder=new TextEncoder();",(HERE/'launcher-cache.js').read_text()+"\nconst encoder=new TextEncoder();")
    wrapper=once(wrapper,"try{data=localStorage.getItem(key)}catch{}","data=await bankCache38()")
    wrapper=once(wrapper,"catch{try{localStorage.setItem(key,data)}catch{}}","catch{await bankCache38(data)}")
    wrapper=wrapper.encode()
    assert len(wrapper)<=4*1024**2
    return wrapper,bank,inner

def make_dist(previous,dest,launcher,bank):
    assert sha(previous.read_bytes())==OLD_ZIP
    with ZipFile(previous) as src,ZipFile(dest,'x',ZIP_DEFLATED,compresslevel=9) as out:
        assert sha(src.read('game.html'))==OLD_LAUNCHER
        for member in src.infolist():
            name=member.filename
            info=copy.copy(member)
            if name==PREVIOUS_BANK:info.filename=BANK
            if name=='game.html':content=launcher
            elif name==PREVIOUS_BANK:content=bank
            elif name in NOTES:content=NOTES[name].encode()
            else:content=src.read(member)
            out.writestr(info,content)
        for name,text in NOTES.items():
            info=ZipInfo(f'releases/{VERSION}/{name}',(2026,12,1,0,0,0));info.external_attr=0o100644<<16
            out.writestr(info,text.encode(),compress_type=ZIP_DEFLATED)

def build(repo,out,previous,browser,expose_inner=False):
    dest=out/'releases'/VERSION;dest.mkdir(parents=True,exist_ok=True)
    old=repo/'releases'/OLD
    web=(repo/'game.html').read_bytes();outer=(old/'launcher-game.html').read_bytes();old_bank=(old/PREVIOUS_BANK).read_bytes()
    parent=json.loads((old/'checked.json').read_text())
    assert sha(web)==OLD_WEB and sha(outer)==OLD_LAUNCHER and sha(old_bank)==parent['bank_sha256']
    manifest=json.loads((repo/'latest.json').read_text());assert manifest['version']==OLD and manifest['sha256']==OLD_LAUNCHER
    with tempfile.TemporaryDirectory(prefix='biyori-shiny-') as td:
        assets=build_art(repo,Path(td),browser)
    web=edition(web.decode(),assets).encode();launcher,bank,inner=build_launcher(repo,outer,old_bank,assets)
    if expose_inner:(out/'expected-inner.html').write_bytes(inner)
    for p,data in [(out/'game.html',web),(dest/'game.html',web),(dest/'launcher-game.html',launcher),(dest/BANK,bank)]:p.write_bytes(data)
    manifest.update(version=VERSION,sha256=sha(launcher),html_url=manifest['html_url'].replace(OLD,VERSION));write_json(out/'latest.json',manifest)
    for name,txt in NOTES.items():(dest/name).write_text(txt,encoding='utf-8')
    report=dict(version=VERSION,web_sha256=sha(web),launcher_sha256=sha(launcher),launcher_bytes=len(launcher),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(inner),approved_rgba_sha256=APPROVED_RGBA)
    if previous:
        name=f'monster-biyori-{VERSION}.zip';package=dest/name
        make_dist(previous,package,launcher,bank)
        # Project preflight performs the single full CRC pass on the actual final ZIP.
        subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
        with ZipFile(package) as z:
            names=z.namelist()
            assert z.read(BANK)==bank and PREVIOUS_BANK not in names
            assert all(n in names for n in ['town-motion-1.25.96.js','town-terrain-1.26.1.js','citizen-walk-1.25.98.js'])
            report.update(zip_sha256=sha(package.read_bytes()),zip_name=name,zip_bytes=package.stat().st_size,zip_entries=len(names),full_zip_crc_passes=1)
        archive=(repo/'archive.html').read_text()
        row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
        replacement=re.sub(r'\d+\.\d+ MB',f'{package.stat().st_size/10**6:.2f} MB',row.replace(OLD,VERSION))
        (out/'archive.html').write_text(once(archive,row,replacement+'\n'+row.replace(' ・ 現行配布','')),encoding='utf-8')
        rotate(repo,out)
        names=[name,'game.html','launcher-game.html',BANK]
        (dest/'SHA256SUMS').write_text(''.join(f'{sha((dest/n).read_bytes())}  {n}\n' for n in names),encoding='ascii')
    write_json(dest/'checked.json',report)
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('repo',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--zip',type=Path);p.add_argument('--browser',default=shutil.which('google-chrome'));p.add_argument('--expose-inner',action='store_true')
    args=p.parse_args()
    if not args.browser:p.error('Supply the Chromium or Google Chrome executable')
    build(args.repo.resolve(),args.out.resolve(),args.zip.resolve() if args.zip else None,str(Path(args.browser).resolve()),args.expose_inner)
