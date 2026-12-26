# DuckGoesQuack — brand image set: handoff

Working dir: `/scripts/duckgoesquack/`
Last updated: end of the session that produced the mascot sheet and hero set.

> **The website lives at `/home/adam/sites/duckgoesquack/`** (remote
> `github.com/adfrad/duckgoesquack`). Read *its* `HANDOFF.md` and `AGENTS.md`
> before working there — that is a separate decision record with its own
> verification harness. This file is about the brand assets only. Note that the
> site copies marks from `out/WINNER/`; if you change a winner file here, re-copy
> it there and re-run the site's `tools/check.js`.

**State of play: the mark is locked, the mascot sheet is built and verified, and there is a
web hero set. Nothing is blocked.** What remains is taste work (hand-tune the open bill, set
real type) and optional extras (more expressions, podcast-art upscaling).

---

## 1. What is locked — do not re-litigate

| Decision | Reason |
|---|---|
| **`out/dgq-mark.svg` is the mark.** | Won after a 72-image draft sweep + finals across routes A–I. Transparent, 4 paths, exact brand hex. |
| **`out/mascot/e1-smug.svg` is the mascot default face.** | User picked e1 from the six-expression sheet. |
| **Icon only, never generated text.** | "DuckGoesQuack" has double letters and an awkward medial G; every model mangles it. Real type goes in later in the vector editor. |
| **Flat vector minimal, literal duck, smug & sly.** | Brand personality is witty/clever — dry humour in a professional shell. Never cartoon-silly. |
| **Palette is closed** (below). No fifth colour, no gradients, no shadows, no 3D. | |
| **Square 1:1** for podcast artwork and avatars. | Apple/Spotify requirement. |
| **Closed bill is fine.** | User: "ignore the open bill, I can live with it." |
| **The mascot is built from the mark's own paths, not generated.** | See §6. This is the single most important structural decision of the session. |

### Palette

| Name | Hex | |
|---|---|---|
| ink | `#12100E` | outlines, eye, brow |
| duck yellow | `#FFC61A` | head/body fill |
| bill orange | `#FF7A1C` | bill |
| cream | `#F7F3EA` | background field |

### Geometry measured off `dgq-mark.svg` (1024 space)

```
content bbox      x203-909  y147-876        (w706 h729)  <- NOT the full 1024 box
outline weight    68 px (constant on the straight edges)
eye               centre (494, 405)  r 44
brow              ~28 px stroke, angled; lighter than the outline by design
bill anchor       ~(560, 500)   bill bbox x553-873 y419-576
```

Placing the mark by the 1024 box instead of the content bbox makes it float and sit
off-centre. `make_hero.py` accounts for this; don't remove that.

---

## 2. Deliverables — what to actually use

### Mark
| File | |
|---|---|
| `out/dgq-mark.svg` | **the winner.** transparent, 4 paths, 10.4 KB |
| `out/dgq-mark-flat.svg` | outline removed — the one that survives dark grounds |
| `out/dgq-mark-cream.svg` | now also transparent; redundant duplicate of the winner, different trace. Delete when convenient. |

### ⭐ Ship-from-here folder — `out/WINNER/`

Added after the handoff: the winner plus its web-ready colour set, in one clearly
marked place. **Start here, not in the loose `out/*.svg` files.**

| File | |
|---|---|
| `out/WINNER/dgq-mark.svg` | the winner, byte-identical copy (`CHECKSUMS.sha256` proves it) |
| `out/WINNER/dgq-mark-flat.svg` | outline-free companion |
| `out/WINNER/README.md` | what is locked, how to regenerate, the two gotchas below |
| `out/WINNER/colours/dgq-mark--*.svg` | **25 colour variations for the page** (see series below) |
| `out/WINNER/colours/VARIANTS.md` | every file: fills, why, when |
| `out/WINNER/colours/palette.css` | CSS custom properties + context cheat sheet + `.dgq-bug` |
| `out/WINNER/colours/contrast.txt` | WCAG audit on both grounds + transparency proof |
| `out/WINNER/colours/contact-sheet*.png` | all 25 on checkerboard / on `#14161A` / on `#F5F2EB` |
| `out/WINNER/colours/bug-preview.png` | the translucent bug files over three synthetic TV frames |

