from pathlib import Path
import ast,base64,hashlib,json,re,runpy,subprocess,sys,copy
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
from patch import patch

OLD,VERSION='1.26.56','1.26.57'
PREFIX=b'globalThis.biyoriTownArt35='
HERE=Path(__file__).resolve().parent
TITLE='池べりの浮き葉と風よみのリボン柵'
sha=lambda data:hashlib.sha256(data).hexdigest()
NOTES={'CHANGELOG.md':'# v1.26.57　池と橋の装飾\n\n池べりの浮き葉を新しい4方向の絵に更新。世界樹Lv5・120G。設置済みの浮き葉を引き継ぎ、クジラ・クラゲなど泳ぐ仲間にも反応する。風よみのリボン柵を世界樹Lv10・230Gで追加。どちらも1×1、個数上限・手入れ・報酬なし。\n','PROGRESS.md':'# 本編 v1.26.57\n公開元はv1.26.56。配布ZIPの照合値は checked.json と SHA256SUMS に記録。\n','TESTING.md':'# 本編 v1.26.57\n既存の浮き葉ID、遊泳反応、リボンの4方向、橋の通行、オフライン版を確認。\n'}
def make(repo,out,prior):
    parent=repo/'releases'/OLD
    checks=json.loads((parent/'checked.json').read_text())
    web0=(parent/'game.html').read_bytes()
    wrapper=(parent/'launcher-game.html').read_bytes()
    bank0=(parent/f'town-unlocks-{OLD}.js').read_bytes()
    for data,key in [(web0,'web_sha256'),(wrapper,'launcher_sha256'),(bank0,'bank_sha256'),(prior.read_bytes(),'zip_sha256')]:
        assert sha(data)==checks[key],key
    dest=out/'releases'/VERSION
    dest.mkdir(parents=True,exist_ok=True)
    webfile=dest/'game.html'
    edits=patch(web0,False)
    chunks=[];at=0
    for lo,hi,insert in edits:
        chunks.extend([web0[at:lo],insert]);at=hi
    web=b''.join(chunks+[web0[at:]])
    webfile.write_bytes(web);(out/'game.html').write_bytes(web)
    sys.path[0:0]=[str(repo/'tools'),str(repo/'work/shiny-12639')]
    helpers=runpy.run_path(str(repo/'work/shiny-12639/build.py'))
    unpack=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))['unpack_launcher']
    base=unpack(wrapper.decode()).encode()
    old_text=json.loads(bank0.removeprefix(PREFIX)[:-2])
    wire=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(old_text)))
    ops=[v if isinstance(v,list) else base64.b64decode(v) for v in wire]
    inner=helpers['emit'](base,ops)
    assert sha(inner)==checks['launcher_expected_game_sha256']
    edits=patch(inner,True)
    new_ops=[];expected=[];at=0
    for lo,hi,insert in edits:
        assert lo>=at
        new_ops.extend(helpers['interval'](ops,at,lo))
        new_ops.append(insert);expected.extend((inner[at:lo],insert));at=hi
    new_ops.extend(helpers['interval'](ops,at,len(inner)))
    expected.append(inner[at:])
    updated=b''.join(expected)
    assert helpers['emit'](base,new_ops)==updated
    wire=json.dumps([v if isinstance(v,list) else base64.b64encode(v).decode() for v in new_ops],separators=(',',':')).encode()
    encoded=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=wire)).decode()
    for old,new in [(OLD,VERSION),(sha(old_text.encode()),sha(encoded.encode())),(sha(inner),sha(updated))]:
        assert old.encode() in wrapper
        wrapper=wrapper.replace(old.encode(),new.encode())
    assert len(wrapper)<=4*1024**2
    (dest/'launcher-game.html').write_bytes(wrapper)
    bank_name=f'town-unlocks-{VERSION}.js'
    bank=PREFIX+json.dumps(encoded).encode()+b';\n'
    (dest/bank_name).write_bytes(bank)
    (out/'inner-test-only.html').write_bytes(updated)
    zip_name=f'monster-biyori-{VERSION}.zip'
    zpath=dest/zip_name
    with ZipFile(prior) as src, ZipFile(zpath,'x',ZIP_DEFLATED) as dst:
        for item in src.infolist():
            n=item.filename; info=copy.copy(item)
            if n=='game.html':data=wrapper
            elif n==f'town-unlocks-{OLD}.js':info.filename=bank_name;data=bank
            elif n in NOTES:data=NOTES[n].encode()
            else:data=src.read(item)
            dst.writestr(info,data,compresslevel=9)
        for n,note in NOTES.items():
            info=ZipInfo(f'releases/{VERSION}/{n}',(2026,12,2,0,0,0))
            info.external_attr=0o100644<<16
            dst.writestr(info,note.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
        for name,encoded in json.loads((HERE/'sprites.json').read_text()).items():
            info=ZipInfo('建物ドット絵/'+name,(2026,12,2,0,0,0))
            info.external_attr=0o100644<<16
            dst.writestr(info,base64.b64decode(encoded),compress_type=ZIP_DEFLATED,compresslevel=9)
        entries=len(dst.namelist())
    latest=json.loads((repo/'latest.json').read_bytes())
    assert latest['version']==OLD and latest['sha256']==checks['launcher_sha256']
    latest.update(version=VERSION,html_url=latest['html_url'].replace(OLD,VERSION),sha256=sha(wrapper))
    dump=lambda p,x:p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
    dump(out/'latest.json',latest)
    for n,note in NOTES.items():(dest/n).write_text(note)
    arc=(repo/'work/monster-cutouts-12654/package.py').read_text()
    method=next(n for n in ast.parse(arc).body if isinstance(n,ast.FunctionDef) and n.name=='update_archive')
    gl={'OLD':OLD,'VERSION':VERSION,'re':re,'json':json}
    exec(ast.get_source_segment(arc,method),gl)
    gl['update_archive'](repo,out,zpath.stat().st_size)
    subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
    report=dict(version=VERSION,web_sha256=sha(web),launcher_sha256=sha(wrapper),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(updated),launcher_bytes=len(wrapper),zip_name=zip_name,zip_sha256=sha(zpath.read_bytes()),zip_bytes=zpath.stat().st_size,zip_entries=entries,full_zip_crc_passes=1)
    dump(dest/'checked.json',report)
    (dest/'SHA256SUMS').write_text(''.join(f'{sha((dest/n).read_bytes())}  {n}\n' for n in (zip_name,'game.html','launcher-game.html',bank_name)))
    print(json.dumps(report,indent=2))

if __name__=='__main__':
 make(*[Path(a).resolve() for a in sys.argv[1:]])
