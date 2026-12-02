"""Package the approved facility and plot progress update."""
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

NOTES = {
 'CHANGELOG.md': f'''# もんすたー日和 {VERSION}　施設の配置・開拓・世界樹の表示を更新

- 「施設」の「施設の役割」を押して、絞り込みのボタンを開閉できます。閉じている間も選択中の役割が表示され、一覧の絞り込みはそのままです。
- スクロール時の固定表示はそのまま。施設の性能・建設条件・セーブ形式は変更していません。
- 区画の必要世界樹Lvが4以上の場合は、冒険ボスのクリアも条件に加わります。Lv4〜7は1-5、Lv8〜11は3-5、Lv12〜15は5-5、Lv16〜18は7-5、Lv19〜20は10-5。Lv1〜3相当の開拓と、既に解放済みの敷地は変更なし。
- 建物や陸の装飾は道・タイルの上にも設置・移動できます。足元の道は残り、建物を移動するとまた通れます。施設の入口や橋の接続をふさぐ配置、水上の専用品は従来どおり制限します。
- 世界樹の「あと何が足りない？」を成長XP・費用と施設に分け、必要な施設のレベルと軒数、建設・強化の内訳を表示。実際の成長条件と費用はそのまま。
''',
 'TESTING.md': f'''# {VERSION}　動作確認
ブラウザとオフラインランチャーのPC表示・iPhone 12 Pro相当の表示で、絞り込み、折りたたみ、タブ切り替え、地形メニューを確認。PCはキーボード操作も確認。区画30か所のクリア前後・世界樹レベル・隣接・資金条件をWebと展開済みランチャーで確認。マップのタップからの案内・開拓、既存セーブの開拓済み区画の維持も確認。世界樹はサイドバー・経営・マップで不足、達成、上限、施設への移動を確認。164種類×4方向の配置判定、木床の保存と移動後の再通行、橋・池・入口の制限を確認。実機Safariは未確認。
''',
 'PROGRESS.md': f'''# {VERSION}　公開記録
{OLD} に対して「施設の役割」の折りたたみと、開拓の冒険条件を追加し、世界樹の成長条件表示を整理し、建物・陸の装飾の道上配置を統一。再生成は work/integration-12671。公開後はブラウザとランチャーの反映、公開ZIPの一致を確認。
''',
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
