# DuckGoesQuack website — handoff & decision record

**Read this before changing anything.** It is the project's memory: what exists,
why it was chosen, what was tried and rejected, and how to prove the site still
works. `AGENTS.md` in this directory is the protocol that keeps it current.

Working dir: `/home/adam/sites/duckgoesquack/`
Remote: `https://github.com/adfrad/duckgoesquack` (branch `main`)
Brand asset source: `/home/adam/scripts/duckgoesquack/out/WINNER/` (see that
repo's own `HANDOFF.md` for the mark's history — it predates this site.)

---

## 1. State of play

**Nothing is blocked. The site is complete as a placeholder and shipped to
`main`.**

| | |
|---|---|
| Pages | 5 — `index`, `what-we-do`, `who-we-are`, `contact`, plus `404.html` |
| Stack | Hand-written HTML + CSS. No build step, no framework, no runtime deps. |
| Size | 300 KB tracked, of which 92 KB is self-hosted woff2 |
| Verification | `tools/check.js` — 20 combinations, all passing at last run |
| Live | **https://dev.duckgoesquack.com** (noindex, see D-23) and **https://duckgoesquack.pages.dev** — Cloudflare Pages, git-connected to `main` |
| Auto-deploy | **Working.** Pushes to `main` build to production; other branches get previews. Docs-only commits are skipped by design. |
| Tracked files | 34 (dev tooling is tracked, `node_modules/` is not) |
| Deployed | 22 files — `*.html` + `assets/` only |

**Everything factual in the copy is invented.** Handles, follower counts,
addresses, mailboxes, founding year, headcount. Each page says so in a visible
"Placeholder notice" band. That is deliberate — see D-09.

---

## 2. Locked constraints (inherited, do not re-litigate)

These come from the brand repo and the user, not from this project's taste.

| Constraint | Source |
|---|---|
| Palette is closed: ink `#14161A`, surface `#232731`, cream `#F5F2EB`, sandstone `#9C9588`, duck yellow `#FFC61A`, warm coral `#FF6B4A`. No fifth colour. | `modern_indie_dark_mode_palette.md` |
| **No gradients, no shadows, no 3D.** | Brand rule from the mark's own spec |
| Never cream/white text on yellow — use ink. | Palette doc |
| On the dark page use `border-white-head-*` marks only. The mark's own ink border is **1.05:1** against `#14161A` and simply vanishes. | `out/WINNER/colours/contrast.txt` |
| Do not re-trace, re-order or nudge a path in the mark. | Brand rule |
| Icon only, never generated wordmark text. | Brand rule |
| Brand voice: witty, dry, professional shell. Never cartoon-silly. | Brand rule |
| UK/EU business → no gratuitous third-party requests. | User context |

---

## 3. Decision log

Numbered so they can be cited. If you overturn one, add a new entry saying so —
do not delete the old one.

### D-01 · Static HTML + CSS, not a framework
Offered as static / Astro / Next.js. User chose static. Right call for a
placeholder: no build step, no Node on the host, deploys anywhere, and nothing
to go stale.

### D-02 · Domain `duckgoesquack.com`, handle `@duckgoesquack` on all three platforms
User's choice over `.co.uk` and `.tv`. Canonical and `og:` tags use
`https://duckgoesquack.com/` — the only absolute URLs in the project. Update
them if the domain changes.

### D-03 · Fonts are self-hosted, never hot-linked
Space Grotesk 400/500/700 + JetBrains Mono 400/500, latin subset woff2, pulled
once from the Fontsource CDN and committed to `assets/fonts/`.

**Why:** linking `fonts.googleapis.com` sends every visitor's IP address to
Google on page load. For a UK/EU business that is an avoidable GDPR exposure,
and it's the single most common accidental tracker on small sites. It also means
the site renders fully with no network.

**Rejected:** Google Fonts `<link>` (privacy), system font stack (the brand
needs the grotesque; the reference board is type-led).

### D-04 · Type system: Space Grotesk single family + JetBrains Mono for meta
The `ui-ux-pro-max` design-system search returned "Neo Brutalism (Space Grotesk
Bold)" and "Bold Typography Mobile (Inter Poster)". Took the grotesque, rejected
the Inter/Playfair pairing — a serif display would fight the flat vector mark
and the reference board, which is all grotesque.

Deliberately **not** following the DB's "ALL CAPS labels" advice: the reference
uses sentence case and all-caps micro-labels are a generic-design tell.

### D-05 · The generated palette from the design-system search was discarded
`--design-system` returned a rose/blue palette (`#E11D48` / `#2563EB`). The
brand palette is closed, so only the *pattern* (Feature-Rich Showcase), *style*
(Vibrant & Block-based), key effects and the pre-delivery checklist were used.
Keep this in mind if you re-run that tool: its colour output is always wrong
here.

