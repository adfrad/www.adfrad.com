# DuckGoesQuack website — agent instructions

**`HANDOFF.md` in this directory is this project's memory. It is not optional
background and it is not a one-time read.**

## Read first

Before touching anything here, read `HANDOFF.md` in full. It holds the locked
brand constraints, the numbered decision log (D-01…D-14), the measured contrast
ratios and mark geometry, and the list of bugs already found and fixed. Reading
it is what stops you re-deriving facts and re-introducing fixed bugs.

## The update protocol — do this, don't be asked

You are responsible for keeping `HANDOFF.md` true. Do not wait to be reminded.

1. **On starting work** — skim §1 State of play and §7 Open work so you know
   what is already done and what is next.

2. **Whenever you make a decision with a real alternative** — new dependency,
   layout system, content policy, font, colour use, deployment target, how
   something is verified — append a `D-nn` entry to §3 **in the same edit as the
   code**. Write down what was rejected and why, not just what you chose. If you
   overturn an existing decision, add a new entry that cites and supersedes it;
   never delete or rewrite the old one.

3. **Whenever you measure something** — a contrast ratio, a bounding box, a
   rendered geometry, a performance number — put the number in §4 with how it
   was obtained, so nobody re-derives it differently.

4. **Whenever you fix a bug** — add a row to §6 with cause and fix, especially if
   the cause was non-obvious. This table is the cheapest insurance in the repo.

5. **Before pushing** — append a dated entry to §8 Session log: what changed,
   what was tried and rejected, and the verification result. Then update §1
   State of play to match reality (pages, size, verification status).

6. **If you find the document wrong** — fix it immediately, in the commit that
   proves it wrong. A stale handoff doc is worse than none.

Keep it terse. Facts and numbers and rejections, not narrative. If a section is
growing into prose, it has outgrown its place — move it to `tools/README.md` or
`README.md` and leave a pointer.

## Also keep these true

- `README.md` — what the site is, file map, how to run it locally.
- `tools/README.md` — verification tooling setup and the reduced-motion trap.

## Before every push

```bash
cd /home/adam/sites/duckgoesquack
python3 -m http.server 8099 &
cd tools && BASE=http://127.0.0.1:8099 node check.js   # exit 0 required
kill %1
```

`check.js` covers 4 pages × 1440/360 px × both `prefers-reduced-motion`
settings, plus focus, form and clipboard. It exits non-zero on any failure.
**Headless Chrome defaults to `reduce`** — if you only test the default you are
not testing the blink, the entrance animation or the ticker.

## Hard rules (full list in HANDOFF.md §2)

- Palette is closed. No fifth colour.
- No gradients, no shadows, no 3D.
- Never cream/white text on yellow; never sandstone on yellow (1.89:1).
- Do not edit the mark's SVG paths. It is an `<img>`; animate around it.
- No third-party requests at runtime. Fonts stay self-hosted.
- Do not invent legally load-bearing facts (company number, VAT, real people).
