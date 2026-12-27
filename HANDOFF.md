# www.adfrad.com migration — handoff & decision record

**Read this before changing anything.** It is the project's memory: what exists,
why it was chosen, what was tried and rejected, and what to do next.
`AGENTS.md` in this directory is the protocol that keeps it current.

Working dir: `/scripts/www.adfrad.com/`
Remote: `https://github.com/adfrad/www.adfrad.com` (**exists, empty as of
2026-12-26**; local git initialised, first commit `3807675` local-only —
**not pushed**, see §7 step 1)
Model project: DuckGoesQuack — frozen reference copies in
`reference/duckgoesquack-brand/` and `reference/duckgoesquack-site/` (D-05);
live originals at `/scripts/duckgoesquack` and `/home/adam/sites/duckgoesquack`.

---

## 1. State of play

**Phase: 1 done — content extracted and scoped (D-11); wordmark re-opened
(D-12). Site build + wordmark iteration are next.** Nothing is blocked.

| | |
|---|---|
| Source site | Blogger blog `www.adfrad.com` — **74 posts** (2009-09-17 → 2019-07-09), 0 static pages, 53 labels |
| Source snapshot | `inventory/` — full Atom feed with HTML bodies, manifest, label counts, image URL list. Committed. |
| Raw scrape | `archive/pages/` — all 74 rendered post pages (Chrome UA, polite pacing, 0 failures) + `scrape.log` |
| Images | `assets-src/images/` — **67/70** downloaded (3 dead Google-Chart QRs, permanently gone upstream); `image-map.json` maps every URL → local file |
| Clean content | `content/posts/` — 74 posts as `{slug}.json` (front-matter + cleaned semantic HTML) + `{slug}.html`; `content/index.json` |
| Logo | **LOCKED (D-16 re-lock closes D-12)** — `WINNER/`: horizontal primary, vertical fan (D-13), A app mark (D-15); all transparent-ground. Path data frozen; fill-swap only. |
| URL scheme | **DECIDED (D-17)** — clean `/slug/` canonicals + root `_redirects` 301 map from Blogger `/YYYY/MM/slug.html` (74 lines, generated at build time). |
| Content scope | **DECIDED (D-11)** — all 74 posts migrate, each tagged with an `era` bucket (`2009-2012` / `2013-2016` / `2017-2019`); all 67 local screenshots kept. |
| Comments | Hidden from the blog → nothing to migrate |
| Target repo | `adfrad/www.adfrad.com` on GitHub — pushed (see §8 session 1) |
| Target host | Cloudflare Pages — **LIVE at https://dev.adfrad.com** (and `adfrad.pages.dev`); project `adfrad`, git-connected to `adfrad/www.adfrad.com`, build `python3 tools/build_site.py` → `dist`. `_headers` noindexes every hostname (correct for dev; **must be deleted at www cutover**). Blogger still serves `www` until cutover. |
| Site direction | **DECIDED (D-18)** — Terminal Editorial: IBM Plex Sans + JetBrains Mono (self-hosted), duckgoesquack palette adapted for light+dark; wordmark colour variants awaiting user pick. |
| Decisions made | D-01…D-18 (D-10 superseded by D-12; D-16 re-locks; D-13/D-15 approve vertical + A-mark) |
| Verification harness | none yet — adopt duckgoesquack's `tools/check.js` pattern when the site exists |

## 2. Locked constraints (inherited, do not re-litigate)

| Constraint | Source |
|---|---|
| The duckgoesquack decision-record protocol (this file + AGENTS.md) is how this project is run. | User instruction 2026-12-26 |
| `inventory/` is a faithful snapshot of the source; never edit it. Transformations write elsewhere. | D-02 |
| Secrets never in the repo; record *location* in this file, never the value. | house rule, matches duckgoesquack (Turnstile secret precedent) |
| Don't touch registrar DNS without explicit go-ahead; the live site stays up until cutover is verified. | user context |
| No legally load-bearing invention (company numbers, fake people, fake addresses). | duckgoesquack D-09 precedent |
| Self-host fonts and assets; no gratuitous third-party requests at runtime. | duckgoesquack D-03 precedent (UK GDPR reasoning) |

## 3. Decision log

Numbered so they can be cited. If you overturn one, add a new entry saying so —
do not delete the old one.

### D-01 · One repo, one workspace; docs live beside the site
`/scripts/www.adfrad.com` is (to become) the git clone of
`adfrad/www.adfrad.com`, and `HANDOFF.md`/`AGENTS.md`/`tools/`/`inventory/`
live at the repo root beside the future site files — exactly like
`/home/adam/sites/duckgoesquack`.

**Why:** one clone, one push, one Pages source; the proven duckgoesquack Pages
build stages *by exclusion* (their D-20), so internal dirs simply never deploy
without a hand-maintained list.
**Rejected:** separate workspace dir + separate site clone (two places to keep
in sync, and the brand/site split only made sense for duckgoesquack because the
image pipeline was GPU-heavy and huge).

### D-02 · Snapshot the source into the repo now, as committed data
The full Blogger Atom feeds (`posts`, `pages`) are committed under
`inventory/`, including every post's HTML body. Re-fetch commands are in
`inventory/README.md`.

