"""Package the approved flowers with the established archive and preflight procedure."""
from pathlib import Path
import runpy
import sys

from build import OLD, VERSION

NOTES = {
    'CHANGELOG.md': f"""# もんすたー日和 {VERSION}　丸い花咲く花ブロックの白と青

「施設」→「装飾」に、丸い花咲く花ブロック（白）と丸い花咲く花ブロック（青）を追加しました。どちらも元の桃色と同じ世界樹Lv2・各55Gです。1×1マスで4方向に向けられ、道にもいくつでも並べられます。

すでに世界樹Lv2以上の街には、しろガオのお届け便で新しい2色を紹介します。これからLv2に育つ街では、世界樹の成長演出で紹介します。
""",
    'TESTING.md': f"""# {VERSION}　動作確認

ブラウザ版とランチャー版で、4方向の絵、設置マス、価格と設置数、道の上への設置、設置後のセーブと再読み込みを確認。{OLD}で保存した桃色の株と木床を引き継ぎ、白・青の解放と追加時のお届けを確認しました。
""",
    'PROGRESS.md': f"""# {VERSION}　公開記録

基準版は{OLD}。採用された2色の原寸透過PNGは work/round-flowers-12673/art に収録しています。各方向128×128ピクセル、並びは down・left・up・right。桃色と同じ描画幅64、足元の基準は原寸の (64,80) です。正式配布の記録は checked.json と SHA256SUMS にあります。
""",
}


if __name__ == '__main__':
    repo, out, prior = (Path(arg).resolve() for arg in sys.argv[1:])
    package = runpy.run_path(str(repo/'work/tree-funds-12672/release.py'))['publish_candidate']
    package.__globals__['NOTES'] = NOTES
    package(repo, out, prior)
