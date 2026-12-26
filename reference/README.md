# reference/ — frozen snapshots of the DuckGoesQuack projects

Copied 2026-12-26 from the two live duckgoesquack repos so a cold agent in this
workspace can learn the proven methods without leaving the directory.
**These are read-only reference material — the live originals are authoritative:**

| Snapshot | Live original | Remote |
|---|---|---|
| `duckgoesquack-brand/` | `/scripts/duckgoesquack/` | `github.com/adfrad/duckgoesquack` (assets live outside git there) |
| `duckgoesquack-site/` | `/home/adam/sites/duckgoesquack/` | `github.com/adfrad/duckgoesquack` (branch `main`) |

If a lesson here matters, cite the snapshot; if you need to *change*
duckgoesquack, work in the live original and re-snapshot.

## What was excluded (and why)

- `.git/`, `node_modules/`, `__pycache__/`, `*.log`, `.venv` stub — noise.
- Brand `out/_*` (~110 MB) — the brand `HANDOFF.md` itself marks these as dead
  ends (draft sweeps, rejected mascot renders, comparison sheets).
- Brand `out/A-* … out/I-*` (~36 MB) — the 72-image draft sweep PNGs. The
  *method* is fully captured by the scripts + `HANDOFF.md` + `LEARNINGS.md`;
  the raw PNGs are historical evidence, not reference material. The originals
  remain at `/scripts/duckgoesquack/out/` if ever needed.

## What to actually read here

From `duckgoesquack-brand/`:

| File | Why it matters here |
|---|---|
| `queue_variations.py` | ComfyUI batch queue: Z-Image Turbo + Qwen int8 graphs, `sanity()` noise check, `POST /free` discipline. Copy for the adfrad.com logo sweep. |
| `to_svg.py` | raster→brand-quantised SVG (the vtracer pipeline with all traps fixed). |
| `make_web_variations.py` | colour variants with byte-identical geometry + contrast audit. |
| `check_line_weight.py` | line-weight evenness audit. |
| `make_hero.py`, `make_mascot_svg.py` | composing SVG sets programmatically; the "build from the mark's paths, don't re-generate" pattern. |
| `HANDOFF.md`, `LEARNINGS.md`, `AGENTS.md` | the decision-record style this project copies, plus the full gotcha list (also distilled into `../LEARNINGS.md`). |
| `out/WINNER/` | the finished mark + 25 colour variants + `contrast.txt` — the quality bar for anything generated here. |
| `brand-prompts.md`, `modern_indie_dark_mode_palette.md` | prompt-kit and palette-reasoning examples. |

From `duckgoesquack-site/`:

| File | Why it matters here |
|---|---|
| `HANDOFF.md` §3 D-15, D-20, D-21, D-22, D-23 | the complete, verified Cloudflare Pages recipe: build cmd, staging by exclusion, `path_includes: ["*"]`, canonicals, `_headers` hostname trap. |
| `tools/check.js`, `tools/README.md` | the Playwright verification harness pattern (pages × viewports × reduced-motion) to adapt for this site. |
| `tools/build-icons.py` | favicon/og-image generation from the mark. |
| `404.html`, `robots.txt`, `sitemap.xml`, `_headers` | the exact shape of root files a Pages static site needs. |
| `assets/fonts/` | example of self-hosted subset woff2 (GDPR reasoning, D-03). |
| `functions/api/contact.js` | Pages Function + Turnstile pattern, if adfrad.com ever wants a contact route. |