**Why:** Blogger could vanish, get hacked, or the account could lapse; the feed
is the authoritative export and 464 KB is nothing in git. Every future session
works from the snapshot, not the network.
**Rejected:** fetching live each session (slow, flaky, and silently drifts);
Blogger's official XML export (also worth taking once — added to §7 as an
optional belt-and-braces step, but the JSON feed already contains all bodies).

### D-03 · Inventory method = Atom JSON feeds, not HTML scraping
`/feeds/posts/default?alt=json&max-results=150` returns all 74 posts with
content. `manifest.csv`, `labels.txt` and `image-urls.txt` are derived from it
by script (see `inventory/README.md` for the exact recipe).

**Why:** the feed gives structured metadata (dates, slugs, labels, author) that
scraping has to guess. Verified: feed entry count == `openSearch$totalResults`
== 74, so nothing was truncated.
**Rejected:** `wget --mirror` of the rendered site (loses metadata, keeps
Blogger chrome); third-party migration SaaS (accounts, cost, trust).

### D-04 · Scratch/keeper convention copied from duckgoesquack
`experiments/_*` = throwaway; `experiments/WINNER/` = chosen output with a
README; measurements from scratch work get recorded in §4 before deletion.

**Why:** proven across two duckgoesquack sessions — experimentation stays cheap
because dead ends are clearly marked, and the winner is always findable.
**Rejected:** a `drafts/` + `final/` split (less clear which is authoritative).

### D-05 · Frozen reference copies of both duckgoesquack projects, in-repo
`reference/duckgoesquack-brand/` (1.6 MB) and `reference/duckgoesquack-site/`
(390 KB) are snapshots taken 2026-12-26 from the live repos, so every proven
script, decision record and the Pages recipe travel with this workspace.

**Why:** a cold agent (or a machine without the originals mounted) gets the
full method in one clone; the site repo is 390 KB of pure reference. The brand
repo is 157 MB, so the copy keeps scripts + docs + `out/WINNER|mascot|hero`
and drops `.git`, `node_modules`, the `out/_*` dead ends (~110 MB, marked
removable by the brand HANDOFF itself) and the `out/A-*…I-*` draft-sweep PNGs
(~36 MB) — the method lives in the scripts and docs, not the PNGs.
**Rejected:** symlinks (network mount rejects them); a docs-only summary (loses
the runnable scripts); copying the brand repo whole (157 MB of dead weight in
every future clone).
**Rule:** reference copies are read-only; changes belong to the live originals,
then re-snapshot. Exclusions and reading guide: `reference/README.md`.

### D-06 · Polite page scrape as a supplement to the feed, not a replacement
`tools/scrape_posts.py` fetched all 74 rendered pages (74/74, 0 failures) with
a real desktop Chrome UA (no "headless"), full browser header set with
client-hints, referer chained like one browsing tab, jittered 2.5–7 s pauses
plus a longer "reading" pause every 8th request, one slow retry on error.
Raw HTML stored verbatim in `archive/pages/`; resume-safe.

**Why:** the feed already carries every body (D-02/D-03), but the rendered
pages are the ground truth for anything the feed normalises away, and the
script is reusable at cutover verification. **Rejected:** parallel fetching
(what a bot looks like), Playwright (overkill for static Blogger pages).
**Design rule inherited:** the old Blogger CSS/design is *discarded* — the
extractor keeps text and structure only.

### D-07 · Content format: cleaned semantic HTML fragments + JSON front-matter
`tools/extract_posts.py` → `content/posts/<slug>.json` (+ `.html` preview) and
`content/index.json`. Cleaning: drop script/noscript/iframe; unwrap
span/font/div (kills 2190 inline-style spans — the paste-from-web junk);
`<br>` runs → blank lines; `pre`/`code` verbatim; lightbox anchors wrapping an
img collapse to the img; `</img>` voided; img src rewritten to
`assets/images/<local>` **only when the file exists** (3 dead QRs keep their
original dead URLs — honest, not silently broken). Zero style attributes
survive (grep-verified 0 across all 74).

**Why:** lossless, zero-dependency, and the future site generator embeds
fragments directly. **Rejected:** markdown conversion (mangles code blocks,
adds a dependency, loses nothing gained).

### D-08 · Images deduped by upload-id, largest variant kept, map committed
`tools/fetch_images.py` groups `/img/b/<ns>/<UPLOAD-ID>/<sNNN>/name` URLs on
UPLOAD-ID+name, keeps the largest size, downloads to `assets-src/images/`,
and writes `image-map.json` (every original URL → local file). 67/70 saved;
the 3 failures are `chart.apis.google.com` QR codes — service dead for years,
nothing to do.

**Why:** the 125-URL inventory list counted src+href variants of the same
upload; after lightbox collapse only 70 distinct images are actually
referenced. **Gotcha found:** the upload-id is its own path segment — a regex
greedy for one segment groups every size separately (first run downloaded 70
"unique" images that were really ~55 + variants).

### D-09 · Logo: generated wordmark won; Qwen int8 is reliable for `adfrad`
The duckgoesquack rule "never generate text" was tested and found to be
word-specific: `adfrad` (6 lowercase letters) rendered **correctly in all 60
sweep images** on Qwen-Image 2.1 int8. Full playbook in
`experiments/adfrad-logo/brand-brief.md`; winner + audits in
`experiments/adfrad-logo/out/WINNER/README.md`.

