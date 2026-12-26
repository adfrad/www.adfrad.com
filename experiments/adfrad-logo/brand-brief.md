# adfrad wordmark — brand brief & prompt kit

Session 1 brief (2026-12-26). Deliverable: a **typography-oriented wordmark,
the string `adfrad` all lowercase**, final form a clean scalable **SVG**,
used as the identity of the rebuilt www.adfrad.com (a personal tech/sysadmin
blog, 2009–2019 archive being migrated).

## Why typography-led (locked direction from user)

All lowercase, type-oriented — the identity IS the word, not an icon with a
label underneath. The word has good bones for this:
- 6 letters, only 4 distinct: **a d f r a d**
- `a` and `d` are natural bowl-and-stem mirrors (single-storey `a` ↔ `d`)
- `f` is the only ascender — a natural focal point
- starts `ad-`, ends `-rad`; symmetrical feel

## Constraints (enumerate literally — the prompt-kit lesson)

- The word is **exactly** `adfrad`: a, d, f, r, a, d — six letters, this order,
  all lowercase, correctly spelled, no extra letters, no uppercase.
- One flat solid colour on one flat plain background (2 colours total) — this
  makes `to_svg.py` quantisation trivial and keeps the vector honest.
- No gradients, shadows, 3D, textures, photo, scenery, watermark.
- Must stay legible at 24 px height (favicon-ish honesty).
- Even line weight unless the route deliberately explores contrast.
- No additional engines needed: **Qwen-Image 2.1 int8 is the text-capable
  model on this box** (Z-Image cannot set type; the 2512 fp8 is broken on
  ROCm — see LEARNINGS.md §1).

## Palette candidates (wordmark is monochrome; page palette decided later)

| Lockup | bg | ink |
|---|---|---|
| ink-on-paper | `#FAFAF8` | `#141414` |
| paper-on-ink | `#141414` | `#FAFAF8` |

## Concept routes (each × 3 variations)

| Route | Concept |
|---|---|
| **A · grotesque-monoline** | Geometric lowercase grotesque, strict uniform monoline, round bowls, tight but open spacing. The Swiss answer. |
| **B · mirror-bowls** | Exploit the a/d mirror: the bowls of `a` and `d` are literally the same circle+stem shape, mirrored; stems align to one rhythm. |
| **C · terminal** | Sysadmin identity: monospaced lowercase, terminal aesthetic, `adfrad_` with a block cursor underscore as the period of the word. |
| **D · rounded-heavy** | Soft, friendly, heavy rounded terminals; the counters of a/d/f stay generous. |
| **E · condensed-industrial** | Narrow, tall, slightly stencil-gapped; the `f` ascender is the tallest element; technical, quiet. |
| **F · signature-stroke** | One letter carries a signature: the `f` crossbar extends left as a short underline (or the `d` ascender curves); restrained, one idea only. |

Variations per route are in `queue_logo.py::ROUTES`.

## Process (duckgoesquack playbook, adapted for type)

1. Draft sweep: all 6 routes × 3 variations × 1 seed, Qwen int8 @ 1152×640
   (~30 s each, ≈ 10 min). Output `out/_draft/`.
2. **Spell-check every render** — the model WILL sometimes write `adfras`,
   `adrad`, `adfrads`. `sanity()` catches noise/blank; a human/LLM pass
   catches misspellings. Reject misspelled renders into `_rejected/`.
3. Contact sheet of survivors → pick 2 routes for finals.
4. Finals: chosen routes × 2 seeds @ 1328×768 (max stable).
5. Winner → `to_svg.py` (2-colour quantise → vtracer → snap) → audits:
   `check_line_weight.py`, 24/40/96 px legibility, transparency proof.
6. `out/WINNER/` + README with rejections. Hand-tune in vector editor only if
   the trace is ≥90% right; otherwise fall back to the documented plan B:
   set the word in an open-source grotesque and modify one letter by hand.

## Rejections so far (do not retry)

- Z-Image Turbo for any text route — it cannot set type reliably.
- Multi-colour or gradient wordmarks — out of brand taste, hostile to vectorising.
