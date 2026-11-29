# 本編1.26.11　宮殿の白いタイルと夜の街灯

| 項目 | 記録 |
| --- | --- |
| 対象バージョン | 公開済みの1.26.10を基にした1.26.11の確認用候補。 |
| 保存先 | 確認用ブランチ review/palace-white-tile-lamps の work/palace-roads-lights-12611。確認画像は palace-white-road.png と town-lamps-night.png。 |
| 完了事項 | まものの宮殿の入口左右にあった茶色の線を、中央の白い石と同じ材質に修正。建築の地形ツールに1マス100Gの「宮殿の白いタイル」を追加。どんぐりの道標灯と星あかり街灯にゲーム内18時〜翌6時の点灯を追加。 |
| 確認結果 | 4方向の宮殿と道2マスの接続、街灯2種の昼夜差分、設置済みの街灯18本を含む旧セーブ、マウス・タッチでの敷設と保存を確認。詳細は TESTING.md と validation.json。 |
| 残作業 | ユーザーの採用確認、正式版の公開と配信先での照合。 |
| 次の操作 | 採用後は公開中の版を確認。1.26.10から build.py、package.py の順で両版を再現し、release_preflight.py で確認して本編とランチャーを公開する。公開版が先に更新されていたら、その変更を保ったまま候補を適用し直す。 |

実行例（本編のルートを作業ディレクトリとし、出力先は別フォルダーにする）

```sh
python work/palace-roads-lights-12611/build.py . /tmp/mb12611-game
python work/palace-roads-lights-12611/package.py . /tmp/mb12611-game /tmp/mb12611-release
python tools/release_preflight.py --root /tmp/mb12611-release
```