Process: 6 concept routes × 3 variations × 2 palettes = 36 drafts @1152×640
(~10 s each), contact-sheeted and spell-checked by eye; routes A (grotesque
baseline) + B (mirror-bowls) took finals (24 renders @1328×768, 2 seeds).
Winner **Bv1** — geometric a↔d mirror, the brief's structural idea.
Vectorised by a purpose-built `vectorize_wordmark.py` (the duck `to_svg.py`
has its palette hardcoded): measure bg/ink from pixels → threshold + morph
smooth → 2-colour quantise → vtracer stacked → **drop ground path, merge all
subpaths into one `fill-rule="evenodd"` path** (counter blobs become real
holes) → viewBox from content bbox. Audits: IoU 0.912, legible at 24 px,
ground 96% alpha-0. Colour variants generated by fill-swap only
(`make_colour_variants.py` → `COLOURS.md` with measured contrast).
**Rejected:** route C terminal-cursor (renders as an "L" glyph), E stencil
(small-size risk), hand-building from an open font (kept as documented
fallback if regeneration ever fails).

### D-10 · The wordmark is LOCKED — user approved (2026-12-26)
User: *"adfrad-wordmark.svg is good, let's keep that".*
`experiments/adfrad-logo/out/WINNER/adfrad-wordmark.svg` is the identity mark
for the rebuilt site. Do not re-open route selection or re-trace/re-order its
path data; derive variants by fill-swap only (`make_colour_variants.py`).
Site design (palette, typography) now gets built around ink `#111112` on light
/ `#FFFFFF` on dark (measured in `WINNER/COLOURS.md`).

### D-11 · Content scope: migrate all 74 posts, era-tag them; keep every screenshot (2026-12-27)
User: *"go with your recommendations"* — so the §7.2 recommendation is
adopted. **All 74 posts migrate; nothing is curated away.** Each post's JSON
front-matter gains an `era` bucket derived from publish year — `2009-2012` (49
posts), `2013-2016` (10), `2017-2019` (15) — computed by `era_for()` in
`tools/extract_posts.py`. Verified after regeneration: the `era` field is the
only diff across all 74 posts (0 body changes). The site renders era as a
subtle vintage notice on old posts; dead tech (Exchange 2003, Advent Vega) stays
published as-is for backlink/SEO completeness.

**Screenshots: keep all — no new fetching needed.** 34/74 posts reference
images (70 refs, 67 local files per D-08). Judgment: these are sysadmin fix
posts where the screenshot *is* the content — error dialogs, config screens,
diagrams — dropping them would gut the posts. They are already downloaded and
src-rewired (D-07/D-08); the site build just copies `assets-src/images/` into
the deployed `assets/images/`. The 3 dead Google-Chart QRs keep their dead
upstream URLs per D-07 (honest, not silently broken).
**Rejected:** curation (a content decision for the user, not the pipeline;
migrating all is free once scripted); dropping era-dead posts or their images.

### D-12 · Wordmark UNLOCKED — supersedes D-10 (2026-12-27)
User wants to iterate on the wordmark further, so the D-10 lock is lifted.
Route selection and path data are open again; do not treat
`WINNER/adfrad-wordmark.svg` as final. It remains the current best mark and
the working asset (keep the directory; derive variants via
`make_colour_variants.py` in the meantime), and its ink `#111112` /
`#FFFFFF` palette stays the working palette until a new mark is approved.
Re-lock with a new `D-nn` only when the user explicitly approves a final.

