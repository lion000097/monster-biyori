# Pages archive maintenance

Keep the unversioned game and launcher manifest, the active launcher, and the current release plus five predecessors at existing URLs. This site's `_config.yml` excludes individual older versioned `game.html`, `launcher-game.html`, and canonical distribution ZIP files from the Pages build. These files are **not** deleted from Git. Notes, runtime JS, art, and unrelated ZIPs are unchanged. Do not replace exact paths with a wildcard.

- `archive.html` lists ZIP releases (GitHub Release assets or pinned Git raw files); where no ZIP existed, it lists the pinned version's original HTML and directory. 1.25.65 was a redirect to 1.25.64, not a separate playable version.
- `404.html` recognizes retired exact paths and shows the same download link. Retired direct URLs still return HTTP 404. Do not use this fallback as a launcher update URL.
- For a future rotation, pin the deployment tree; verify the official release asset or pinned Git download and any dependencies. Add the exact exclusions and the corresponding archive/fallback links together. Keep the current launcher target and all current dependencies. Preserve historical links that already point to immutable artifacts. Don't recreate distribution ZIPs just to archive them.
- Verify the published Pages deployment size plus the live game, manifest, launcher and official ZIP checksums. Also check the oldest retained URLs and representative retired URL fallbacks and downloads. Revert only archive changes on top of current main if the cutover breaks a current path. Never rewrite published history. Launcher size limits are separate from Pages size.

2026-11-30: archive rotation based on 1.26.24 (0c59ea0db9a06671f77984045b6820bff0417e2d), retaining 1.26.19 through 1.26.24. The old ZIP-only cutover had 96 exclusions. This adds 352 exact paths (206 browser game HTML, 111 launcher HTML, 35 distribution ZIP). Source inventory estimates 763 MB of Pages content before build/compression.
