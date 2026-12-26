# DuckGoesQuack — website

Static site for DuckGoesQuack, an independent content studio (UK/EU).

**This is a placeholder site.** The logo, colour palette and typography are final.
The copy, channel handles, follower counts, addresses and mailboxes are invented
for layout and are labelled as such on every page.

> **Working on this project?** Read [`HANDOFF.md`](HANDOFF.md) first — it is the
> project memory: locked constraints, the numbered decision log, measured
> contrast and geometry, and every bug already fixed. [`AGENTS.md`](AGENTS.md)
> is the protocol for keeping it up to date.

## Pages

| File | |
|---|---|
| `index.html` | Home. The mark is the hero image; nothing else stands in for it. |
| `what-we-do.html` | The three channels (TikTok, Instagram, YouTube) with links to each. |
| `who-we-are.html` | Company info: facts, values, how a film gets made. |
| `contact.html` | Email, studio address, hours, a form, and a short privacy note. |
| `404.html` | Not-found page. Cloudflare Pages serves it for unmatched paths; without it Pages answers every unknown URL with the home page at status 200. It is the one page that uses root-absolute URLs — see the comment in the file. |
| `sitemap.xml` | Four pages, on the canonical domain. `404.html` is excluded. |
| `robots.txt` | Allows everything, points at the sitemap. The only `noindex` on the site is `404.html`, set in its own `<head>`. |

## Run it

No build step, no dependencies, no server-side code.

```bash
python3 -m http.server 8080      # then open http://127.0.0.1:8080
```

Or just open `index.html` directly — every path is relative.

## Stack

Hand-written HTML and CSS. One stylesheet (`assets/site.css`), one small
progressive-enhancement script (`assets/site.js`). No framework, no bundler,
no CDN, no analytics, no cookies.

**Fonts are self-hosted** from `assets/fonts/` (Space Grotesk 400/500/700,
JetBrains Mono 400/500, latin subset, woff2). They are deliberately *not*
hot-linked from `fonts.googleapis.com`, which would send every visitor's IP
address to a third party on page load — an avoidable UK GDPR / GDPR exposure
for an EU-facing business.

## Palette

Locked. Source of truth: `modern_indie_dark_mode_palette.md` in the brand repo,
mirrored in `assets/marks/palette.css`.

| Token | Hex | Role | Contrast on ink |
|---|---|---|---|
| `--yellow` | `#FFC61A` | Primary CTA, focal points | 11.51:1 |
| `--coral` | `#FF6B4A` | Secondary accent, links | 6.43:1 |
| `--ink` | `#14161A` | Page canvas (60%) | — |
| `--surface` | `#232731` | Cards, nav (30%) | — |
| `--cream` | `#F5F2EB` | Primary text (30%) | 16.20:1 |
| `--sand` | `#9C9588` | Subtext, borders | 6.10:1 |

Two rules that are easy to break:

- **Never cream or white text on yellow.** Use `--ink` (11.51:1).
- **Never sandstone on yellow** — it measures 1.89:1. The stylesheet overrides
  `.eyebrow` and `.copy` inside `.tile--yellow` / `.tile--coral` for this reason.