### D-13 · Vertical fan variant approved — `fan5-lin`, transparent (2026-12-27)
Iteration round under D-12: user asked for the mark presented vertically (90°
CCW, A at bottom, D at top), **pivoting on the initial `a`**, fanned through
several rotations down to horizontal, each copy behind and more transparent.
10 variants generated in `experiments/_wordmark_stack/` (`gen_stack.py`, pure
vector work on evo-x3; rasterised on ubuai). User picked **`fan5-lin`**:
5 copies at 90/67.5/45/22.5/0° (sweep must LAND fully horizontal — user
clarification), opacities 1, .5, .33, .21, .13 front→back, A-pivot at
(231, 403) measured from the glyph's ink extent (x 144–318, y 324–483).
**Backgrounds transparent by requirement** (ink fill for light grounds, white
for dark). Winners promoted to
`experiments/adfrad-logo/out/WINNER/adfrad-wordmark-vertical--{ink,white}.svg`
with previews + transparent PNGs; WINNER README updated. The horizontal mark
remains the primary; this is the approved vertical treatment. Rejected: the
18°-step fans (tail floats at 18°, user read it as "bottom adfrad
invisible"), `fan5-rev` (back-more-opaque reads wrong), `stack5` (no rotation).

### D-14 · A-cluster app mark cropped from fan5-lin (2026-12-27)
User: *"I really like the way the initial a appears with the shading behind
it"* — cropped the vertical fan to a square around the A cluster: viewBox
`93.6 265.6 275.5 275.5` = union of the rotated `a`-glyph bbox across all
five layers (+20 pad), front `a` centred on the pivot, ghost `d` arcs kissing
the edges per the user's reference crop. Transparent background; ink + white
fills. Promoted to `WINNER/adfrad-mark-a--{ink,white}.svg` (generator
`gen_a_mark.py`); intended favicon/app-icon use. Rejected: wider crop
including ghost `d` bboxes (A shrinks, composition drifts), shifted framing
(A pushed off-centre).

### D-15 · A app mark corrected: only the `a` glyph, no ghost `d` (2026-12-27)
User: *"the mark-a-* files still have the parts of the d showing, I just want
the a showing"* — supersedes D-14's crop approach. The mark is now built from
the initial `a` glyph alone (WINNER path subpaths 2+6 = outer contour +
counter, identified by per-contour alpha-bbox rendering; note: measure
alpha, not luminance — transparent PNGs read as all-ink in L mode), fanned
5× like fan5-lin (90/67.5/45/22.5/0° about (231,403), opacity
1/.5/.33/.21/.13), square transparent viewBox centred on the cluster.
`WINNER/adfrad-mark-a--{ink,white}.svg` replaced; generator `gen_a_mark.py`
asserts subpath structure so a re-vectorised base can't pass silently.

### D-16 · Wordmark RE-LOCKED — D-12 iteration round closed (2026-12-27)
User approved the lock with all three marks settled: horizontal primary
(`adfrad-wordmark.svg`, route Bv1), vertical fan (`adfrad-wordmark-vertical--
{ink,white}.svg`, D-13), A app mark (`adfrad-mark-a--{ink,white}.svg`, D-15),
all in `WINNER/`, all transparent-ground. Path data is frozen: no route
re-selection, no re-tracing, no path edits — variants by fill-swap only
(`make_colour_variants.py`). Any future change requires a new superseding
D-nn with a reason. Working palette stays ink `#111112` / `#FFFFFF` until
site typography/palette decisions build on it.

### D-17 · URL scheme: clean `/slug/` canonicals + `_redirects` 301 map (2026-12-27)
User picked the recommendation. Posts live at `https://www.adfrad.com/<slug>/`
(Pages serves extensionless canonicals; their D-21 precedent). Every old
Blogger path `/YYYY/MM/slug.html` gets a 301 in a root `_redirects` file —
74 lines, scriptable from `content/index.json` (each entry carries the
original `url` + `slug`); generate at build time so it can never drift from
content. Static pages (when they exist) follow the same rule. Canonical tags
on every page = the clean URL. **Rejected:** reproducing Blogger paths as
canonicals (decade-old date-stamped URLs forever, against duckgoesquack
house style); no-redirect option (throws away a decade of inbound links).

### D-18 · Site direction: Terminal Editorial + duckgoesquack palette (2026-12-27)
ui-ux-pro-max skill searches (all DB matches, no fabrication): style
*Minimalism & Swiss Style*, pairing *Developer Mono* (IBM Plex Sans body +
JetBrains Mono code/meta), pattern *Scroll-Triggered Storytelling* rejected
as too gimmicky for a fixes archive. User picked **Terminal Editorial**.
Accent: user directed the **duckgoesquack palette** (duck yellow `#FFC61A`,
warm coral `#FF6B4A`, deep ink `#14161A`, elevated charcoal `#232731`, warm
cream `#F5F2EB`, sandstone `#9C9588` —
`reference/duckgoesquack-brand/modern_indie_dark_mode_palette.md`), adapted
for visibility on adfrad's light+dark modes; their rules carry over (never
cream-on-yellow; 60-30-10). Wordmark colour variants in every palette colour
+ a 5-colour-per-layer fan and A-mark generated for evaluation in
`experiments/_wordmark_stack/duck-{fan,a}--*.svg` (transparent; generator
`gen_duck_colours.py`); user picks before site tokens are frozen. Fonts
self-hosted (OFL), no third-party runtime requests.

## 4. Measured facts — do not re-derive these

All measured 2026-12-26 unless noted. Re-verify anything DNS/DNSSEC-looking
before acting on it; domains move.

### Source site (Blogger)

| Fact | Value | How obtained |
|---|---|---|
| Platform | Blogger (`x-generator: blogger`, `server: GSE`) | `curl -sI` + HTML head |
| Blog ID | `9083512373957744896` | feed `<id>`: `tag:blogger.com,1999:blog-9083512373957744896` |
| Posts | **74**, 2009-09-17 → 2019-07-09 | `openSearch$totalResults` on posts feed; entries returned = 74 |
| Static pages | **0** | `/feeds/pages/default?alt=json` → 0 entries |
| Labels | **53** (top: Exchange ×12, Windows2008 ×9, Cisco ×7, VMware/ESX ×6) | counted from feed categories → `inventory/labels.txt` |
| Comments | hidden — feed returns plaintext "Comments are hidden from the blog." | probe `/feeds/comments/default?alt=json` |
| Image refs in bodies | **125** URLs (incl. size-variant duplicates of the same upload, e.g. `s1600-h` + `s400`) | regex over `content:$t` → `inventory/image-urls.txt` |
| Post URL shape | `https://www.adfrad.com/YYYY/MM/<slug>.html` | manifest |
| Feed endpoints | `/feeds/posts/default?alt=json`, `/feeds/pages/default`, `/feeds/posts/default?alt=rss`, `/feeds/comments/default` | direct probes |

### DNS & hosting (as measured 2026-12-26)

