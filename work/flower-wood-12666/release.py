"""Build the approved terrain update and check the one distribution that will be served."""

import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {
    "CHANGELOG.md": f"""# もんすたー日和 {VERSION}　花ブロックと木床・地形の解放演出

- 「施設」→「装飾」に花咲く草ブロックの桃色・クリーム色・青紫（世界樹Lv1、各40G）と、丸く茂った葉に花が咲く花ブロック（Lv2、55G）が加わりました。どれも1×1で、いくつでも道の上に置けます。
- 「施設」→「地形」に明るい木床・深色の木床（Lv3）と、くすみ赤・青緑・はちみつ色の彩り木床（Lv5）が加わりました。各1マス100G。ドラッグ設置、通行、入口への接続、道消し、取り消しに対応しています。
- 地形メニューに絵の見本を追加しました。地形も世界樹の成長時に紹介され、すでに対象のレベルに達した牧場にはアップデート時にしろガオがお届けします。
""",
    "TESTING.md": f"""# {VERSION}　動作確認

ブラウザ版と軽量版で木床の同時解放、解放条件、料金、ドラッグ・タッチでの設置、花の連結、道と施設の接続、通行、道消しと取り消しを確認。{OLD} のセーブと旧確認版のセーブを読み込み、配置と既存の道路を引き継ぎました。

地形のカードを世界樹Lv3・Lv5の成長時とアップデートのお届け便で確認。既存施設・装飾と同じ一覧を順番に表示し、木床の絵がマップの木目・色と一致します。受け取り途中の再開、受け取り済みの重複防止、低レベルの牧場と新規牧場の初期状態を確認しました。
""",
    "PROGRESS.md": f"""# {VERSION}　公開記録

{OLD} を基準に花4種、木床5色、地形の画像見本と解放・追加時の演出を反映。旅人の道優先を含む。再生成用ソースは work/flower-wood-12666。配布ZIPの検査結果は checked.json と SHA256SUMS に記録しています。
""",
}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def package(repo, out, prior):
    base = json.loads((repo / "releases" / OLD / "checked.json").read_text())
    manifest = json.loads((repo / "latest.json").read_text())
    assert sha(prior.read_bytes()) == base["zip_sha256"]
    assert manifest["version"] == OLD and manifest["sha256"] == base["launcher_sha256"]
    play = out / "build"
    build(repo, play)
    actual = json.loads((play / "build.json").read_text())
    tested = json.loads((HERE / "tested.json").read_text())
    for key in ("web_sha256", "payload_sha256"):
        assert actual[key] == tested[key], key
    # build() also decodes the final compressed bank and compares every restored byte to the tested payload.
    folder = out / "releases" / VERSION
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(play / "game.html", out / "game.html")
    shutil.copyfile(play / "game.html", folder / "game.html")
    shutil.copyfile(play / "launcher/game.html", folder / "launcher-game.html")
    shutil.copyfile(play / "launcher" / BANK_NAME, folder / BANK_NAME)
    for name, content in NOTES.items():
        (folder / name).write_text(content)
    manifest.update(
        version=VERSION,
        html_url=manifest["html_url"].replace(OLD, VERSION),
        sha256=actual["launcher_sha256"],
    )
    write_json(out / "latest.json", manifest)
    archive = folder / f"monster-biyori-{VERSION}.zip"
    assemble = runpy.run_path(str(repo / "work/guest-road-12665/release.py"))[
        "assemble_zip"
    ]
    assemble.__globals__.update(
        NOTES=NOTES, OLD=OLD, VERSION=VERSION, BANK_NAME=BANK_NAME
    )
    count = assemble(prior, archive, play / "launcher")
    rotate = runpy.run_path(str(repo / "work/monster-cutouts-12654/package.py"))[
        "update_archive"
    ]
    rotate.__globals__.update(OLD=OLD, VERSION=VERSION)
    rotate(repo, out, archive.stat().st_size)
    subprocess.run(
        [sys.executable, str(repo / "tools/release_preflight.py"), "--root", str(out)],
        check=True,
    )
    report = dict(
        version=VERSION,
        web_sha256=actual["web_sha256"],
        launcher_sha256=actual["launcher_sha256"],
        bank_sha256=actual["bank_sha256"],
        launcher_expected_game_sha256=actual["payload_sha256"],
        launcher_bytes=actual["launcher_bytes"],
        zip_name=archive.name,
        zip_sha256=sha(archive.read_bytes()),
        zip_bytes=archive.stat().st_size,
        zip_entries=count,
        full_zip_crc_passes=1,
    )
    write_json(folder / "checked.json", report)
    (folder / "SHA256SUMS").write_text(
        "".join(
            f"{report[key]}  {name}\n"
            for key, name in [
                ("zip_sha256", archive.name),
                ("web_sha256", "game.html"),
                ("launcher_sha256", "launcher-game.html"),
                ("bank_sha256", BANK_NAME),
            ]
        )
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    package(*(Path(arg).resolve() for arg in sys.argv[1:]))
