#!/usr/bin/env bash
set -euo pipefail
export TZ=UTC
root="$(pwd)"
prev="$1"; expanded="$2"; dest="$3"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp "$prev" "$dest"
cp "$expanded" "$work/game.html"
mkdir -p "$work/releases/1.26.106"
for n in CHANGELOG.md PROGRESS.md TESTING.md; do
  cp "releases/1.26.106/$n" "$work/$n"
  cp "releases/1.26.106/$n" "$work/releases/1.26.106/$n"
done
cd "$work"
files=(game.html CHANGELOG.md PROGRESS.md TESTING.md releases/1.26.106/{CHANGELOG,PROGRESS,TESTING}.md)
chmod 644 "${files[@]}"
touch -d @1796519400 "${files[@]}"
zip -qd "$dest" game.html CHANGELOG.md PROGRESS.md TESTING.md
zip -q -X -9 "$dest" "${files[@]}"
unzip -tq "$dest"
unzip -p "$dest" game.html | cmp "$expanded" -