| Name | Answer | Meaning |
|---|---|---|
| `adfrad.com` NS | `ns-cloud-c{1..4}.googledomains.com` | domain at **Google Domains** (now Squarespace Domains) |
| `adfrad.com` A | `198.49.23.144` → `server: Squarespace`, 301 → `http://www.adfrad.com` | apex is Squarespace **forwarding** to www |
| `www.adfrad.com` | CNAME → `ghs.google.com` → `142.251.29.121` | Blogger |
| `dev.adfrad.com` | CNAME → `adfrad.pages.dev` (added 2026-12-27, session 2j) | Pages dev host, noindex via `_headers`, GTS cert |

**Cutover implication (not yet a decision):** a Pages subdomain attach for `www`
is a plain CNAME change — doable at Google Domains without touching NS. The
apex needs CNAME flattening (Cloudflare DNS) or keeps the Squarespace forward.
duckgoesquack D-16/D-23 is the precedent: subdomain first, apex later, and
`_headers` cannot be scoped by hostname.

### Content pipeline (measured 2026-12-26, session 1)

| Fact | Value | How |
|---|---|---|
| Page scrape | 74/74 OK, 0 failures, ~8 min at 2.5–7 s jitter | `archive/scrape.log` |
| Images referenced by `<img src>` | **70** distinct uploads (67 downloadable + 3 dead QRs) | `assets-src/image-map.json` |
| Dead images | 3× `chart.apis.google.com` QR (posts: installing-recovery-image-clockworkmod, rooting-your-advent-vega-pov-mobii ×2) | fetch log |
| Style junk in raw feed bodies | 2190 `span`, 1604 `br`, 1252 `div`; 4 `script`/`iframe` embed tags | tag census over `content:$t` |
| Style attrs surviving extraction | **0** files with `style=`/`font-family`/`<script` | grep over `content/posts/*.html` |
| Logo sweep | 36 drafts + 24 finals, 0 render failures, 0 misspellings in 60 | `sweep_draft.log`, `sweep_final.log`, contact sheets |
| Winner vector | 1 path, even-odd, viewBox 104 213 1127 310, ink `#111112` | `WINNER/adfrad-wordmark.svg` |
| Winner IoU vs raster | 0.9118 | cairosvg render vs threshold mask |
| Winner contrast | ink-on-paper 18.06:1 · white-on-ink 18.42:1 | `WINNER/COLOURS.md` |

### Access & tooling (verified 2026-12-26)

| Tool | State |
|---|---|
| `gh` | authed as `adfrad`, scopes `repo,workflow,read:org,gist`; git credential helper wired |
| `cf` CLI | on PATH via nvm node 26; `cf whoami` → authenticated, `adam@adfrad.com`, OAuth token at `~/.config/cloudflare/config/default.json`. duckgoesquack note: **token expires same-day** — expect `cf login` each session. |
| Image pipeline | venv `~/.venvs/dgq/bin/python` (PIL, numpy, scipy, vtracer, cairosvg); ComfyUI `127.0.0.1:8188`; models in `/home/adam/ComfyUI-Shared/`. Working models: Z-Image Turbo (drafts ~10 s), Qwen-Image 2.1 int8 (finals, ≤1328 px). Details: `LEARNINGS.md` §1. |
| `cf` CLI | **On evo-x3 now** (2026-12-27): `cf@1.4.0` via `~/.npm-global/bin/cf`; OAuth token copied from ubuai to `~/.config/cloudflare/config/default.json` (mode 600) — `cf whoami` → tokenValid true. `wrangler` 4.177 also at `~/.npm-global/bin`. ubuai copy remains at `~/.nvm/versions/node/v26.8.1/bin/cf`. duckgoesquack note: **tokens can lapse** — if invalid, re-copy from ubuai or `cf login`. |
| Pages deploy recipe | duckgoesquack D-15/D-20/D-22 is the full working recipe: build cmd stages by exclusion; `path_includes: ["*"]` (**never `[]`** — that silently skips every git build); GitHub App must be installed+authorized. |

### Compute hosts (measured 2026-12-27) — do not confuse these

The agent runs on **evo-x3** (192.168.0.201). The image pipeline row above
(`~/.venvs/dgq`, ComfyUI `127.0.0.1:8188`, `/home/adam/ComfyUI-Shared/`)
lives on **ubuai** = `ubuai.adfrad.com` (192.168.0.200) — a different box.

| Fact | Evidence (2026-12-27) |
|---|---|
| `ssh ubuai.adfrad.com` works from evo-x3, key auth, no password | `hostname` → `ubuai`; `~/ComfyUI-Installs` present there |
| evo-x3 has **no** ComfyUI install and **no** `~/.venvs/dgq` | `ls` both → absent; local `:8188` not listening |
| Reach ComfyUI **by port** when it runs: `http://ubuai.adfrad.com:8188` | not listening at measurement time — ComfyUI is not auto-started (LEARNINGS §1); launch it on ubuai with the `start-comfyui.sh` launcher, listening on an interface reachable from evo-x3 (the documented `--listen 127.0.0.1` is only reachable on ubuai itself) |

So: run image-pipeline / GPU work **on ubuai over ssh** (rsync inputs over,
results back), or point tools at `http://ubuai.adfrad.com:8188` when ComfyUI
is up. A "ComfyUI is down" conclusion on evo-x3 means nothing until ubuai is
checked.

