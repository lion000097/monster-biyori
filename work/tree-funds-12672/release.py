"""Package the approved World Tree progression and decoration funds."""
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {'CHANGELOG.md': '# もんすたー日和 1.26.72\u3000世界樹の成長と街の飾り付け資金\n\n街を飾りながら遊ぶと、4倍速で世界樹Lv30まで約40時間が目安です。世界樹の必要成長XPと毎日の牧場支援金を調整しました。\n\n開園時に飾り付け資金500Gが所持金に入り、以後は世界樹が育つたびに支給額が200Gずつ増えます。Lv5では1,300G、Lv30では6,300Gです。次回の金額は世界樹の「次のレベルで増えるもの」で確認できます。\n\n既存の牧場では、更新後の初回読み込み時に現在の世界樹Lvの分を1回受け取れます。\n', 'TESTING.md': '# 1.26.72\u3000確認結果\n\n4倍速で20分ごとに建築・強化した5回の世界樹Lv30到達は40時間〜40時間20分、中央値は40時間。資金・成長XP・キラキラ・土地開拓・自動冒険を含み、各回258個の装飾を設置しました。来客移動と勤務は簡略化しています。条件達成ごとに操作した3回の中央値は39時間40分です。\n\n新規の初期資金、既存セーブの一度だけの受け取りと再保存、成長費不足、保存失敗時の巻き戻し、Lv30での重複受領防止を確認しました。\n', 'PROGRESS.md': '# 世界樹Lv30と街の飾り付け\n\n基準は 1.26.71。承認された確認版の計算式をブラウザとランチャーに適用。差分と検証は work/tree-funds-12672 に保存。配布物のハッシュは同じリリースの checked.json と SHA256SUMS に記録します。\n'}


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
        stamp = 1796169600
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
    play = out/'build'
    build(parent, repo, play, False)
    current = json.loads((play/'build.json').read_text())
    expected = json.loads((HERE/'tested.json').read_text())
    # The wrapper and bank include compression, so verify the playable HTML as well.
    for key in ('web_sha256', 'payload_sha256', 'launcher_sha256', 'bank_sha256'):
        assert current[key] == expected[key], key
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
                  bank_sha256=current['bank_sha256'],launcher_expected_game_sha256=current['payload_sha256'],
                  launcher_bytes=current['launcher_bytes'],zip_name=zpath.name,zip_sha256=sha(zpath.read_bytes()),
                  zip_bytes=zpath.stat().st_size,zip_entries=count,full_zip_crc_passes=1)
    dump(folder/'checked.json', report)
    (folder/'SHA256SUMS').write_text(''.join(
        f'{report[key]}  {name}\n' for key,name in
        [('zip_sha256',zpath.name),('web_sha256','game.html'),('launcher_sha256','launcher-game.html'),('bank_sha256',BANK_NAME)]))
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    publish_candidate(*(Path(item).resolve() for item in sys.argv[1:]))
