# tools/ — verification harness

Not part of the shipped site. The site itself has zero dependencies; this
directory exists so any future session can re-prove the site works instead of
eyeballing it.

The Cloudflare Pages build copies only `*.html` and `assets/` into its output
directory, so nothing in here is deployed — which is why `build-icons.py` lives
here rather than in `assets/`.

## Setup (once per machine)

```bash
cd tools
npm install                      # playwright-core only, ~3 MB, no browser download
# Uses the system Chrome by default. Override with CHROME=/path/to/chrome
```

Then serve the site from the repo root in another shell:

```bash
python3 -m http.server 8099
```

## Commands

| Command | What it proves |
|---|---|
| `node check.js` | The full gate. All five pages (including `404.html`) × 1440/360px × `reduce`/`no-preference` = 20 runs: console errors, failed requests, broken images, invisible `.reveal`/`.enter` content, horizontal overflow, tap targets <44px, unlabelled controls, one `h1` per page, focus ring, form hand-off, clipboard, and that the blink actually fires. Exits non-zero on failure. |
| `node overflow.js [page.html …]` | Prints every element whose box crosses the viewport edge. `body` has `overflow-x: hidden`, which hides the *symptom*; this finds the *cause*. |
| `node shots.js [page:width …]` | Full-page screenshots, scrolled first so reveals have fired. `OUTDIR=/tmp/dgq-shots`. |

## The trap this exists to catch

**Headless Chrome reports `prefers-reduced-motion: reduce` by default.** Testing
only the default silently skips the blink, the entrance choreography and the
ticker, and would have you ship a motion layer nobody ever saw. `check.js` runs
both preferences for that reason, and asserts the blink fires under
`no-preference`.

## Regenerating the rasters

Different toolchain, not Node:

```bash
~/.venvs/dgq/bin/python tools/build-icons.py     # needs cairosvg + Pillow
```
