# WINNER — adfrad wordmark

**LOCKED: user-approved 2026-12-26 (HANDOFF D-10).** Do not re-open route
selection or edit the path data; fill-swap only.

**`adfrad-wordmark.svg` is the mark.** Route B (mirror-bowls), variation v1,
seed 20413469, rendered by Qwen-Image 2.1 int8 at 1328×768 on 2026-12-26,
vectorised by `../vectorize_wordmark.py` (single even-odd path, transparent
ground, viewBox `104 213 1127 310`, ink `#111112`).

## Why this one

- All-lowercase `adfrad` exactly as briefed; geometric bowls make the a↔d
  mirror the structural idea (the brief's whole point).
- IoU 0.912 vs the source raster; legible at 24 px (see `_sizes_test.png`).
- One path, one fill — trivially themeable (`COLOURS.md`), no gradients or
  artefacts to clean.

## Audits (measured, 2026-12-26)

| Check | Result |
|---|---|
| Spelling | correct in all 60 renders of the sweep (Qwen int8 was reliable) |
| IoU SVG vs source mask | 0.9118 |
| Ground transparency | 96% of ground px fully alpha 0 |
| Small-size legibility | clean at 24/32/48/64/96 px |
| Contrast | see `COLOURS.md` — ink on paper 18.06:1, white on ink 18.42:1 |

## Rejected routes (do not retry without a reason)

| Route | Verdict |
|---|---|
| A · grotesque-monoline | runner-up; Av2 solid but generic vs B |
| C · terminal cursor | cursor renders as an "L" corner glyph or overlaps the `d` — unstable concept |
| D · rounded-heavy | good, off-tone for a technical blog |
| E · condensed-industrial | stencil gaps on `a` risk small sizes |
| F · signature-stroke | Fv1 nice but the underline reads as a typo artifact at small sizes |

## Regenerate

```bash
cd experiments/adfrad-logo
~/.venvs/dgq/bin/python queue_logo.py --stage final --routes A B --seeds 2
~/.venvs/dgq/bin/python vectorize_wordmark.py \
  "out/_final/B-mirror-bowls/Bv1-ink-on-paper_s20413469_00001_.png" \
  --out out/adfrad-wordmark.svg --preview out/adfrad-wordmark.preview.png
~/.venvs/dgq/bin/python make_colour_variants.py
```

Never edit the winner's path data by hand; regenerate or derive by fill-swap.
Next step for the site: pick page palette, then use `--white` on dark grounds
and `--ink` on light (measured in COLOURS.md).
