"""Assemble the reviewed browser and launcher files, using the existing release format."""
import json
import runpy
import sys
from pathlib import Path

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {'CHANGELOG.md':'おやつ屋台、旅人の休憩広場、旅商人の天幕、季節のかかし、収穫かご置き場、精霊の吊り鈴のドット絵を更新。既存の街にも反映されます。','TESTING.md':'4方向と状態差分56枚、出入り20経路、旧セーブ再読込を確認。','PROGRESS.md':'v1.26.77 から更新。work/town-six-12678 に描画差分を収録。'}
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
