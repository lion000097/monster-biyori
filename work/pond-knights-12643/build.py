"""Publish the approved bridge and knight artwork on both v1.26.39 runtime editions."""
import argparse
import base64
import copy
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
OLD, VERSION = '1.26.39', '1.26.43'
BANK = f'town-unlocks-{VERSION}.js'
OLD_BANK = f'town-unlocks-{OLD}.js'
PREFIX = 'globalThis.biyoriTownArt35='
NOTES = {
    'CHANGELOG.md': """# もんすたー日和 1.26.43

「施設」→「地形」に、池3マスを渡す「木の反り橋」と、池1マスに置ける「小さな板橋」が加わりました。横向きか縦向きを選んで架け、両端を岸の道につなぐと、市民もモンスターも行き来します。橋を撤去すると池が残ります。

街の吹き出し54種類が、白い「ちびまものの騎士像」の顔になりました。あいさつの笑顔と照れ笑い、おやつのおじぎ、観劇の涙など、場面に合わせて表情が動きます。
""",
    'PROGRESS.md': """# 本編 1.26.43 の公開記録

v1.26.39 のブラウザ本体と軽量ランチャーのゲームに採用済みの橋2種・吹き出し54種を反映。制作時に両方の実行版で照合したハッシュは work/pond-knights-12643/approved.json、配布ファイルのハッシュは releases/1.26.43/SHA256SUMS に記録。
""",
    'TESTING.md': """# 本編 1.26.43 の確認項目

橋の両岸の道、両方向の経路、側面からの進入制限、反り橋の高さ、撤去後の池を確認。全54種・108コマを原寸の見本と照合し、街のあいさつ・施設・仕事・おやつの各表示を確認。旧セーブの地形と橋の読み込み・再保存も確認した。

最終ZIPで一度だけ全項目のCRCを検査し、展開したランチャーをオフラインで起動する。配信先では公開ZIPと配信ファイルのSHA-256を照合する。
"""
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('Unexpected release data at '+old[:85])
    return s.replace(old, new, 1)

def write_json(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def edits(tag):
    raw = subprocess.check_output(['zstd','-qdc',str(HERE/(tag+'.edits.zst'))])
    return [(lo,hi,base64.b64decode(b,validate=True)) for lo,hi,b in json.loads(raw)]

def apply(data, changes):
    chunks=[];at=0
    for lo,hi,insert in changes:
        if not at<=lo<=hi<=len(data):raise ValueError('Overlapping change')
        chunks.extend((data[at:lo],insert));at=hi
    chunks.append(data[at:])
    return b''.join(chunks)

def launcher(repo, wrapper, old_art, accepted):
    shared = runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    base = shared['unpack_launcher'](wrapper.decode()).encode()
    previous = old_art.decode()
    assert previous.startswith(PREFIX) and previous.endswith(';\n')
    old_text = json.loads(previous[len(PREFIX):-2])
    old_data = json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(old_text)))
    # The updater's embedded base, decoder and verified local/offline cache stay identical.
    # Compose the new edits with the preceding edition's copy spans.
    program=[v if isinstance(v,list) else base64.b64decode(v) for v in old_data]
    sys.path.insert(0,str(repo/'work/shiny-12639'))
    helpers=runpy.run_path(str(repo/'work/shiny-12639/build.py'))
    emit,interval=helpers['emit'],helpers['interval']
    original=emit(base,program)
    assert sha(original)==accepted['previous']
    result=[];at=0
    for lo,hi,insert in edits('launcher'):
        assert at<=lo<=hi<=len(original)
        result.extend(interval(program,at,lo))
        if insert:result.append(insert)
        at=hi
    result.extend(interval(program,at,len(original)))
    inner=emit(base,result)
    assert sha(inner)==accepted['published']
    encoded=json.dumps([v if isinstance(v,list) else base64.b64encode(v).decode() for v in result],separators=(',',':')).encode()
    packed=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=encoded)).decode()
    outer=wrapper.decode()
    for a,b in [(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{VERSION}'"),(OLD_BANK,BANK),
                (f'/releases/{OLD}/',f'/releases/{VERSION}/'),(sha(old_text.encode()),sha(packed.encode())),
                (accepted['previous'],accepted['published'])]:
        outer=once(outer,a,b)
    wrapper=outer.encode()
    assert len(wrapper)<=4*1024**2
    return wrapper,(PREFIX+json.dumps(packed)+';\n').encode()

def archive(repo,out,size):
    page=(repo/'archive.html').read_text()
    entry=re.search('<li data-version="'+re.escape(OLD)+'">.*?</li>',page)[0]
    current=re.sub(r'\d+\.\d+ MB',f'{size/10**6:.2f} MB',entry.replace(OLD,VERSION))
    page=once(page,entry,current+'\n'+entry.replace(' ・ 現行配布',''))
    # Current plus five previous official distributions on Pages.
    active=re.findall(r'<a href="releases/([\d.]+)/game.html">ブラウザで開く</a>',page)
    assert active==[VERSION,OLD,'1.26.38','1.26.37','1.26.36','1.26.35','1.26.30'],active
    retired=active[-1];prefix='releases/'+retired+'/'
    url=f'https://github.com/lion000097/monster-biyori/releases/download/v{retired}/monster-biyori-{retired}.zip'
    assert page.count('href="'+url+'"')==1
    page=once(page,' ・ <a href="'+prefix+'game.html">ブラウザで開く</a>','')
    config=(repo/'_config.yml').read_text()
    fallback=(repo/'404.html').read_text()
    found=re.search(r'^const historical=(\{[^\n]+\});$',fallback,re.M)
    history=json.loads(found[1])
    for item in ('game.html','launcher-game.html'):
        path=prefix+item;assert '"'+path+'"' not in config and path not in history
        config+='  - "'+path+'"\n';history[path]=[retired,url,'Ver. '+retired+' のZIP']
    (out/'_config.yml').write_text(config)
    (out/'404.html').write_text(fallback[:found.start(1)]+json.dumps(history,ensure_ascii=False,separators=(',',':'))+fallback[found.end(1):])
    (out/'archive.html').write_text(page)

def package(previous,destination,boot,bank,parent):
    assert sha(previous.read_bytes())==parent['zip_sha256']
    with ZipFile(previous) as src,ZipFile(destination,'x',ZIP_DEFLATED,compresslevel=9) as dst:
        names=src.namelist()
        assert all(n in names for n in ('game.html',OLD_BANK,'town-motion-1.25.96.js','citizen-walk-1.25.98.js'))
        for member in src.infolist():
            n=member.filename;info=copy.copy(member)
            if n==OLD_BANK:info.filename=BANK;data=bank
            elif n=='game.html':data=boot
            elif n in NOTES:data=NOTES[n].encode()
            else:data=src.read(member)
            dst.writestr(info,data)
        for name,txt in NOTES.items():
            info=ZipInfo(f'releases/{VERSION}/{name}',(2026,12,1,0,0,0));info.external_attr=0o100644<<16
            dst.writestr(info,txt.encode(),compress_type=ZIP_DEFLATED)
    return len(names)+len(NOTES)

def build(repo,out,previous=None):
    accepted=json.loads((HERE/'approved.json').read_text())
    source=repo/'releases'/OLD
    dest=out/'releases'/VERSION;dest.mkdir(exist_ok=True,parents=True)
    parent=json.loads((source/'checked.json').read_text())
    baseline=(repo/'game.html').read_bytes()
    wrapper=(source/'launcher-game.html').read_bytes();old_bank=(source/OLD_BANK).read_bytes()
    meta=json.loads((repo/'latest.json').read_text())
    assert meta['version']==OLD and sha(baseline)==parent['web_sha256']==accepted['browser']['previous']
    assert sha(wrapper)==meta['sha256']==parent['launcher_sha256'] and sha(old_bank)==parent['bank_sha256']
    web=apply(baseline,edits('browser'));assert sha(web)==accepted['browser']['published']
    boot,bank=launcher(repo,wrapper,old_bank,accepted['launcher'])
    for f,content in [(out/'game.html',web),(dest/'game.html',web),(dest/'launcher-game.html',boot),(dest/BANK,bank)]:
        f.write_bytes(content)
    meta.update(version=VERSION,html_url=once(meta['html_url'],OLD,VERSION),sha256=sha(boot))
    write_json(out/'latest.json',meta)
    for n,s in NOTES.items():(dest/n).write_text(s,encoding='utf-8')
    report=dict(version=VERSION,web_sha256=sha(web),launcher_sha256=sha(boot),launcher_bytes=len(boot),bank_sha256=sha(bank),launcher_expected_game_sha256=accepted['launcher']['published'],town_faces=54,face_frames=108,bridge_types=2)
    if previous:
        name=f'monster-biyori-{VERSION}.zip';file=dest/name
        entries=package(previous,file,boot,bank,parent)
        subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
        archive(repo,out,file.stat().st_size)
        report.update(zip_name=name,zip_sha256=sha(file.read_bytes()),zip_bytes=file.stat().st_size,zip_entries=entries,full_zip_crc_passes=1)
        (dest/'SHA256SUMS').write_text(''.join(f'{sha((dest/n).read_bytes())}  {n}\n' for n in (name,'game.html','launcher-game.html',BANK)))
    write_json(dest/'checked.json',report)
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('repo',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--zip',type=Path)
    args=p.parse_args();build(args.repo.resolve(),args.out.resolve(),args.zip.resolve() if args.zip else None)