Four series, made to a strict brief: **only the yellow head moves.**

| Series | n | What moves |
|---|---|---|
| `head-*` | 7 | head only — bill stays `#FF7A1C`, border + eye stay `#12100E`. Exceptions: coral heads take a **yellow bill**, dark heads take a **white eye** |
| `border-*` | 9 | border to pure white or pure black; eye/brow set to contrast the head |
| `bug-*` | 4 | whole mark one grey, `opacity` on the root `<svg>` — permanent screen bug |
| `mono-*` | 5 | single-colour silhouette |

Three guarantees, enforced by `make_web_variations.py` (not by hand): geometry is
**byte-identical** to the winner (`diff` shows one changed `fill` for `head-*`);
every output is **transparent** (alpha-tested after rendering); and the audit
**measures** each file on both grounds instead of asserting it looks fine.

Two measured findings, because they decide placement:

- The mark's own ink border `#12100E` is **1.05:1** against the page charcoal
  `#14161A`. So every `head-*` file is a **light-ground** mark — on the dark page
  it has no contour. On dark use `border-white-head-*`.
- A coral or sandstone head **swallows the orange bill** (1.08:1 / 1.14:1) — the
  "only the yellow moves" rule biting. Fixed for coral (yellow bill, now 1.79:1);
  `head-sandstone` / `border-black-head-sandstone` still collide at 1.14:1.
- Dark `head-*` heads take a **white eye/brow** for the same reason: ink on charcoal
  was 1.27:1, ink on black 1.11:1. Their ink border still merges on the dark page —
  that is what `border-white-head-*` is for.

### Mascot sheet — `out/mascot/`
`e1-smug.svg` (winner) · `e2-sly.svg` · `e3-deadpan.svg` · `e4-quacking.svg` ·
`e5-skeptical.svg` · `e6-delighted.svg` · `sheet.png`

Verified: **one distinct head geometry across all six** (head group md5 `927774bb54` ×6).
Size tests: `_96px_test.png` (expressions legible), `_40px_test.png` (expressions lost).

### Hero set — `out/hero/`
| File | Size | |
|---|---|---|
| `hero-wide.svg/.png` | 1600×900 | mark right, clear space left for a headline |
| `hero-centred.svg/.png` | 1600×900 | mark centred |
| `hero-dark.svg/.png` | 1600×900 | ink field, uses the **flat** mark (outlined mark loses its outline on ink) |
| `og-image.svg/.png` | 1200×630 | social preview |
| `hero-square.svg/.png` | 1080×1080 | IG / square slots |
| `*-guide.svg` | | same layouts with the type-safe area drawn as a dashed orange rect |

No text is baked into any of them. The type-safe boxes in `make_hero.py` `LAYOUTS` are where
a headline goes.

---

## 3. Commands

```bash
cd /scripts/duckgoesquack
VENV=~/.venvs/dgq/bin/python        # has PIL, numpy, scipy, vtracer, cairosvg

# regenerate the web colour variations of the winner (colour only, transparent)
$VENV make_web_variations.py

# draft sweep / finals (routes A–I, palettes, seeds)
python3 queue_variations.py --stage draft --routes A B C --seeds 3 --out out/_x
python3 queue_variations.py --stage final --routes C --seeds 4 --out out/_y
python3 queue_variations.py --dry-run ...      # print the matrix without queuing

# raster -> editable SVG (quantise to brand colours -> vtracer -> snap fills -> viewBox)
$VENV to_svg.py IMAGE.png --out out/x.svg --background cream \
      --seam 2 --smooth 5 --corner 110 --splice 80 [--drop-outline] [--preview]

# line-weight audit (ratio < 1.10 reads as even)
./check_line_weight.py IMAGE.png --sort

# regenerate the mascot sheet from the mark (no GPU needed)
$VENV make_mascot_svg.py

# regenerate the hero set
$VENV make_hero.py --guides

# contact sheets
python3 make_sheets.py DIR
```