### D-06 · Marks on the dark page are `border-white-head-*`, always
`out/WINNER/colours/contrast.txt` measured the mark's own ink border at 1.05:1
against the page charcoal. Header, footer and hero all use
`dgq-mark--border-white-head-yellow.svg`.

### D-07 · The eyelid is a positioned `<div>`, not an edited SVG
The hero mark is an `<img>`. The blink is a separate element over it:

```
left: 42.969%   /* 440 / 1024 */
top:  36.328%   /* 372 / 1024 */
width: 10.547%  /* 108 / 1024 */
height: 4.004%  /*  41 / 1024 */
background: #FFC61A   /* exactly the head fill */
transform: scaleY(0) → scaleY(1), origin top
```

**Why this way:** the master SVG stays byte-identical and remains the single
source of truth. No 10 KB inline copy, no path surgery, no risk of the site's
mark drifting from the brand's mark.

**The geometry is measured, not guessed** — see §5. The lid closes from y372
down, which is just below the brow, so it reads as a smug half-lidded blink
instead of an eyepatch.

### D-08 · The "quack" gesture was tried and rejected
Rendered test sheet with bill `rotate(6deg)`, `rotate(11deg)` and
`scaleY(1.22)` around the bill's attach point. **All three detach the bill from
the head outline and leave a visible gap in the silhouette.** The blink was the
only gesture that survived. Don't retry bill animation without re-checking the
silhouette.

A whole-mark tilt (−3° on hover) is safe because the border rotates with it.

### D-09 · Placeholders are labelled, and some things were deliberately *not* invented
Every page ends with a visible "Placeholder notice" band, and invented specifics
carry HTML comments at the point of use.

**Deliberately omitted:** a Companies House registration number, a VAT number,
and named individuals. Those are legally load-bearing and inventing them on a
real domain is a bad idea. *Who we are* lists roles, not people.

### D-10 · The contact form composes a `mailto:` and sends nothing
There is no server. Submitting builds a `mailto:` with subject and body and
hands off to the visitor's mail app, then shows a fallback line if it didn't
open. Without JS the plain `mailto:` link above the form is the working path.

**Rejected:** a third-party form endpoint (adds a tracker and an account),
`action="mailto:"` POST (unreliable across clients).

### D-11 · Every hidden state is gated behind `.js`, with a hard timeout
`.js .enter { opacity: 0 }` etc. The class is added by an inline script in each
`<head>` **before first paint**, so there is no flash of hidden-then-shown
content. The same inline script sets a 1.4 s timeout that adds `.booted`
regardless, so even if `site.js` 404s the page reveals itself.

The scroll reveal is built the same way: elements are visible by default and JS
*arms* only the ones below the fold. A stalled `IntersectionObserver` can never
leave content invisible. This was a real bug in the first build — see §6.

### D-12 · The spec grid is an SVG tile, not a CSS gradient
`body` background is a 72×72 inline SVG with a 1 px stroke at 4.5% cream. A
`repeating-linear-gradient` would have been two lines shorter but the brand rule
says no gradients, and a pattern made of gradient functions is a silly way to
spend that rule.

### D-13 · `og-image.png` is an ink duck on a yellow field
The reference board's big yellow tile. `mono-ink` on `#FFC61A` = 11.51:1. A
yellow duck on a yellow field is invisible, which is why the ink silhouette is
used only here. No text on it: no brand-matching font was available to
rasterise, and a mismatched fallback would have looked worse than none.

### D-14 · Favicon is `border-black-head-yellow`
Yellow head reads on both light and dark browser tabs; the black border keeps
the contour on light. `mono-yellow` alone was too weak at 16 px on a light tab.

### D-15 · Cloudflare Pages, git-connected, with a staging copy step

Project `duckgoesquack` → **https://duckgoesquack.pages.dev**, connected to
`adfrad/duckgoesquack`, production branch `main`. Created with `cf` 1.4.0 over
OAuth.

```
build command:  mkdir -p dist && cp -r *.html assets dist/
output dir:     dist
root dir:       .
```

**Why a build command on a build-less site.** With output dir `/` Pages would
publish the entire repo — `HANDOFF.md`, `AGENTS.md`, `tools/` and all. Those are
internal. The copy step stages only what the site serves, and the file list is
not a guess: every asset any page loads is either `*.html` or under `assets/`,
checked against the `href`/`src` set of all four pages. It is an assembly step,
not a compile — no bundler, no dependencies, and `tools/package.json` is not at
the repo root, so Pages runs no `npm install`.

Preview deploys fire on every branch. `path_excludes` is `tools/*` and `*.md`, so
documentation-only edits don't spin a build.

