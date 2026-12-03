"""Assemble the reviewed browser and launcher files, using the existing release format."""
import json
import runpy
import sys
from pathlib import Path

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {
 'CHANGELOG.md': """# ユグルの初進化

初めてユグルが成体に進化すると「ユグルが進化した！」と表示されます。タップすると金と若葉色の光が集まり、幼体から成体へゆっくり姿が変わります。色違いにも対応しています。

進化と図鑑登録は確定時に完了します。街・生産・自動冒険は演出中も進み、未再生の演出はセーブに残ります。
""",
 'TESTING.md': """PCのChromiumとiPhone 12 Pro相当のWebKitで通常色と色違い、進化確定、保存失敗時の復元、再読み込み、裏での進行、2回目と進化済み旧セーブの非表示、型紙との共存を確認しました。""",
 'PROGRESS.md': """v1.26.75を基準に work/yuguru-evolution-12676 に実装。確認済みの値は tested.json、最終ZIPの記録は releases/1.26.76/checked.json と SHA256SUMS に保存。"""
}

if __name__ == '__main__':
    repo, destination, previous = (Path(item).resolve() for item in sys.argv[1:])
    folder = destination/'releases'/VERSION
    if (folder/'checked.json').is_file():
        receipt = json.loads((folder/'checked.json').read_text())
        if sha((folder/receipt['zip_name']).read_bytes()) == receipt['zip_sha256']:
            print('Verified candidate already exists:', receipt['zip_sha256'])
            sys.exit(0)
    package=runpy.run_path(str(repo/'work/tree-funds-12672/release.py'))['publish_candidate']
    package.__globals__.update(OLD=OLD,VERSION=VERSION,BANK_NAME=BANK_NAME,HERE=HERE,
                               NOTES=NOTES,build=build,sha=sha)
    package(repo,destination,previous)
