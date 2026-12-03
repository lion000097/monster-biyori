"""Package the approved main-game adventure scenes."""
import json
import os
import runpy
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
 'CHANGELOG.md': """# もんすたー日和 1.26.83　冒険の道中と全15ボスの登場

1-1から15-5まで、仲間たちがそれぞれの舞台を歩き、宝箱や敵と出会う様子を大きな画面で眺められるようになりました。全15ボスの登場時には冒険手帳が開きます。強攻撃ではボスごとに違う技の演出が入ります。

冒険中の「街に戻る」で牧場を見ながら戦闘を続けられます。「冒険を見る」で再び観戦できます。初回進行は1倍速、ボス周回では道中と登場演出を省きます。道中と戦闘は無音です。戦闘の計算、報酬、ドロップ率、セーブ形式は変えていません。
""",
 'TESTING.md': (HERE/'TESTING.md').read_text(),
 'PROGRESS.md': """# 本編 1.26.82 → 1.26.83

全75面の冒険演出を更新。実装・背景・テストは work/adventure-12683 に保存。配布物および検査結果は releases/1.26.83 の checked.json と SHA256SUMS を参照。配布ZIPのCRC全件検査は1回。公開後に同じZIPとブラウザ版、ランチャー版、画像データをSHA-256で照合する。
""",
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
    for f in ('build.py','unpack.py','battle.css','battle.js'):
        shutil.copyfile(HERE/f,sandbox/f)
    shutil.copytree(HERE/'art',sandbox/'art')
    subprocess.run([sys.executable,'build.py'],cwd=sandbox,check=True)
    play = sandbox/'out'
    current = json.loads((play/'tested.json').read_text())
    expected = json.loads((HERE/'tested.json').read_text())
    # The wrapper and bank include compression, so verify the playable HTML as well.
    for key in ('web_sha256', 'launcher_expected_game_sha256', 'launcher_sha256', 'bank_sha256'):
        assert current[key] == expected[key], key
    for f in ['web.html','compact-dev.html']:
        game=(play/f).read_bytes()
        assert b'id="adventure-12683"' in game and b'stageLens75?.openTurn' in game
        assert all(x not in game for x in [b'check83=', b'window.qa75', b'trial75', b'battle75_dev_', b'?trial=', b'QA_HOOK', b'window.manual75'])
        assert b'monster_biyori_guarded_save_v1' in game
        assert b'ranch-icons-12682' in game and b'.by82-monster' in game and b'@atlas@' not in game
        assert b'world-tree-ui-12681' in game and b'data-grove=palace' in game
        assert b'#mobileMenu12521 .tabs::after' in game
        assert b'world-tree-ui-12680' not in game
        assert all(x not in game for x in [b'EdoPass', b'edo/pass.js', b'edo/yokai', b'town-ui.html'])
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
    update_archive = runpy.run_path(str(repo/'work/monster-cutouts-12654/package.py'))['update_archive']
    update_archive.__globals__.update(OLD=OLD,VERSION=VERSION)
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
