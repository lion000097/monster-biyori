"""Assemble the reviewed browser and launcher files, using the existing release format."""
import json
import runpy
import sys
from pathlib import Path

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {
    'CHANGELOG.md': f"""# もんすたー日和 {VERSION}　レア発見！

SSR・URのお宝や素材を初めて手に入れると、牧場名の横に「レア発見！」のカードが現れます。発見が続いたときは件数をまとめて表示します。タップまたはクリックするたびに、発見順に1件ずつ開きます。

画面の四辺から宝箱の留め金へ光が吸い込まれ、一拍おいて丸いふたが勢いよく開きます。SSRは金色の光、URはお宝が姿を見せる前に星座を描く光で彩ります。レア素材は図鑑の絵がふわっと浮かびます。

品物は発見時に所持品に入ります。カードを開いている間も街・生産・自動冒険は進みます。ボス登場と世界樹の成長が優先され、見終わる前にゲームを閉じた場合は、次に開いたときにカードから見られます。
""",
    'TESTING.md': f"""# {VERSION}　確認結果

PCのクリックと、iPhone 12 Pro相当の画面のタッチ操作を確認。WebKitとChromiumで、待機中・再生中の街の時計、素材牧場の生産、自動冒険の進行を確かめました。配布用のブラウザ版HTMLとランチャー用HTMLも外部通信を遮断して起動し、3件のカードから実物のお宝を開いて残り2件が保存されました。

{OLD}のセーブで発見済み・在庫ゼロの品を再入手しても新しいカードは出ません。初入手の連続、同じ番号のお宝と素材、通常ボス・レイドボス・世界樹演出との競合、再生途中の再読み込みと再保存を確認しました。
""",
    'PROGRESS.md': f"""# {VERSION}　レアお宝・素材の発見演出

基準は本編 {OLD}。実装・再現用の差分は work/rare-discovery-12674 にあります。通常のお宝とボス専用のお宝は図鑑の原画、素材は素材図鑑の原画、開閉する宝箱は冒険の原画を使います。発見待ちのリストは牧場のセーブに保存します。

同版の checked.json と SHA256SUMS がブラウザ・ランチャー・配布ZIPの照合値です。公開時は検査済みのZIPをそのまま使い、ダウンロード後のSHA-256と、配信先のブラウザ版とランチャー版それぞれのバージョンを照合します。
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