**Prerequisite:** the [Cloudflare Workers & Pages GitHub
App](https://github.com/apps/cloudflare-workers-and-pages) must be *installed* on
the GitHub account and *authorized* by the user. Both were already true here. If
a future repo isn't listed, that's the first thing to check — they are two
separate steps on two separate GitHub settings pages.

**Rejected:** direct upload (`cf pages deploy .`) — no preview URLs and every
deploy would be a manual command from this machine. Publishing the repo as-is —
leaks internal docs.

### D-16 · Custom domain deliberately deferred

`duckgoesquack.com` is already registered and currently parked: it serves a
Squarespace *Coming Soon* page (`server: Squarespace`, `198.49.23.144`) with
nameservers `ns-cloud-d{1..4}.googledomains.com` — i.e. Squarespace Domains,
the ex-Google Domains host.

Serving the apex from Pages needs Cloudflare DNS for CNAME flattening, which
means changing nameservers at the registrar. That is a separate, reversible
decision with a propagation window, so it was explicitly deferred rather than
bundled into "deploy the site". See §7.

### D-17 · `404.html` exists because Pages otherwise 200s everything

Without a `404.html`, Cloudflare Pages serves `index.html` **with status 200**
for every unmatched path. Measured on the first deploy: `/HANDOFF.md`,
`/totally-made-up`, `/totally-made-up.html` all returned the home page as a 200.
That is the SPA fallback — a sensible default for an app, a quiet liability for a
four-page brochure site, where mistyped URLs, stale links and crawlers all get a
fake success.

`404.html` fixes it. Two things about it that look like inconsistencies and are
not:

- **It uses root-absolute URLs** (`/assets/…`, `/contact.html`) while every other
  page uses `./relative`. Pages serves `404.html` at *any* depth — `/old/foo/2019/`
  — and relative links would resolve against that depth and 404 again. There is a
  comment in the file saying so; do not "tidy" it.
- **`<meta name="robots" content="noindex">`** — a 404 page should never be indexed.

It is in `PAGES` in `tools/check.js`, so it is held to the same accessibility and
overflow bar as everything else.

### D-18 · `tools/build-icons.py`, not `assets/build-icons.py`

The icon generator was a dev script sitting in the public asset directory, so it
was being deployed. Moved to `tools/`, which the Pages build already excludes.
No code change was needed — it derives the site root as `dirname(dirname(__file__))`,
which resolves identically from either directory. The deployment is now 22 files,
all of them served.

### D-19 · Pages clean URLs are left on, so `.html` links cost a 308

Measured: `GET /what-we-do.html` → `308 → /what-we-do` → `200`. Pages strips
`.html` automatically and there is no per-project switch.

Internal links stay as `./what-we-do.html` rather than `/what-we-do`, because the
extensionless form does not resolve under `python3 -m http.server` and the local
workflow is worth one redirect. Do not "fix" the links without checking the local
harness still works.

### D-20 · The Pages build stages by exclusion, not by a hand-written list

The first version of the build command was `cp -r *.html assets dist/`. That
works right up until someone adds a root-level `robots.txt`, `sitemap.xml`,
`_headers`, `security.txt` or `CNAME` — every one of which is a normal thing to
add to a static site, and every one of which would have been **silently dropped**
from the deploy. Silent is the dangerous part.

It is now:

```
mkdir -p dist \
  && find . -maxdepth 1 -type f ! -name '*.md' ! -name '.gitignore' -exec cp {} dist/ \;
  && cp -r assets dist/
```

Everything at the root ships except the internal markdown and `.gitignore`; the
whole of `assets/` ships. New site files work without touching the Pages config.
Verified against a scratch tree containing `tools/` and a `.md`.

**`sitemap.xml` was the file that proved it** — it is exactly the kind of root file
the old command would have eaten.

### D-21 · Canonicals are extensionless because Pages redirects to extensionless

Pages strips `.html` with a `308`, and there is no switch to turn it off. So
`/what-we-do.html` is not a final URL — it is a redirect. A `<link rel="canonical">`
naming a URL that redirects is a self-inflicted canonical conflict, so the
canonicals now read `https://duckgoesquack.com/what-we-do`, and `sitemap.xml`
lists the same extensionless form.

**Visible links are still `./what-we-do.html`.** That is not an oversight: the
extensionless form does not resolve under `python3 -m http.server`, and the local
harness depends on it. One redirect for a human click is cheap; a canonical that
matches its own redirect is not optional. There are comments in the affected
files — do not "make them consistent" in either direction.

`404.html` is absent from the sitemap, and carries `noindex`.

### D-22 · Build watch paths: an empty `path_includes` skips *everything*

Supersedes the diagnosis in §8 session 4c, which blamed error `8000011` and a
missing GitHub App installation link. **That was wrong.** The user did the
dashboard reconnect anyway, it changed nothing, and the real cause was mine.

Pages evaluates a push event as:

1. drop every changed path matching `path_excludes`
2. match what is left against `path_includes`
3. **if nothing matches, skip the build**

The documented default for `path_includes` is `["*"]` — include everything. But
`cf pages source connect` demands the field, rejects empty-string patterns, and
the only way to satisfy it was `--body`… so I passed `path_includes: []`. An
**empty include list matches nothing, so every git-triggered build was skipped.**
Manual `cf pages deployments create` bypasses watch paths entirely, which is why
hand-dispatched builds worked and looked like proof the connection was fine.

Correct config now:

```json
"path_includes": ["*"],
"path_excludes": ["tools/*", "*.md"]
```

Verified: a branch push dispatched within seconds and built unattended.

**The general lesson, which is the reason this is a decision and not just a bug
row:** when a CLI forces you to supply a field the API treats as optional, an
empty collection is not a neutral value. `[]` and "absent" mean different things
far more often than you'd like. Check what the product's own default is before
sending an empty one.

### D-23 · `dev.duckgoesquack.com` is the dev host, and `_headers` keeps it out of the index

A **sub**domain needs no nameserver move — Cloudflare's docs are explicit that a
Pages subdomain works from any DNS host via a plain CNAME. (The apex is the one
that needs Cloudflare DNS for CNAME flattening, D-16.)

```
CNAME  dev  ->  duckgoesquack.pages.dev     # created at Squarespace Domains
```

Order matters and is easy to get backwards: **attach the hostname to the Pages
project first** (`cf pages domains create duckgoesquack --name …`), then add the
CNAME. The reverse gives a `522`, because Pages will not serve a hostname it has
not been told about. The API attaches the domain only — it does not write DNS.

Two consequences of the DNS living at Squarespace, both worth knowing:

- **A custom domain on external DNS always serves the production branch.**
  Branch-specific aliases (`dev` tracking a `dev` branch) require a *proxied
  Cloudflare* record. So `dev.duckgoesquack.com` serves `main`, which is what we
  want here — but it is not a staging host in the branch sense.
- **`_headers` matches on path, never on hostname.** So the `X-Robots-Tag:
  noindex, nofollow` that keeps the development host out of search results also
  applies to `*.pages.dev` and *will* apply to the apex the moment it is
  attached. That is a loaded footgun, so it is written in capitals at the top of
  the file and is a blocking step in §7.

Also note the domain has a **parking wildcard** — `anything.duckgoesquack.com`
resolves to Squarespace's `66.96.162.130`. A specific `dev` record wins over it,
but it is confusing if you go looking and find the subdomain "already works".

**Verified live:** `dev.duckgoesquack.com` reached `active`, Cloudflare-issued cert
`CN=dev.duckgoesquack.com`, `x-robots-tag: noindex, nofollow` on every response,
and `tools/check.js` passes 20/20 against it.

**Debugging note, because it cost ten minutes:** after the CNAME was added, the
authoritative nameservers and 1.1.1.1/8.8.8.8 all answered correctly, but the
local resolver kept returning the cached wildcard A record (TTL 3600) — so
`curl` failed TLS against a Squarespace parking cert (`CN=*.bizland.com`) and
looked like a broken deploy. Check the **authoritative** answer before believing
a local `dig`; `resolvectl flush-caches` clears it.

### D-24 · No address is published at all; the form talks to a Function

**The reasoning.** An address on a public page is a public address. Every
client-side hiding trick — HTML entities, CSS `::after`, reversed strings, JS
string assembly, an image of the text — is a speed bump that defeats the laziest
harvesters and nothing else, because the harvesters have real browsers. So the
site does not publish one. There is nothing in any page's source to take, which is
the only defence that is not a pretence.

**What replaced it.**

| Piece | Where |
|---|---|
| `functions/api/contact.js` | Pages Function at `POST /api/contact`. Same origin as the site, so no CORS. |
| Turnstile widget | sitekey `0x4AAAAAAHC1Wu62JbqiDP6d`, public in the HTML. Secret is a Pages `secret_text` env var `TURNSTILE_SECRET` in **both** `production` and `preview` scopes. Durable local copy: `~/.config/dgq/turnstile.json` (mode 600). Never in the repo. |
| Honeypot | Hidden `company` field. If filled, the handler answers `{ok:true}` so the bot learns nothing and moves on. |
| Fail-closed | If `siteverify` is unreachable the message is rejected, not accepted. |

**Ordering is deliberate:** Turnstile is verified *before* field validation, so an
unverified client cannot even probe the validation rules. Verified live:

```
GET  /api/contact                      -> 405 {"error":"use_post"}
POST /api/contact  (no token)          -> 403 {"error":"turnstile_failed","detail":"missing_token"}
POST /api/contact  (honeypot filled)   -> 200 {"ok":true}
```

**It is inert on purpose, and says so.** Cloudflare Email Service: *"You must be
using Cloudflare DNS to use Email Service."* `duckgoesquack.com` is still on
Squarespace nameservers, so there is no way to send. The Function returns
`503 {"error":"not_configured"}` and the page states plainly that the form has no
mail behind it yet and points at the channels. A contact form that silently
swallows messages is worse than no contact form, so faking success was the one
option ruled out immediately.

**To activate** (all of it needs the nameserver move first):
1. Onboard `duckgoesquack.com` in Email Service → Email Sending; Cloudflare adds
   the `cf-bounce.` SPF/DKIM and DMARC records itself.
2. Add and verify the destination inbox. **On the Workers Free plan, sending is
   only permitted to verified destination addresses in the account** — fine for a
   contact form, not fine for arbitrary replies.
3. Add the `send_email` binding named `EMAIL` to the Pages project, plus
   `INBOX_ADDRESS` and `FROM_ADDRESS` env vars.
4. Delete the "Not wired up yet" note from `contact.html`.

**Privacy cost, stated honestly.** Turnstile is the one third-party script the
site loads, which contradicts the old "no third-party scripts" claim in the
privacy tile. Two mitigations: the script is injected on **first interaction with
the form**, not on page load, so a visitor who never touches it makes no
third-party request; and the privacy copy now describes the exception instead of
denying it.

**Rejected:** entity/CSS/JS obfuscation (theatre), an image of the address
(destroys copy-paste and screen readers, and OCR exists anyway), a third-party
form service (a tracker, and an account to manage).

**Also learned:** Pages detects `functions/` from the **source** root, so it works
with our custom `destination_dir: dist` untouched — confirmed by
`uses_functions: true` on the deployment. The build command does not need to know
about it, and `functions/` correctly does not appear in the deployed file list.

---

## 4. Measured facts — do not re-derive these

### Contrast (WCAG relative luminance, measured)

| Pair | Ratio | Verdict |
|---|---|---|
| cream on ink | 16.20:1 | AAA |
| cream on surface | 13.36:1 | AAA |
| sandstone on ink | 6.10:1 | AA |
| sandstone on surface | 5.03:1 | AA |
| ink on yellow | 11.51:1 | AAA |
| coral on ink | 6.43:1 | AA |
| coral on surface | 5.30:1 | AA |
| yellow on surface | 9.49:1 | AAA |
| **sandstone on yellow** | **1.89:1** | **FAIL — never do this** |
| `#4A4335` lede on coral | 3.47:1 | FAIL — coral tiles use ink text |
| `#5C5346` eyebrow on yellow | 4.80:1 | AA (used) |
| `#4A4335` lede on yellow | 6.22:1 | AA (used) |

The two traps are already handled in CSS: `.tile--yellow`/`.tile--coral`
override `.eyebrow`, `.lede`, `p` and `.copy`.

### Mark geometry (rendered at 1024, colour-keyed)

| Part | Bounding box |
|---|---|
| head `#FFC61A` | x271–777 y209–818 |
| bill `#FF7A1C` | x554–872 y420–575 |
| eye+brow `#12100E` | x431–539 y344–449 (one contiguous row-run) |
| border `#FFFFFF` | x204–908 y148–875 |

`shape-4` (eye + brow) is **one subpath**, not two — they merge, so they cannot
be split by subpath. Eye centre ≈ (487, 412), r ≈ 38. The brow clears y372.
That y372 line is what the blink lid starts from.

To re-measure: rasterise with `cairosvg` at 1024 and colour-key with numpy.
`~/.venvs/dgq/bin/python` has cairosvg + Pillow + numpy.

### Where `assets/marks/` comes from

All byte-identical copies, verified 2026-12-26 (session 3). Source of truth is
the brand repo at `/home/adam/scripts/duckgoesquack/`:

| Site file | Source |
|---|---|
| `dgq-mark--border-black-head-yellow.svg` | `out/WINNER/colours/` |
| `dgq-mark--border-white-head-yellow.svg` | `out/WINNER/colours/` |
| `dgq-mark--mono-cream.svg` | `out/WINNER/colours/` |
| `dgq-mark--mono-ink.svg` | `out/WINNER/colours/` |
| `e1-smug.svg` | `out/mascot/` |
| `dgq-mark.svg` | `out/WINNER/` |

They are copies, not symlinks, on purpose: a deployed site must not depend on a
directory outside itself. Re-verify with the `cmp` loop in `README.md` § Mark
variants after any change to the brand repo.

---

## 5. Verification protocol

**Run this before every push. It takes about two minutes.**

```bash
cd /home/adam/sites/duckgoesquack
python3 -m http.server 8099 &          # or any static server on $BASE
cd tools && npm install               # once per machine
BASE=http://127.0.0.1:8099 node check.js
kill %1
```

`check.js` exits non-zero on any failure. It covers 4 pages × 1440/360 px ×
`reduce`/`no-preference`, plus focus ring, form hand-off, clipboard, and that
the blink actually fires.

**The trap:** headless Chrome defaults to `prefers-reduced-motion: reduce`.
Testing only the default silently skips the blink, the entrance and the ticker.
This already bit once — see §6.

Also useful:

```bash
node tools/overflow.js                 # find the cause of horizontal overflow
OUTDIR=/tmp/shots node tools/shots.js  # full-page screenshots
~/.venvs/dgq/bin/python tools/build-icons.py   # regenerate favicons / og-image
```

---

## 6. Bugs found and fixed (so nobody reintroduces them)

| Bug | Cause | Fix |
|---|---|---|
| Content stuck at `opacity: 0` | `.reveal` hid everything and the observer only fired for what it saw | Arm only below-fold elements; visible by default (D-11) |
| Bullets in the nav and footer | Reset used `ul[class]`; those `<ul>`s have no class | Explicit `.nav ul, .site-footer ul` reset |
| Footer colophon clipped off-screen | `.site-footer .wrap` grid rules also matched `.colophon`, overriding its flex | Scoped to `.site-footer > .wrap:not(.colophon)` |
| Display type and email addresses straddled tile edges | Hero clamp too large for a 5/12 column | `.tile .display` cap, `.email-display`, `overflow-wrap: anywhere` |
| 84 px horizontal overflow at 360 px | `.defs dd a` email links couldn't break | `overflow-wrap: anywhere` on `dd`, `minmax(0, …)` columns |
| "Copy address" unreadable on the yellow tile | sandstone on yellow = 1.89:1 | `.tile--yellow .copy` inverts to ink |
| Corner ticks invisible on the yellow tile | yellow on yellow | Ticks invert to ink on accent tiles |
| Blink appeared dead in testing | Headless Chrome defaults to reduced motion | Test both motion preferences (D-11, §5) |
| `tools/node_modules` committed and pushed | `.gitignore` had no `node_modules/` entry, and `git add -A` took it | `git rm -r --cached`, entry added to `.gitignore`. **Check `git ls-files \| grep node_modules` after any `git add -A`.** |
| Every unknown URL returned the home page as HTTP 200 | No `404.html`, so Pages' SPA fallback answered everything | Added `404.html` (D-17). Note the fallback made `/HANDOFF.md` look like a content leak — it was `index.html`, not the file. Check the *body*, not the status. |
| `assets/build-icons.py` was publicly served | A dev script lived in the deployed asset dir | Moved to `tools/` (D-18) |
| Pushes create a build that never runs (`is_skipped: true`, `queued/idle`) | ~~`cf` cannot link the GitHub App installation (`8000011`)~~ — **wrong, see D-22.** Real cause: `path_includes: []` sent to satisfy a required CLI field, and an empty include list matches nothing | Set `path_includes: ["*"]`. Verified: branch push auto-dispatched and built. |
| `robots.txt` needed a Pages config change to deploy | It didn't — D-20's stage-by-exclusion picked it up automatically | Working as designed; first real proof of D-20 |
| `dev.duckgoesquack.com` failed TLS with `CN=*.bizland.com` after the CNAME was added | Local resolver cached the parking wildcard (TTL 3600); authority and public resolvers were already correct | Trust the **authoritative** `dig`, not the local one; `resolvectl flush-caches` |
| `index.html` still leaked the address after the contact rewrite | Fourteen occurrences were on `contact.html`; the "Say hello" tile on the home page held a fifteenth | The new raw-source check in `check.js` caught it on the first run. It fetches each page's HTML and fails on any email pattern — that is what a harvester sees, so that is what gets tested. |

---

## 7. Open work, in priority order

1. **Real content.** Handles, counts, addresses, mailboxes. Search for
   `Placeholder notice` and the HTML comments.
2. **Attach `duckgoesquack.com` — and delete `_headers` in the same change.**
   Apex needs nameservers moved to Cloudflare for CNAME flattening (D-16), then
   `cf pages domains create duckgoesquack --name duckgoesquack.com`.
   **`_headers` currently sends `X-Robots-Tag: noindex, nofollow` on every host
   this project serves** (D-23) — it cannot be scoped by hostname, so shipping
   the apex without removing it would noindex the real site. Treat the two as one
   commit.
   Until then the parking page stays up and `canonical`/`og:` point at a domain
   that doesn't serve this site.
   **Then activate the contact form** — the same nameserver move unblocks it; see
   the four steps in D-24. Until then `POST /api/contact` answers
   `not_configured` and the page says so.
3. **`404.html` — done** (D-17). Could still gain a channel list or a search box;
   it currently links to home plus the three pages.
4. **Real type on the mark.** The brand handoff notes the wordmark is still to be
   drawn in a vector editor; the site currently pairs the mark with Space
   Grotesk text, which is a stand-in for a drawn wordmark.
5. **`og-image` text** if social previews want the name on them — needs a
   rasterisable brand font (convert the woff2 to ttf first).
6. Optional: a case-study grid on *What we do* once real thumbnails exist.

---

## 8. Session log

**Append new entries at the top. Never rewrite an existing one.**

### 2026-12-26 — session 7: the address is no longer published

Started as "how do I stop the email being scraped". The honest answer was that
you cannot hide an address from a harvester that owns a browser, so the site
stopped publishing one (D-24). Measured before: 14 occurrences, 4 mailboxes, one
regex. Measured after: zero on every page.

Built `functions/api/contact.js` + Turnstile, reworked `contact.html`, removed the
now-pointless clipboard handler, and added a harness gate that fetches each page's
raw HTML and fails on any email pattern. That gate caught a leak on the home page
I had not looked at, which is the whole argument for testing the source rather than
staring at the render.

Confirmed live: `uses_functions: true`; `GET /api/contact` → 405; POST without a
token → 403 `turnstile_failed`; honeypot → fake 200. The endpoint returns
`not_configured` rather than pretending, because Email Service needs Cloudflare
DNS and the domain is still on Squarespace nameservers.

Turnstile secret is a Pages `secret_text` var in both scopes; sitekey is public in
the HTML. The privacy tile no longer claims zero third-party scripts — it names
Turnstile as the one exception and notes it only loads on interaction.

### 2026-12-26 — session 6: dev.duckgoesquack.com

Attached `dev.duckgoesquack.com` to the Pages project (domain id `907a48d7…`) and
handed the user the one DNS record needed — `CNAME dev -> duckgoesquack.pages.dev`
at Squarespace Domains. No nameserver move required for a subdomain.

Found the parking wildcard (`*` -> `66.96.162.130`) and the fact that the apex and
`www` point at different Squarespace IPs.

Added `_headers` with `X-Robots-Tag: noindex, nofollow`, because the dev host
serves `robots.txt` (Allow all) and canonicals pointing at the parked apex —
exactly the staging trap the robots.txt comment warned about. Chosen over
dropping canonicals so the canonicals stay correct for the real domain. Documented
as D-23 and as a blocking step in §7: **the file must go in the same change that
attaches the apex**, because `_headers` cannot be scoped by hostname.

### 2026-12-26 — session 5: robots.txt, and my previous diagnosis was wrong

Added `robots.txt` (allow all + sitemap pointer). It deployed with **no change to
the Pages config**, which is the first real proof that D-20's stage-by-exclusion
works.

The user reconnected GitHub from the dashboard as I suggested in session 4c.
**It made no difference, because my diagnosis was wrong.** I had blamed error
`8000011` / a missing GitHub App installation link. The actual cause was mine:
`cf pages source connect` forces `path_includes` to be supplied, and I sent `[]`
to get past it. Pages' default is `["*"]`, and an empty include list matches no
path, so every git build hit the "nothing matched → skip" branch. Corrected in
D-22; the 4c entry stands above as the wrong answer, since that is the point.

Fixing it needed `cf pages source disconnect` then `connect` — `connect` on a
connected repo is a `409`, there is no update-in-place.

Verified end to end: branch push dispatched in seconds and built unattended;
production is on `54134b7`; `robots.txt` serves as `text/plain`. Probe branches
deleted, `main` is the only branch.

### 2026-12-26 — session 4c: build config hardened, sitemap, canonical fix

Two latent defects found while verifying the deploy, neither of which had
symptoms yet:

- The build command listed `*.html assets` by hand, so any future root-level
  `robots.txt` / `sitemap.xml` / `_headers` would have been dropped from the
  deploy without an error. Rewritten to stage by exclusion (D-20) and verified
  against a scratch tree.
- Canonicals pointed at `.html` URLs that Pages `308`s. Now extensionless, to
  match where a visitor actually lands (D-21), and `sitemap.xml` agrees.

Added `sitemap.xml` (four pages, no `404.html`).

**Confirmed defect, needs one dashboard click to fix.** Every `github:push`
deployment so far (four of them) was created and *immediately* marked
`is_skipped: true`, sitting in `queued/idle` forever, while
`cf pages deployments retry` dispatched a build that finished in ~16 s. So the
webhook fires and Cloudflare can clone — it just will not dispatch push-triggered
builds.

This is documented behaviour, not a mystery. Cloudflare error **`8000011`**: "your
Cloudflare account has no link to the repository owner's GitHub App installation".
And the docs are explicit that **`cf` cannot create that link or authorize GitHub
— only the dashboard can.** `cf pages source connect` writes the repo metadata
and accepts it, which is why it looked like it worked.

**Fix:** Pages → `duckgoesquack` → Settings → Build → Git repository →
**Disconnect**, then **Connect** and re-pick `adfrad/duckgoesquack`. That flow
links the installation and prompts the GitHub app authorization. Until it is
done, deploy with:

```bash
cf pages deployments create duckgoesquack --branch main --commit-hash <sha>
# or: cf pages deployments retry <id> --project-name duckgoesquack
```

Verify the fix by pushing a commit and watching for the build to start on its own
— `cf pages deployments list --project-name duckgoesquack`.

### 2026-12-26 — session 4b: first deploy verified, `404.html` added

First Pages build succeeded in 16 s (clone 1 s, build 6 s, deploy 7 s) and
published exactly 23 files — the `dist` staging in D-15 worked. Verifying it
exposed the SPA-fallback problem (D-17), so `404.html` is now part of the site
and of the harness: **20 combinations** instead of 16.

Also: `assets/build-icons.py` was being served publicly (D-18). The icon script
was re-run from its new home to prove it is idempotent — outputs came back
byte-identical.

**A trap worth writing down.** `curl -o /dev/null -w '%{http_code}'` on
`/HANDOFF.md` returned 200 and it looked like the build had leaked the internal
docs. It hadn't — Pages was serving `index.html` for an unmatched path. Status
codes lie once a fallback page is in play; compare the body. The deployed file
list is authoritative: `cf pages deployments get <id> --project-name <p>`, read
`.files`.

### 2026-12-26 — session 4a: live on Cloudflare Pages

Installed `cf` 1.4.0 globally and signed in over the OAuth device flow (note:
no OS keyring here, so the token is a plaintext file at
`~/.config/cloudflare/config/default.json`, and it expires the same day —
expect to re-login next session). Created Pages project `duckgoesquack` and
connected it to `adfrad/duckgoesquack` (D-15). Deferred the apex domain (D-16).

Two things worth recording:

- `cf pages source connect` marks **every** `--source-config-*` field required,
  including the array ones, but the API rejects empty-string patterns. The only
  way to send empty `path_includes` / `preview_branch_*` is `--body` with raw
  JSON. Flag form is a dead end.
- Connecting a source does **not** build anything retroactively. The first
  deployment has to come from a push or from
  `cf pages deployments create --project-name duckgoesquack --branch main
  --commit-hash <sha>`.

Site content unchanged.

### 2026-12-26 — session 3: this document (`5477429`, `5ac6458`)

Nothing about the site changed. The point was to stop losing context between
sessions:

- **`HANDOFF.md`** written — the decision log (§3), measured facts (§4), bug
  table (§6) and this log.
- **`AGENTS.md`** written — the protocol that makes the document self-maintaining
  (D-nn on every real decision, numbers in §4, rows in §6, dated entry before
  push).
- **`tools/`** — the verification harness was living in `/tmp/pwtest` and would
  have been wiped. Moved in, made configurable via `BASE`/`CHROME`/`OUTDIR`
  instead of hardcoded paths, given `package.json` + `package-lock.json` and its
  own README.
- **Brand repo** got an `AGENTS.md` (same protocol, pointing at its existing
  `HANDOFF.md` and `LEARNINGS.md`) and a cross-reference from that file to this
  project.

Tried and rejected: symlinking the marks from the brand repo into the site.
A deployed site should not depend on a directory outside itself; the copies are
byte-identical and `tools/check.js` renders them.

Also corrected the recorded provenance of `assets/marks/`, which said "copied
from `out/WINNER/`". Verified byte-identical against the real sources and wrote
them down properly (§4). The earlier note was roughly right and specific in the
wrong way — the colour variants are in `out/WINNER/colours/`, not `out/WINNER/`.

**Mistake made:** `git add -A` committed `tools/node_modules` (900+ files,
~5 MB into `.git`) because `.gitignore` had no `node_modules/` entry. Untracked
in the next commit; the blobs remain in history. If this repo is ever rewritten,
that is the thing to filter.

### 2026-12-26 — session 2: motion + editorial layer (`ac9dc74`)

Added the blink (D-07), rejected the quack (D-08), marquee ticker, scroll
progress rule, spec grid (D-12), corner registration ticks, `.sec-head`
editorial headings, footer watermark, and staggered entrance choreography.
Moved the verification tooling out of `/tmp` into `tools/` and made it
configurable, because it was about to be lost. Documented the reduced-motion
testing trap. Re-ran the gate: 16/16 pass.

### 2026-12-26 — session 1: first build (`7af6164`)

Built the four pages from the locked brand kit. Chose static HTML over a
framework (D-01), self-hosted fonts (D-03), Space Grotesk (D-04). Established
the contrast table (§4) and the two traps. Fixed eight bugs listed in §6.
Verified in headless Chrome at 1440/360 px.
