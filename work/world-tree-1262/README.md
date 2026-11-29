# 世界樹の本編配布　1.26.2

`art/` は作者が確認したPNG原画39点です。木の8段階×4方向の差分、Lv.30正面の昼夜、庭と照り返しの各層を収録しています。`renderer.js` には各絵の位置、Lv.15・20・30の光、小鳥の水鉢の位置があります。

ブラウザ版は原画を内蔵します。ランチャーでは原寸素材を `world-tree-1.26.2.js` として配布し、取得したデータを端末に保存します。ZIPからの起動では同梱ファイルを読み込みます。更新HTMLだけを初めてオフラインで開いたときのために、全8段階・4方向のWebPも内蔵しています。各画像は元のピクセル寸法で、入口や根・枝の位置も同じです。

`compact/other-facilities.webp` は、1.26.1の施設シートから差し替え対象だった世界樹の3行を外したものです。ほかの施設の全RGBAは一致します。`compact/lossless-*.webp` に収録した既存画像もRGBAは元のPNGと一致します。

本編1.26.1のコードと公式ZIPから、次の手順で配布用ファイルを生成します。Node.js、terser 5.46.1、Python、zstdを使用します。

```sh
python3 work/world-tree-1262/build.py . /path/to/monster-biyori-1.26.1.zip /tmp/world-tree-release
python3 tools/release_preflight.py --root /tmp/world-tree-release
```
