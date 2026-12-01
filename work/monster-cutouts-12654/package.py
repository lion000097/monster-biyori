"""Package the two reviewed 1.26.54 editions against the verified 1.26.53 ZIP."""
import argparse
import copy
import json
import re
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build import OLD, VERSION, sha

NOTES = {
    "CHANGELOG.md": """# もんすたー日和 1.26.54

街にいる花びらアゲハ、炭火ガ、振り子グモ、紫晶ヤモリ、たねぼうしウズラ、水晶カブト、時計仕掛けのヘビ、スイカモ、キリシカの輪郭に残っていた背景色を透過しました。通常色・色違いの4方向に反映されます。

モンスターを選ぶと、足元に小さな印が出ます。
""",
    "TESTING.md": """# 1.26.54 動作確認

ブラウザ版と展開したオフラインのランチャー版で、127種×通常色・色違い×4方向×3コマの3,048枚をそれぞれ照合。透明にした箇所以外の画素、図鑑の各絵を元版と比較した。全種・両色で選択・解除の508通りを確認。スマートフォン幅、1.26.53のセーブ読込・再保存を確認した。
""",
    "PROGRESS.md": """# 1.26.54 モンスターの切り抜き

対象は本編1.26.53に対する街マップの表示修正。ソースと再現手順は work/monster-cutouts-12654。基準は 3324888f39d7fc560bdfb8544877419df45d11fa。花びらアゲハを含む9種の輪郭と全127種の選択表示を修正。検査結果は TESTING.md。配布ZIPと各配信ファイルのSHA-256は同じバージョンの checked.json と SHA256SUMS に記録。
""",
}


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n")



def update_archive(repo, candidate, zip_size):
    page = (repo/"archive.html").read_text()
    entry = re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',page)
    if not entry or "現行配布" not in entry[0]:
        raise ValueError("Previous release missing from archive")
    active = re.findall(r'<a href="releases/([\d.]+)/game.html">ブラウザで開く</a>',page)
    if len(active) != 6 or active[0] != OLD or len(set(active)) != len(active):
        raise ValueError("Unexpected active archive entries")
    previous = entry[0]
    current = re.sub(r'[\d.]+ MB', f'{zip_size/10**6:.2f} MB', previous.replace(OLD,VERSION))
    page = page.replace(previous, current+'\n'+previous.replace(' ・ 現行配布',''), 1)
    retired = active[-1]
    prefix = f'releases/{retired}/'
    download = f'https://github.com/lion000097/monster-biyori/releases/download/v{retired}/monster-biyori-{retired}.zip'
    link = f' ・ <a href="{prefix}game.html">ブラウザで開く</a>'
    if page.count(link) != 1 or page.count('href="'+download+'"') != 1:
        raise ValueError("Retired release must have a single existing ZIP and web link")
    (candidate/'archive.html').write_text(page.replace(link,'',1))
    config = (repo/'_config.yml').read_text()
    fallback = (repo/'404.html').read_text()
    table = re.search(r'^const historical=(\{[^\n]+\});$',fallback,re.M)
    if not table:
        raise ValueError("Missing archive fallback table")
    history = json.loads(table[1])
    for filename in ('game.html','launcher-game.html'):
        path = prefix+filename
        if '"'+path+'"' in config or path in history:
            raise ValueError("Release already retired")
        config += f'  - "{path}"\n'
        history[path] = [retired,download,f'Ver. {retired} のZIP']
    (candidate/'_config.yml').write_text(config)
    (candidate/'404.html').write_text(fallback[:table.start(1)]+json.dumps(history,ensure_ascii=False,separators=(',',':'))+fallback[table.end(1):])


def package(repo, candidate, previous, expected_inner):
    parent = json.loads((repo/"releases"/OLD/"checked.json").read_text())
    if sha(previous.read_bytes()) != parent["zip_sha256"]:
        raise ValueError("Previous distribution checksum differs from its release")
    dest=candidate/"releases"/VERSION
    wrapper=(dest/"launcher-game.html").read_bytes()
    bank_name=f"town-unlocks-{VERSION}.js"
    bank=(dest/bank_name).read_bytes()
    name=f"monster-biyori-{VERSION}.zip"
    path=dest/name
    with ZipFile(previous) as src, ZipFile(path,"x",ZIP_DEFLATED) as dst:
        if src.read("game.html") != (repo/"releases"/OLD/"launcher-game.html").read_bytes():
            raise ValueError("Previous launcher mismatch")
        for item in src.infolist():
            n=item.filename
            info=copy.copy(item)
            if n=="game.html":
                data=wrapper
            elif n==f"town-unlocks-{OLD}.js":
                info.filename=bank_name
                data=bank
            elif n in NOTES:
                data=NOTES[n].encode()
            else:
                data=src.read(item)
            dst.writestr(info,data,compresslevel=9)
        for n,note in NOTES.items():
            info=ZipInfo(f"releases/{VERSION}/{n}",(2026,12,2,0,0,0))
            info.external_attr=0o100644<<16
            dst.writestr(info,note.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
    meta=json.loads((repo/"latest.json").read_text())
    if meta["version"] != OLD or meta["sha256"] != parent["launcher_sha256"]:
        raise ValueError("Update manifest must match preceding release")
    meta.update(version=VERSION,html_url=meta["html_url"].replace(OLD,VERSION),sha256=sha(wrapper))
    if meta["html_url"].split("/")[-2] != VERSION:
        raise ValueError("Unexpected update manifest path")
    dump(candidate/"latest.json",meta)
    update_archive(repo,candidate,path.stat().st_size)
    for n,note in NOTES.items():(dest/n).write_text(note)
    with ZipFile(path) as z:
        if z.read(bank_name)!=bank:
            raise ValueError("Packaged sprite data differs from checked edition")
        count=len(z.namelist())
    subprocess.run([sys.executable,str(repo/"tools/release_preflight.py"),"--root",str(candidate)],check=True)
    checked=dict(version=VERSION,web_sha256=sha((candidate/"game.html").read_bytes()),
                 launcher_sha256=sha(wrapper),launcher_bytes=len(wrapper),bank_sha256=sha(bank),
                 launcher_expected_game_sha256=expected_inner,zip_name=name,zip_sha256=sha(path.read_bytes()),
                 zip_bytes=path.stat().st_size,zip_entries=count,full_zip_crc_passes=1)
    dump(dest/"checked.json",checked)
    (dest/"SHA256SUMS").write_text("".join(f"{sha((dest/n).read_bytes())}  {n}\n" for n in (name,"game.html","launcher-game.html",bank_name)))
    print(json.dumps(checked,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","candidate","previous"):p.add_argument(name,type=Path)
    p.add_argument("inner_sha256")
    a=p.parse_args()
    package(a.repo.resolve(),a.candidate.resolve(),a.previous.resolve(),a.inner_sha256)
