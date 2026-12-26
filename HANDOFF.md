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

**Phase: 0 — workspace bootstrapped, source inventoried. No migration work done
yet, by design.** Nothing is blocked.

| | |
|---|---|
| Source site | Blogger blog `www.adfrad.com` — **74 posts** (2009-09-17 → 2019-07-09), 0 static pages, 53 labels |
| Source snapshot | `inventory/` — full Atom feed with HTML bodies, manifest, label counts, image URL list. Committed. |
| Comments | Hidden from the blog (`/feeds/comments/default` returns "Comments are hidden from the blog.") → nothing to migrate |
| Target repo | `adfrad/www.adfrad.com` on GitHub — created, empty, no branch. Local clone committed (`3807675`, 140 files), **push pending** |
| Target host | Cloudflare Pages — **project not created yet** |
| Decisions made | D-01…D-04 (this workspace, protocol, inventory method, snapshot scope) |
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

**Cutover implication (not yet a decision):** a Pages subdomain attach for `www`
is a plain CNAME change — doable at Google Domains without touching NS. The
apex needs CNAME flattening (Cloudflare DNS) or keeps the Squarespace forward.
duckgoesquack D-16/D-23 is the precedent: subdomain first, apex later, and
`_headers` cannot be scoped by hostname.

### Access & tooling (verified 2026-12-26)

| Tool | State |
|---|---|
| `gh` | authed as `adfrad`, scopes `repo,workflow,read:org,gist`; git credential helper wired |
| `cf` CLI | on PATH via nvm node 26; `cf whoami` → authenticated, `adam@adfrad.com`, OAuth token at `~/.config/cloudflare/config/default.json`. duckgoesquack note: **token expires same-day** — expect `cf login` each session. |
| Image pipeline | venv `~/.venvs/dgq/bin/python` (PIL, numpy, scipy, vtracer, cairosvg); ComfyUI `127.0.0.1:8188`; models in `/home/adam/ComfyUI-Shared/`. Working models: Z-Image Turbo (drafts ~10 s), Qwen-Image 2.1 int8 (finals, ≤1328 px). Details: `LEARNINGS.md` §1. |
| Pages deploy recipe | duckgoesquack D-15/D-20/D-22 is the full working recipe: build cmd stages by exclusion; `path_includes: ["*"]` (**never `[]`** — that silently skips every git build); GitHub App must be installed+authorized. |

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
| *(none yet in this project — see duckgoesquack's two HANDOFFs for the inherited list, summarised in §4 and LEARNINGS.md)* | | |

## 7. Open work, in priority order

1. **Push.** Local git is initialised (`main`, remote `origin` =
   `https://github.com/adfrad/www.adfrad.com.git`, first commit `3807675`
   with `.gitignore` in place). Deliberately left unpushed on 2026-12-26: the
   instruction was "take no actions" beyond writing the workspace. Next
   session: `git push -u origin main`.
2. **Decide content scope.** 74 posts, 2009–2019 sysadmin fixes. Many are
   objectively dead (Exchange 2003, Advent Vega, Windows 7). Options: migrate
   all (backlink/SEO completeness, cheap once scripted) vs migrate all but mark
   era vs curate. Recommendation: migrate all — curation is a content decision
   for the user, structure first. Needs a D-nn once agreed.
3. **Decide URL scheme.** Blogger URLs are `/YYYY/MM/slug.html`. Options:
   (a) reproduce that path on Pages so old links survive unchanged;
   (b) clean URLs (`/slug/`) + `_redirects` 301 map from the old paths
   (Pages supports `_redirects`; the map is 74 lines, scriptable from
   `manifest.csv`). Recommendation: (b) — duckgoesquack precedent is
   extensionless canonicals, and a 301 map is the professional move for a
   domain with a decade of inbound links. Needs a D-nn.
4. **Build the extraction pipeline** in `tools/`: feed JSON → per-post source
   files (HTML or markdown front-matter — decide, D-nn) + download the 125
   images into `assets/images/` with a URL→local rewrite map. Dedupe
   size-variant URLs (same upload, different `/sNNNN/` prefix).
5. **Design & brand.** New identity for adfrad.com using the duckgoesquack
   pipeline (draft sweep with Z-Image, finals with Qwen int8, `to_svg.py`
   raster→SVG, `check_line_weight.py` audit) in `experiments/`. The site's
   visual direction (dev-blog, personal, IT-pro) is a user conversation —
   ask before generating 70 images.
6. **Create the Pages project** following duckgoesquack D-15/D-20/D-22 exactly
   (stage-by-exclusion build cmd, `path_includes: ["*"]`, `path_excludes`
   covering `inventory/*`, `experiments/*`, `tools/*`, `*.md`). Include
   `404.html` from day one.
7. **Domain cutover plan** (separate, reversible, needs user go-ahead):
   `www` CNAME `ghs.google.com` → `<project>.pages.dev` at Google Domains;
   apex decision (keep Squarespace forward vs move NS to Cloudflare) deferred
   like duckgoesquack D-16. Remember: `_headers` applies to every hostname.
8. **Optional belt-and-braces:** also take Blogger's official export
   (Settings → "Export blog" → XML, needs browser login) and store alongside
   `inventory/` if obtainable.

## 8. Session log

**Append new entries at the top. Never rewrite an existing one.**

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
