# tools/ — scripts

Dev tooling lives here, never in served asset directories (duckgoesquack D-18:
a dev script in `assets/` got deployed).

Planned, in the order of HANDOFF §7:

| Script | Purpose |
|---|---|
| `extract_posts.py` | `inventory/posts.json` → per-post source files (format decided in a D-nn) + regenerate the derived inventory files |
| `fetch_images.py` | download the 125 image URLs → `assets/images/`, deduping `/sNNNN/` size variants; emit a URL→local rewrite map |
| `check.js` | Playwright verification harness adapted from `reference/duckgoesquack-site/tools/check.js` (pages × 1440/360 px × both reduced-motion settings) |
| `build-icons.py` | favicon/og-image from the final mark (`reference/duckgoesquack-site/tools/build-icons.py` pattern) |

Rules:
- Python work uses `~/.venvs/dgq/bin/python` (has PIL/numpy/scipy/vtracer/cairosvg).
- Anything here is excluded from the Pages deploy via `path_excludes` and the
  stage-by-exclusion build command — same as duckgoesquack.
- `node_modules/` stays git-ignored (duckgoesquack committed 900+ files by
  forgetting this; check `git ls-files | grep node_modules` after any `git add -A`).
