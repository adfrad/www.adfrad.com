# www.adfrad.com — migration to Cloudflare Pages

Migrating **www.adfrad.com** (currently a Blogger blog, 74 posts, 2009–2019)
onto a new **Cloudflare Pages** site, backed by this repo:
`https://github.com/adfrad/www.adfrad.com` (empty as of 2026-12-26).

This is a long-running, multi-session project. The memory lives in three files:

| File | What it is |
|---|---|
| [`HANDOFF.md`](HANDOFF.md) | **Read first.** State of play, numbered decision log, measured facts, bugs found, open work, session log. |
| [`AGENTS.md`](AGENTS.md) | The protocol that keeps `HANDOFF.md` true. |
| [`LEARNINGS.md`](LEARNINGS.md) | Technical gotchas — imported from the duckgoesquack project plus anything learned here. |

## Directory layout

```
/scripts/www.adfrad.com/
├── README.md          this file
├── AGENTS.md          agent protocol (update rules, hard rules)
├── HANDOFF.md         project memory / decision record
├── LEARNINGS.md       technical gotchas (imported + local)
├── inventory/         snapshot of the Blogger source (committed data)
│   ├── posts.json       full Atom feed: all 74 posts incl. HTML bodies
│   ├── pages.json       static-pages feed (empty — blog has no pages)
│   ├── manifest.csv     one row per post: date, slug, title, labels, url
│   ├── labels.txt       53 labels with post counts
│   ├── image-urls.txt   125 image URLs referenced by post bodies
│   └── source-facts.md  DNS / hosting / access facts about the source
├── archive/pages/     raw scraped HTML of all 74 posts (polite scrape)
├── assets-src/        downloaded post images + image-map.json (URL→local)
├── content/           CLEAN CONTENT: posts/<slug>.{json,html} + index.json
├── reference/         frozen copies of the two duckgoesquack projects (D-05)
│   ├── duckgoesquack-brand/  image pipeline scripts + WINNER assets + docs
│   └── duckgoesquack-site/   Pages site: recipe docs + check.js harness
├── experiments/
│   └── adfrad-logo/   wordmark pipeline: brief, queue, vectoriser,
│       └── out/WINNER/ ⭐ THE MARK — adfrad-wordmark.svg + colour set
├── tools/             scrape_posts.py · fetch_images.py · extract_posts.py
└── (site files)       location TBD — see HANDOFF.md §7 open work
```

## Why this shape

It is the structure that worked on the DuckGoesQuack project
(`/scripts/duckgoesquack` for brand assets, `/home/adam/sites/duckgoesquack`
for the site): a numbered decision log, a measured-facts section so numbers are
never re-derived differently, a bug table so fixed bugs stay fixed, and a
scratch convention (`_*` dirs are dead ends, `WINNER/` is the deliverable) so
experimentation is cheap and disposable.

## Access (verified 2026-12-26)

| Thing | State |
|---|---|
| GitHub | `gh` authed as `adfrad`; git credential helper wired (`gh auth git-credential`). Target repo `adfrad/www.adfrad.com` **exists and is empty**. |
| Cloudflare | `cf` CLI installed (`~/.nvm/.../bin/cf`), OAuth token valid, account `adam@adfrad.com`. Token file `~/.config/cloudflare/config/default.json` — **expires same-day; expect to re-login each session.** |
| Image generation | ComfyUI at `127.0.0.1:8188` (AMD R9700, ROCm); venv `~/.venvs/dgq` with PIL/numpy/scipy/vtracer/cairosvg. Pipeline scripts snapshotted in `reference/duckgoesquack-brand/`. See `LEARNINGS.md`. |