No fifth colour, no gradients, no shadows, no 3D (brand rule inherited from the
mark's own spec).

## Mark variants

`assets/marks/` holds the variants this site uses plus two reference copies. All
are byte-identical copies from the brand repo — geometry is identical across
every variant by construction:

| File | Source in `/home/adam/scripts/duckgoesquack/` | Where used |
|---|---|---|
| `dgq-mark--border-white-head-yellow.svg` | `out/WINNER/colours/` | Header, footer, hero. On the dark page the mark's own ink border is only 1.05:1, so the white-border variant is mandatory. |
| `dgq-mark--border-black-head-yellow.svg` | `out/WINNER/colours/` | `favicon.svg` — legible on light and dark browser tabs. |
| `dgq-mark--mono-ink.svg` | `out/WINNER/colours/` | Source for `og-image.png` (ink duck on a yellow field). |
| `dgq-mark--mono-cream.svg` | `out/WINNER/colours/` | Footer watermark, at 4.5% opacity. |
| `e1-smug.svg` | `out/mascot/` | Mascot, on *Who we are*. |
| `dgq-mark.svg` | `out/WINNER/` | The locked master mark, kept for reference. Not referenced by any page. |
| `palette.css` | `out/WINNER/` | Generated token reference from the brand repo. The site's own tokens live in `site.css`. |

After editing the brand repo, re-copy and re-verify with:

```bash
B=/home/adam/scripts/duckgoesquack/out
for f in dgq-mark--border-black-head-yellow dgq-mark--border-white-head-yellow \
         dgq-mark--mono-cream dgq-mark--mono-ink; do
  cmp assets/marks/$f.svg $B/WINNER/colours/$f.svg && echo "ok $f"
done
cmp assets/marks/e1-smug.svg $B/mascot/e1-smug.svg && cmp assets/marks/dgq-mark.svg $B/WINNER/dgq-mark.svg
```

Regenerate the rasters with `tools/build-icons.py` (needs `cairosvg` + Pillow).

## Motion

All of it is opt-out via `prefers-reduced-motion`, and all of it is fail-safe —
the hidden states are gated behind a `.js` class that only exists if scripting
ran, so a blocked script can never leave the page blank.

| | |
|---|---|
| **The duck blinks** | Every 3–8s while the mark is on screen, and immediately if you click it. The eyelid is a plain `<div>` positioned by percentage over the `<img>` (`left: 42.969%` etc., measured off the rendered 1024 viewBox), so **the master SVG is never edited** and stays the single source of truth. It closes from `y=372` down, which is just under the brow, so it reads as a smug half-lidded blink rather than an eyepatch. |
| **Head tilt** | The mark tips -3° on hover/focus of its tile. |
| **Entrance choreography** | Above-fold items are `.enter` (wipe or rise) and fire once on load, staggered by `--d`. Below-fold items use the scroll reveal, which arms only what is off-screen. |
| **Marquee ticker** | Publishing schedule on Duck Yellow, paused on hover. Under reduced motion the animation stops and the band becomes horizontally scrollable so the content stays reachable. |
| **Scroll progress** | 3px yellow rule under the header, updated on `requestAnimationFrame`. |
| **Spec grid** | Hairline graph paper behind the page, as an inline SVG tile rather than `repeating-linear-gradient`, so the "no gradients" brand rule stays literally true. |

A note on what I tried and rejected: rotating or stretching the bill to make the
duck "quack" breaks the silhouette — the bill detaches from the head outline and
you get a visible gap. The blink was the only gesture that survived measurement.

## Editorial system

Section headings use `.sec-head` (coral index number, title, hairline rule),
hero tiles carry corner registration ticks (inverted to ink on accent tiles so
they don't vanish on yellow), and the footer holds the mark bleeding off the
corner at 4.5% opacity.

## Accessibility

Measured, not assumed:

- Every text pair clears WCAG 2.2 AA (4.5:1); most clear AAA.
- 3px solid yellow `:focus-visible` ring everywhere, inverted to ink on yellow
  tiles where a yellow ring would be invisible.
- All standalone interactive targets ≥ 44px tall; inline links rely on the
  documented WCAG 2.5.8 inline exemption.
- Skip link, one `h1` per page, `lang="en-GB"`, landmarks, `aria-current` on the
  active nav item, `alt` on every image.
- `prefers-reduced-motion` disables all motion, including the blink and the
  ticker, and makes the ticker scrollable instead of animated.
- No horizontal scroll at 360px.

The scroll reveal is fail-safe by construction: elements are visible by default
and JS *arms* only the ones below the fold, so a stalled observer or a blocked
script can never leave content invisible.

## The contact form

**No email address appears anywhere on the site.** That is deliberate: an address
on a public page gets harvested within hours, and every trick for hiding one from
a bot also hides it from a browser, so the bots win anyway. Instead the form posts
to `POST /api/contact`, a Pages Function in this repo, which verifies a Cloudflare
Turnstile challenge server-side before it will look at your message.

> **Currently inert, and it says so.** Cloudflare Email Service requires the domain
> to be on Cloudflare DNS, and `duckgoesquack.com` is not yet. The endpoint returns
> `503 not_configured` and the page tells visitors to use a channel instead, rather
> than quietly losing anything. Activation steps are in `HANDOFF.md` D-24.

Turnstile is the only third-party script on the site. It loads on first
interaction with the form, not on page load, so a visitor who never touches the
form makes no third-party request at all.

## Replacing the placeholders

Search for `Placeholder notice` — each page ends with one, and the invented
details carry HTML comments at the point of use.

## Verification

`tools/` holds the browser test harness (Playwright + system Chrome). It is
dev tooling, not part of the deployed site.

```bash
cd tools && npm install
python3 -m http.server 8099 &
BASE=http://127.0.0.1:8099 node check.js
```

Run it before every push. See [`tools/README.md`](tools/README.md) for what it
checks, the headless-Chrome reduced-motion trap, and the overflow and screenshot
helpers.

## Deploy
**Live at https://duckgoesquack.pages.dev and https://dev.duckgoesquack.com**,
served by Cloudflare Pages and connected to this GitHub repo. Pushing to `main`
deploys automatically; other branches get preview URLs. Documentation-only
commits (`*.md`, `tools/*`) are excluded from triggering builds.

> **`_headers` currently sends `X-Robots-Tag: noindex, nofollow` on every host.**
> That is deliberate while the site is in development — but `_headers` matches on
> path, not hostname, so it must be deleted in the same change that attaches
> `duckgoesquack.com`. See the file and `HANDOFF.md` D-23.

The Pages build config is deliberately odd for a build-less site:

| | |
|---|---|
| Build command | `mkdir -p dist && find . -maxdepth 1 -type f ! -name '*.md' ! -name '.gitignore' -exec cp {} dist/ \; && cp -r assets dist/` |
| Output directory | `dist` |
| Root directory | `.` |

The copy step exists so Pages publishes only what the site serves. Pointing the
output directory at `/` would also publish `HANDOFF.md`, `AGENTS.md` and
`tools/`. It stages **by exclusion** rather than a hand-written list, so a new
root-level `robots.txt` or `_headers` ships without anyone editing Pages config —
see `HANDOFF.md` D-20. Nothing is compiled.

To manage it from the CLI:

```bash
cf pages get duckgoesquack
cf pages deployments list --project-name duckgoesquack
cf pages deployments create --project-name duckgoesquack --branch main --commit-hash <sha>
```

**The custom domain is not attached yet.** `duckgoesquack.com` is registered but
parked on a Squarespace coming-soon page, with nameservers at Squarespace
Domains. Serving the apex from Pages needs those nameservers moved to
Cloudflare. See `HANDOFF.md` D-16.
