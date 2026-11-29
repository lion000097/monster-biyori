# ほしぞら展望台 3×3

本編1.26.14で採用した施設。新築時の建物IDは従来と同じ tower。旧セーブの4×4と3×3は建物ごとの敷地で区別する。

- [採用原画](approved.zip) 内の index.json に向き、足元の基準座標、敷地内外の入口マス、夜の発光と強化表示を記録した。
- [ゲーム内の4方向](review/hoshizora-3x3-four-directions.png)、[敷地・道幅の検査図](review/hoshizora-3x3-grid.png)、[4棟を置いた全景](review/hoshizora-3x3-town.png) は同一縮尺で撮影した。
- build.py と compact-tower.js が施設・道・既存敷地の動作を実装する。runtime に採用アトラスを収録。
- release.py が両方の公開用HTMLを作り、package.py が旧版のZIPに入っていた配布素材を引き継ぐ。check_release.py が最終ZIPとランチャーの配信情報を検査する。
- ランチャーに内蔵した既存の画像は可逆圧縮。33枚のネイティブ画像のパレット番号と、再圧縮した10枚の画像の全RGBAをブラウザで照合した。ゲームの描画時には従来のパレットを使う。
- 測定結果は reviewed.json、最終ZIPの検査値は releases/1.26.14/checked.json、配信後の確認は published.json に記録する。
