"""Assemble the reviewed browser and launcher files, using the existing release format."""
import json
import runpy
import sys
from pathlib import Path

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {
    'CHANGELOG.md': f"""# もんすたー日和 {VERSION}　色違いの孵化とSSR型紙の発見

色違いの子が生まれると、牧場名の横に「たまごがかえった！」が現れます。タップすると卵のヒビに光が集まり、殻を割って仲間が飛び出します。仲間入りと図鑑登録は孵化した時点で完了しています。

「星詠みの砂時計」「氷晶の鈴」の型紙を初めて見つけると「レア発見！」に追加されます。封ろうが外れた巻物の上に、設計図と完成見本が浮かびます。型紙を見つけた時点で、クラフト工房での製作が解放されます。

どちらもカードを押すたびに1件ずつ再生します。街・生産・自動冒険は待機中も再生中も進み、途中で閉じたときは未再生分がセーブに残ります。
""",
    'TESTING.md': f"""# {VERSION}　確認結果

PCのChromiumとiPhone 12 Pro相当のWebKitで、クリック・タップ開始、待機中と再生中の街・生産・自動冒険、再起動後の残件を確認しました。色違いが同種を含めて3匹続いた場合と、通常の卵との同時孵化を確認しました。

お宝・型紙・素材・型紙の入手順、ボス勝利時の同時登録、SR型紙と再入手の扱い、型紙の入手時点で装備が未収集であることを確認しました。演出を見る前にも素材16個とキラキラ4個で氷晶の鈴を1個製作できました。
""",
    'PROGRESS.md': f"""# 本編 {VERSION}　色違いの孵化とSSR型紙

{OLD}を基準に両演出を追加しました。実装と確認済みハッシュは work/shiny-hatch-12675 にあります。色違いは個体ごとに hatchQueue に保存し、SSR型紙は既存の rareDiscoveryQueue にお宝・素材と一緒に保存します。

検査記録は releases/{VERSION}/checked.json と SHA256SUMS にあります。公開後は配布ZIPのSHA-256、ブラウザ版、ランチャー版の更新情報と追加データを照合します。
"""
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