### Cloudflare Pages gotchas already paid for (from duckgoesquack, apply here)

- No `404.html` ⇒ every unmatched path returns the home page with **200**. (their D-17)
- Pages strips `.html` with a 308; canonicals must be extensionless. (their D-21)
- `path_includes: []` skips every git-triggered build. (their D-22)
- `cf pages source connect` demands source-config fields the API treats as
  optional; use `--body` raw JSON when the flag form refuses empties. (their session 4a)
- Connecting a source does not build retroactively; first deploy needs a push or
  `cf pages deployments create`. (their session 4a)

## 5. Verification protocol

**None yet.** When the site exists, adopt duckgoesquack's pattern: a
`tools/check.js` (Playwright) run against `python3 -m http.server`, covering
every page at 1440/360 px and **both `prefers-reduced-motion` settings**
(headless Chrome defaults to `reduce` and silently skips motion-dependent
behaviour — their §5 trap). Until then: any claim about the source or a deploy
gets a command in this file or in the session log.

## 6. Bugs found and fixed (so nobody reintroduces them)

| Bug | Cause | Fix |
|---|---|---|
| Pages build failed in 2.7 s after the 5col pass | `build_site.py` read `experiments/_wordmark_stack/duck-fan--5col.svg` — `experiments/_*/` is gitignored, so the file never existed on the runner | generator derives the fan from the committed WINNER path; rule: build inputs must be in the repo |
| `<password>`-style placeholders invisible on live posts | raw `<password>` in body text parsed by browsers as an unknown element | cmdify() escapes command blocks; placeholders now render |
| Copy button overlapped long command lines | absolute-positioned button over `overflow-x:auto` pre | `pre.cmd` gets `padding-right:4.5rem` + `white-space:pre-wrap` |
| Image dedupe silently did nothing (70 "unique" files, reuse count 1) | Blogger URL regex treated `/img/b/<ns>/` as the base; the upload-id is its own segment, so every size variant grouped alone | base now includes the upload-id segment (`fetch_images.py` BLOGGER_RE) |
| Vectorised wordmark rendered as a solid black rectangle | "largest path = ground" heuristic — a plain rect is a *short* path string; the letters are the long ones, so a letter got dropped and the ground got inked | ground identified as vtracer's stacked path 0 (assert fill == measured bg), then everything merged into one even-odd path |
| IoU audit reported 0.08 for a visually perfect SVG | cropped viewBox stretched over full-canvas mask — coordinate mismatch, not geometry error | compare in matching coordinates (crop mask to viewBox rect) |
| `vtracer.Config` attribute errors (`__dict__`, `bw` read-only) | this vtracer build exposes `cfg.convert_file(...)` and read-only `bw` | call `cfg.convert_file()`; no bw mode — use stacked + even-odd merge instead |
| Dead QR images rewritten to nonexistent local paths | image-map contained entries for failed downloads | extractor rewrites only when the local file exists |

## 7. Open work, in priority order

1. **~~Push~~ DONE session 1** — `main` tracks `origin/main`; verified
   2026-12-27 (`git status -sb`). This item was stale.
2. **~~Decide content scope~~ DONE session 2 → D-11** — all 74 posts migrate,
   era-tagged (`era` field live in `content/`); all screenshots kept (already
   local, no new fetching).
3. **~~Decide URL scheme~~ DONE session 2e → D-17** — clean `/slug/` +
   generated `_redirects` 301 map. Build step must emit `_redirects` from
   `content/index.json`.
4. **~~Build the extraction pipeline~~ DONE session 1** — `tools/extract_posts.py`
   + `tools/fetch_images.py` produce `content/` and `assets-src/`.
5. **Design & brand — wordmark LOCKED (D-16).** Open: page palette +
   typography for the site itself (working ink `#111112` on light /
   `#FFFFFF` on dark per `WINNER/COLOURS.md`).
6. **~~Create the Pages project~~ DONE session 2g** — project `adfrad` live on
   git builds (D-20/D-22 recipe followed: `path_includes ["*"]`, excludes for
   internal dirs). `_headers` noindex-until-cutover in place — **must be
   deleted at domain attach**.
7. **Domain cutover plan** (needs explicit user go-ahead): `www` CNAME
   `ghs.google.com` → `adfrad.pages.dev` at Google Domains; delete `_headers`
   (**otherwise the real site is noindexed**); apex decision deferred
   (duckgoesquack D-16). `dev.adfrad.com` is DONE (session 2j) and keeps the
   noindex — same pattern as duckgoesquack D-23. Verify redirects + 404 on
   the real domain after.
8. **Optional belt-and-braces:** also take Blogger's official export
   (Settings → "Export blog" → XML, needs browser login) and store alongside
   `inventory/` if obtainable.

## 8. Session log

**Append new entries at the top. Never rewrite an existing one.**

### 2026-12-27 — session 2j: dev.adfrad.com attached to Pages

- `cf pages domains create adfrad --name dev.adfrad.com`; user added CNAME
  `dev → adfrad.pages.dev` at Google Domains (no NS move needed for a
  subdomain — duckgoesquack precedent). Google Trust Services cert issued in
  ~3 min.