`make_mascot.py` is the **generation** route (ComfyUI). It produced the 24 Qwen renders that
were ultimately rejected. Kept for reference; `make_mascot_svg.py` is the one that matters.

---

## 4. Environment

- **GPU:** AMD Radeon AI PRO R9700, 31 GB VRAM, ROCm 7.14
- **ComfyUI:** `127.0.0.1:8188`, output `/home/adam/ComfyUI-Shared/output`, models `/home/adam/ComfyUI-Shared/models/`
- **venv:** `~/.venvs/dgq` — must live in `$HOME`, `/scripts` is a network mount that rejects symlinks
- Working models: **Z-Image Turbo** (drafts, ~10 s) and **Qwen-Image 2.1 int8** (finals, ~30–50 s)

Graph definitions live in `queue_variations.py::graph_zimage` / `graph_qwen`. Exact node
chains and the Qwen `ManualSigmas` list are in those functions and in `LEARNINGS.md`.

---

## 5. Next steps, in priority order

1. **Hand-tune the open bill** (`make_mascot_svg.py::BILL_OPEN`). It's a geometric wedge —
   clear, one solid shape, no outline — but flatter and more angular than the mark's organic
   closed bill. Five alternatives were tested (see `out/_bill_variants*.png`); this was the
   best of them. A hand-drawn curve matching the closed bill's silhouette would beat it.
2. **Set real type.** Take `out/hero/hero-wide-guide.svg`, use the dashed box as the headline
   area. This is the last thing between the hero set and a shipped page.
3. **Differentiate e2 / e5.** They differ only by brow height (raised vs pressed low). Fine on
   the sheet, possibly confusable in the wild.
4. **Optional: more expressions.** The primitives make surprised / thinking / wink cheap —
   add a tuple to `EXPRESSIONS` in `make_mascot_svg.py` and rerun.
5. **Optional: podcast art upscale.** Apple/Spotify want 1400–3000 px. The mark is a **vector**,
   so just render `svg2png(url='out/dgq-mark.svg', output_width=3000)` — no upscaler needed.
   `4x-UltraSharp` is installed if a raster ever needs it.
6. **Optional: social banner variants** (16:9 wide, 9:16 vertical) once type is locked.
7. **Housekeeping:** scratch dirs `out/_mascot_v1`, `_mascot_counter`, `_mascot_solid`,
   `_mascot_qwen`, `_mascot_qwen2` (~60 MB) and `out/_cmp_*.png`, `out/_bill_variants*.png`,
   `out/_decision.png` are all dead ends. Safe to delete. `out/WINNER/` is **not** —
   it is the deliverable.
8. **Optional: mascot colour variations.** `out/WINNER/colours/` covers the mark only.
   `out/mascot/e1-smug.svg` (and the other five expressions) could be run through the
   same fill-substitution treatment if the page uses the mascot on dark grounds.

---

## 6. The one idea worth keeping in mind

A character sheet is a **spec**, not an illustration: its whole value is that the head is
provably the same in every cell. Diffusion cannot deliver that — 24 Qwen renders produced 24
near-identical ducks with different outline weights, proportions and bill shapes, and none
was on-model with the mark.

The fix was to notice that **the mark already is the duck head**. `dgq-mark.svg` decomposes
into exactly the right parts:

| Path | Role |
|---|---|
| `shape-1` yellow, 86 nodes | head fill — **locked** |
| `shape-3` ink, 158 nodes | heavy outline — **locked** |
| `shape-2` orange, 32 nodes | bill — swapped closed / open |
| `shape-4` ink, 23 nodes | eye + brow — replaced per expression |

Copy `shape-1` + `shape-3` byte-for-byte into every cell, author only the face. That is why
the sheet is now provably consistent. If asked for more expressions later, extend this — do
not go back to generation.

Full technical gotchas in `LEARNINGS.md`.
