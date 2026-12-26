# Source & infrastructure facts (measured 2026-12-26)

## The old site (migration source)

| Fact | Value | Evidence |
|---|---|---|
| Platform | Blogger | HTML `<meta name="generator" content="blogger">`, `server: GSE` |
| Blog ID | `9083512373957744896` | Atom feed `<id>` |
| Content | 74 posts, 2009-09-17 → 2019-07-09, 0 pages, 53 labels, comments hidden | feeds (see `README.md`) |
| Post URL shape | `https://www.adfrad.com/YYYY/MM/<slug>.html` | e.g. `/2019/07/adding-time-tracking-time-estimates-to.html` |
| Theme | Blogger v2 default theme, `width=1100` viewport, ~83 KB per page | raw fetch |
| Canonical quirk | canonical points at `http://www.adfrad.com/` (http!) | HTML head |

## DNS / domain (as measured — re-verify before cutover)

| Record | Value | Meaning |
|---|---|---|
| `adfrad.com` NS | `ns-cloud-c{1..4}.googledomains.com` | domain at Google Domains (Squarespace Domains) |
| `adfrad.com` A | `198.49.23.144` | Squarespace **forwarding** — `server: Squarespace`, 301 → `http://www.adfrad.com` (http, not https!) |
| `www.adfrad.com` | CNAME `ghs.google.com` → `142.251.29.121` | Blogger |

Cutover notes:
- `www` → Pages is a plain CNAME swap at Google Domains; no NS change needed.
- Apex cannot CNAME from Google Domains; either keep the Squarespace 301
  forward (it already points at www, so it may keep working untouched — verify
  it doesn't hard-depend on Blogger) or move NS to Cloudflare for flattening.
  duckgoesquack D-16 precedent: defer the apex.

## Target infrastructure

| Item | State (2026-12-26) |
|---|---|
| GitHub repo | `adfrad/www.adfrad.com` exists, **empty** (no branches). `gh` authed as `adfrad` with `repo` scope; git credential helper = `gh auth git-credential`. |
| Cloudflare | `cf` CLI authenticated (`adam@adfrad.com`); Pages project **not yet created**. Token expires same-day (duckgoesquack note). |
| Precedent Pages project | `duckgoesquack` — working git-connected deploy with the exact config recorded in `reference/duckgoesquack-site/HANDOFF.md` D-15/D-20/D-22. |

## Image pipeline (for the new logo/brand work)

| Item | Value |
|---|---|
| GPU | AMD Radeon AI PRO R9700, 31 GB VRAM, ROCm |
| ComfyUI | `127.0.0.1:8188`, shared output `/home/adam/ComfyUI-Shared/output` |
| venv | `~/.venvs/dgq/bin/python` — PIL, numpy, scipy, vtracer, cairosvg |
| Models | Z-Image Turbo (drafts ~10 s @1024), Qwen-Image 2.1 int8 (finals ~30–50 s, ≤1328 px) |
| Scripts | snapshotted in `reference/duckgoesquack-brand/` — `queue_variations.py`, `to_svg.py`, `make_web_variations.py`, `check_line_weight.py` |
| Hard rules | `POST /free` before batches; sanity-check every render; never generate wordmark text |