- Verified: home/post 200, Blogger-path 301, 404, valid cert
  (issuer GTS WE6), `x-robots-tag: noindex, nofollow` present — correct for
  the dev host; `_headers` must be deleted at www cutover.

### 2026-12-27 — session 2i: 5col accent pass, command boxes, image wrap

- Hero + 404 now use the **5-colour fan** with per-mode CSS vars
  (`--fan1..5`): light amber→ink ramp, dark duck-yellow→cream ramp — every
  layer visible on both grounds. Built from the frozen WINNER path inside
  `build_site.py` (self-contained).
- **Command boxes**: `cmdify()` groups command-looking text blocks
  (heuristic: known CLI verbs, `<placeholder>`s, prompts, long hex, leading
  space; real-tag whitelist protects markup) into `<pre class="cmd">` —
  mono, coral edge, copy button (`site.js`). 14 posts boxed; existing `<pre>`
  untouched. Side fix: escaping inside boxes reveals `<password>`-style
  placeholders browsers had been swallowing as fake tags since migration.
- **Images** float left with text wrap (`max-width:min(52%,460px)`),
  full-width block under 640 px.
- Pages build `fd99cc45` FAILED: generator read gitignored
  `experiments/_*` scratch files — runner only has the repo. Fixed by
  deriving the fan in-repo (`972415ef` success). Rule: build inputs must be
  committed.
- Verified live via Playwright (ubuai; had to `pkill -x chrome` — 26 leaked
  processes; run one mode per invocation): 5col hero both modes, cisco cmd
  boxes + copy, image wrap. Shots `v3-*.png`.

### 2026-12-27 — session 2h: graphical redesign — hero, panels, search

- Homepage: hero (big headline + vertical fan mark via currentColor inline),
  live search box, 74 article panels (date, title, 150-char excerpt, era +
  label chips, hover lift). 404 gets the fan; footer gets the A app mark.
- Search = build-time `assets/search.json` (74 entries, 87 KB, body text
  capped 1200 chars) + vanilla JS scorer (title 8 / label 5 / body 1).
  No third-party JS (GDPR rule holds).
- Brand colour: ink in light mode, duck yellow in dark (`--brand` token);
  coral for era chips + hover accents.
- Verified live via Playwright on ubuai (playwright-core + cached chromium,
  NODE_PATH trick, cjs): both modes screenshotted, search for "cisco"
  returned result panels on the live site. Shots:
  `experiments/_wordmark_stack/adfrad-{home,search}-{light,dark}.png`.

### 2026-12-27 — session 2g: site built, pushed, LIVE on Cloudflare Pages

- `tools/build_site.py` (stdlib, runs on Pages builder): 130 pages — 74 posts
  at `/<slug>/`, year-grouped index, 54 label pages, 404, `_redirects` (74
  301s), `_headers` (noindex until cutover), sitemap, robots, self-hosted
  variable fonts (`tools/fetch_fonts.py`, 105 KB), duck-palette tokens,
  currentColor inline wordmark. Local verify: all 200, 67/67 images.
- Pages project `adfrad` created from evo-x3 (cf CLI + copied OAuth token,
  §4). Source connect needed `owner_id 20367960` (from duckgoesquack project)
  and `repo_id` (gh on ubuai `~/.local/bin`); empty push dispatched the first
  build — deploy stage success in ~16 s.
- Live verify on adfrad.pages.dev: home/post/labels/sitemap/robots 200; 404
  correct; sampled 6 Blogger-path 301s all redirect to clean URLs; one
  transient 522 on first probe (not reproduced). `x-robots-tag: noindex` live.
- **Remaining: DNS cutover only — needs explicit user go-ahead.**

### 2026-12-27 — session 2f: installed ui-ux-pro-max skill; direction = Terminal Editorial

- Installed `@giljae/pi-ui-ux-pro-max` (pi-package port of the MIT
  ui-ux-pro-max-skill; reviewed tarball: data + py scripts only).
- Design-system + domain searches → user picked **Terminal Editorial**
  (IBM Plex Sans + JetBrains Mono) and duckgoesquack palette → D-18.
- Generated duck-palette variants of vertical fan AND A mark (6 single-colour
  + 1 five-colour-per-layer each, transparent), sheets composited on
  `#FAFAFA`/`#14161A`. Awaiting user colour pick.

### 2026-12-27 — session 2e: wordmark re-locked, URL scheme decided

- **D-16**: user approved formal re-lock (all three marks settled); D-12
  iteration round closed. Path data frozen, fill-swap only.
- **D-17**: user picked clean `/slug/` URLs + generated `_redirects` 301 map
  from the 74 Blogger paths.

### 2026-12-27 — session 2d: A app mark rebuilt from the `a` glyph alone → D-15

- D-14 crop left ghost `d` fragments in frame (user rejected). Rebuilt as
  five fanned copies of the extracted `a` glyph (subpaths 2+6 of the WINNER
  path, located via per-contour alpha-bbox render on ubuai).
- WINNER `adfrad-mark-a--{ink,white}.svg` + previews/PNGs replaced; README +
  D-15 recorded. Gotcha logged: RGBA→L conversion makes transparent px read
  as ink; measure the alpha channel.

### 2026-12-27 — session 2c: A-cluster app mark → D-14

