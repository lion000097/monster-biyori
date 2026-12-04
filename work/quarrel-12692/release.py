"""Package the approved main-game monster interaction."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

from build import OLD, VERSION, sha
HERE=Path(__file__).resolve().parent
BANK_NAME=f"town-unlocks-{VERSION}.js"

NOTES = {
 'CHANGELOG.md': '# もんすたー日和 1.26.92\n\n- 道で出会ったモンスター同士が、ときどき小さなけんかをするようになりました。プイッとそっぽを向いても、すぐに仲直りしてまた歩き出します。\n',
 'TESTING.md': (HERE/'TESTING.md').read_text(),
 'PROGRESS.md': '本編 1.26.91 → 1.26.92　街を歩く2匹に約6.5秒のけんかと仲直りのしぐさを追加。操作やお世話は不要。既存のセーブ形式を維持。検査結果は同じフォルダの checked.json を参照。\n'
}
def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')


def assemble_zip(prior, destination, play):
    # Update the existing compressed members in place so unchanged assets never need
    # to be decompressed during packaging. release_preflight performs the final CRC.
    with ZipFile(prior) as source:
        previous = set(source.namelist())
    old_bank = f'town-unlocks-{OLD}.js'
    removed = ['game.html', old_bank, *NOTES]
    assert set(removed) <= previous and BANK_NAME not in previous
    shutil.copyfile(prior, destination)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        history = stage/'releases'/VERSION
        history.mkdir(parents=True)
        shutil.copyfile(play/'game.html', stage/'game.html')
        shutil.copyfile(play/BANK_NAME, stage/BANK_NAME)
        for name, content in NOTES.items():
            (stage/name).write_text(content)
            (history/name).write_text(content)
        added = ['game.html', BANK_NAME, *NOTES, *(f'releases/{VERSION}/{name}' for name in NOTES)]
        env = dict(os.environ, TZ='UTC')
        stamp = 1796256000
        for name in added:
            os.chmod(stage/name, 0o644)
            os.utime(stage/name, (stamp, stamp))
        subprocess.run(['zip','-q','-d',str(destination),*removed],cwd=stage,env=env,check=True)
        subprocess.run(['zip','-q','-X','-9',str(destination),*added],cwd=stage,env=env,check=True)
    with ZipFile(destination) as z:
        names = z.namelist()
        assert set(names) == (previous - set(removed)) | set(added)
        assert len(names) == len(set(names))
        assert z.read(BANK_NAME) == (play/BANK_NAME).read_bytes()
    return len(names)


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


def publish_candidate(repo, out, prior):
    parent = repo/'releases'/OLD
    base = json.loads((parent/'checked.json').read_text())
    assert sha(prior.read_bytes()) == base['zip_sha256']
    assert sha((repo/'game.html').read_bytes()) == base['web_sha256']
    manifest = json.loads((repo/'latest.json').read_text())
    assert manifest['version'] == OLD and manifest['sha256'] == base['launcher_sha256']
    sandbox = out/'rebuild'
    sandbox.mkdir(parents=True, exist_ok=True)
    (sandbox/'base-release').symlink_to(parent, target_is_directory=True)
    (sandbox/'helpers').symlink_to(repo, target_is_directory=True)
    (sandbox/'web.html').symlink_to(repo/'game.html')
    for f in ('build.py','unpack.py','main19.js','spat-shared.js','angry19.js','test.cjs'):
        shutil.copyfile(HERE/f,sandbox/f)
    subprocess.run([sys.executable,'build.py'],cwd=sandbox,check=True)
    subprocess.run(['node','test.cjs'],cwd=sandbox,check=True)
    play = sandbox/'out'
    current = json.loads((play/'tested.json').read_text())
    expected = json.loads((HERE/'tested.json').read_text())
    # The wrapper and bank include compression, so verify the playable HTML as well.
    for key in ('web_sha256', 'launcher_expected_game_sha256'):
        assert current[key] == expected[key], key
    for f in ['web.html','compact-dev.html']:
        game=(play/f).read_bytes()
        assert b'spatPose19' in game and b'updateRoadSpat19();' in game and b'huff19' in game
        assert all(x not in game for x in [b'window.runScene19', b'window.spTest', b'initLessons92'])
        assert b'belowTown86.follow(' in game and b'Ranch frame interrupted:' in game and b'id="adventure-12683"' in game
        assert b'monster_biyori_guarded_save_v1' in game and b'ranch-icons-12682' in game
        assert all(x not in game for x in [b'window.testFreeze', b'window.miniTest', b'window.capturePreview', b'monster_biyori_mini_preview_save_v1', b'test-only single frame failure', b'EdoPass', b'edo/yokai'])
        assert all(k in game for k in [b'drawStandby89',b'let k=S.raid?15',b'validImportRows87',b'refreshRoster87',b'menu.scrollIntoView',VERSION.encode()]) and b'window.runQA' not in game and b'biyori.private' not in game
    folder = out/'releases'/VERSION
    folder.mkdir(parents=True, exist_ok=True)
    for source, name in [('web.html','game.html'),('game.html','launcher-game.html'),(BANK_NAME,BANK_NAME)]:
        shutil.copyfile(play/source, folder/name)
    shutil.copyfile(play/'web.html', out/'game.html')
    for name, note in NOTES.items():
        (folder/name).write_text(note)
    manifest.update(version=VERSION,html_url=manifest['html_url'].replace(OLD,VERSION),sha256=current['launcher_sha256'])
    dump(out/'latest.json', manifest)
    zpath = folder/f'monster-biyori-{VERSION}.zip'
    count = assemble_zip(prior, zpath, play)
    update_archive(repo, out, zpath.stat().st_size)
    subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
    report = dict(version=VERSION,web_sha256=current['web_sha256'],launcher_sha256=current['launcher_sha256'],
                  bank_sha256=current['bank_sha256'],launcher_expected_game_sha256=current['launcher_expected_game_sha256'],
                  launcher_bytes=current['launcher_bytes'],zip_name=zpath.name,zip_sha256=sha(zpath.read_bytes()),
                  zip_bytes=zpath.stat().st_size,zip_entries=count,full_zip_crc_passes=1)
    dump(folder/'checked.json', report)
    (folder/'SHA256SUMS').write_text(''.join(
        f'{report[key]}  {name}\n' for key,name in
        [('zip_sha256',zpath.name),('web_sha256','game.html'),('launcher_sha256','launcher-game.html'),('bank_sha256',BANK_NAME)]))
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    publish_candidate(*(Path(item).resolve() for item in sys.argv[1:]))