- `gen_a_mark.py`: square crop of fan5-lin around the A cluster (measured
  glyph bboxes: a x144–318 y324–483, d x353–526 y255–484). Two framing
  attempts rejected (too-wide with ghost d bboxes; shifted off-centre) before
  matching the user's reference crop.
- Promoted `WINNER/adfrad-mark-a--{ink,white}.svg` + previews/PNGs; README +
  D-14 recorded.

### 2026-12-27 — session 2b: vertical fan wordmark iteration → D-13 winner

- `experiments/_wordmark_stack/gen_stack.py`: pure-vector fan/stack generator
  over the WINNER path (no GPU needed; rasterised on ubuai via cairosvg+PIL).
- 10 variants × light/dark presented; user picked `fan5-lin` after one
  correction: sweep must end on a **fully horizontal** copy (22.5° steps),
  original linear fade was fine all along.
- Winners promoted to `WINNER/adfrad-wordmark-vertical--{ink,white}.svg`,
  **transparent backgrounds** (verified: RGBA, 76% ground px alpha 0), plus
  composited previews and transparent PNGs. WINNER README updated (stale
  D-10 lock line fixed).

**Next:** user re-lock decision; §7.3 URL scheme; site build.

### 2026-12-27 — session 2: content scope locked, wordmark unlocked, host split documented

- **D-11** (user: "go with your recommendations"): migrate all 74 posts,
  era-tagged. `era_for()` added to `tools/extract_posts.py`; content
  regenerated; verified the `era` field is the only diff (0 body/meta changes
  beyond it). Screenshots: keep all — 34/74 posts reference images, already
  local (D-08); build copies `assets-src/images/` → deployed `assets/images/`.
- **D-12**: wordmark lock (D-10) lifted at user request — more iteration
  wanted. `WINNER/` stays as current best + working palette.
- §4 new subsection: agent host is **evo-x3** (192.168.0.201); image pipeline
  + ComfyUI live on **ubuai** (192.168.0.200), ssh key auth verified, ComfyUI
  reachable by port when running. §7.1 (push) found already done — struck.
- evo-x3 has no gh/https git creds but its ssh key auths to GitHub as `adfrad`
  → `origin` switched to `git@github.com:adfrad/www.adfrad.com.git`; repo-local
  git identity set (`adam <adam@adfrad.com>`, matching prior commits).

**Next session:** §7.3 URL scheme decision (needs user), wordmark iteration
(on ubuai), then site build.

### 2026-12-26 — session 1: content extracted, wordmark won (unattended run)

- Scrape: `tools/scrape_posts.py` — all 74 pages, Chrome UA, chained referer,
  jittered pauses, 0 failures → `archive/pages/` (D-06).
- Images: `tools/fetch_images.py` — 67/70 (3 dead Google-Chart QRs), dedupe
  bug found and fixed (bug table) → `assets-src/` (D-08).
- Content: `tools/extract_posts.py` — 74 clean posts + index, zero style junk
  (D-07). Old Blogger design discarded by instruction.
- Logo: full duckgoesquack-style sweep (36 drafts + 24 finals, all spelled
  right), winner Bv1 mirror-bowls vectorised to a single even-odd path with
  IoU 0.912 and 24 px legibility → `experiments/adfrad-logo/out/WINNER/` (D-09).
- ComfyUI was not running at session start; started via
  `/home/adam/ComfyUI-Installs/ComfyUI/start-comfyui.sh --listen 127.0.0.1
  --port 8188` (the launcher carries the ROCm idle-spin LD_PRELOAD fix —
  always use it).
- Pushed to GitHub (first push of this repo).
- User returned and **approved the wordmark** ("adfrad-wordmark.svg is good,
  let's keep that") → D-10; mark is locked.

**Next session:** §7 steps 2–3 (URL scheme decision), then site build —
template + index/post/label pages using `content/` + WINNER mark, then Pages
project per duckgoesquack recipe, then domain cutover plan.

### 2026-12-26 — session 0: workspace bootstrapped, source inventoried

No migration actions taken, per instruction. What happened:

- Read both duckgoesquack decision records in full; adopted their protocol
  (D-01, D-04) and imported their technical learnings into `LEARNINGS.md`.
- Established the source is a **Blogger blog** (not WordPress/Squarespace as
  the apex forward might suggest): 74 posts, 0 pages, 53 labels, comments
  hidden, 125 image refs. Full snapshot in `inventory/` (D-02, D-03).
- Verified all access paths for future sessions: `gh` (adfrad), `cf`
  (adam@adfrad.com), the empty target repo, the `~/.venvs/dgq` image venv.
- Wrote this file, `AGENTS.md`, `LEARNINGS.md`, `README.md`, and the
  `inventory/`, `experiments/`, `tools/` READMEs.
- Copied frozen reference snapshots of both duckgoesquack projects into
  `reference/` (D-05): brand scripts + WINNER assets + docs (1.6 MB, minus
  ~146 MB of scratch/sweep PNGs) and the whole Pages site minus `.git` and
  `node_modules` (390 KB). Reading guide in `reference/README.md`.
- Local git initialised (`main`, origin wired, `.gitignore` in place, first
  commit `3807675`, 140 files, `node_modules` verified absent); nothing
  pushed — pushing is §7 step 1 for the next session.

Next session: §7 steps 1–3 (git push, content scope, URL scheme — the last two
need the user in the loop).
