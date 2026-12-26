# DuckGoesQuack — technical learnings

Reference material, not resume state. Resume state is in `HANDOFF.md`.
Every one of these cost real time. None are obvious from reading the code.

---

## 1. ComfyUI on this ROCm/AMD box

| Finding | Detail |
|---|---|
| **`qwen_image_2512_fp8_e4m3fn` renders solid black.** | Do not use. Not a prompt problem — the fp8 model collapses on ROCm. |
| **The 2512 Lightning LoRA on top of it produces noise.** | Same root cause. |
| **Qwen-Image 2.1 int8 works**, but only via `ManualSigmas` + `CFGGuider`. | A plain `KSampler` does not reproduce the template. Chain: `UNETLoader(qwen_image_2.1_int8_convrot)` → `CLIPLoader(qwen3vl_8b_int8_convrot, type=qwen_image)` → `VAELoader(qwen_image_2.1_vae_bf16)` → `CFGGuider(cfg=1.0)` → `KSamplerSelect(euler)` → `ManualSigmas("1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0")` → `RandomNoise` → `SamplerCustomAdvanced`. |
| **Qwen int8 max stable size is 1328 px.** | At 2048 it silently emits noise. `sanity()` in `queue_variations.py` exists because a whole batch of 2048 failures looked "successful" — it counts distinct colours: >30 000 = noise, <8 = blank. |
| **Always `POST /free` before a run.** | ComfyUI's `--cache-ram` corrupted the model cache after model swaps and produced silent noise. `free_memory()` is called before every batch in both `queue_variations.py` and `make_mascot.py`. If a batch comes out as noise, suspect this first. |
| **Z-Image Turbo graph** | `UNETLoader(z_image_turbo_bf16)` → `CLIPLoader(qwen_3_4b, type=lumina2)` → `VAELoader(ae)` → `ModelSamplingAuraFlow(shift=3.0)` → `KSampler(steps=8, cfg=1.0, res_multistep/simple)`. 1024 px, ~10 s. |

---

## 2. `to_svg.py` — bugs that produced plausible-but-wrong output

These are the nasty ones: the SVG still rendered, it just rendered *wrong*.

1. **int16 overflow in colour distance.** Squared channel differences reach ~180 000 and
   overflow int16's 32 767 ceiling. Every pixel snapped to a near-random palette entry,
   producing colour-swapped SVGs. **Use int32.**
2. **Antialias seams become a colour.** The source has a 1px blend (`#BBA938`) between the
   black outline and the yellow. Quantisation snapped it to yellow, eating a pixel into the
   black and leaving a bright hairline on the outline's inner edge. Fixed by `--seam N`:
   the ink mask grows N px into every neighbour.
3. **`BRAND` order is `cream, ink, yellow, orange` — not ink first.** The seam code hardcoded
   index 0 as ink, so `--seam` was dilating the *cream background* into everything. Indices
   must be resolved by colour name, never position.
4. **The seam fix undid itself.** The fallback `out[out == -1] = idx[out == -1]` handed the
   pixels just stripped from yellow straight back. Ink must *claim* the ground it grows into.
5. **vtracer stacks colour layers largest-area-first**, so the yellow body can paint over the
   ink outline and its spline overshoot reads as a fringe. Fixed by `reorder_layers()`, which
   forces paint order cream → yellow → orange → ink.
6. **Transparency must be pruned before colour-snapping.** Transparent pixels become a magenta
   sentinel; magenta's nearest brand colour is *yellow*, so snapping first silently turned the
   background yellow. Drop the sentinel paths first.
7. **Path-dropping with a naive split swallowed `</svg>`**, producing a file that parsed as
   empty. `PATH_RE` matches whole `<path>` elements only.
8. **`id="shape-1"` contains `d="`.** A regex for `d="` matches inside `id="`. Use
   `(?<![a-zA-Z])d="`. Same class of bug bit `make_hero.py`: cutting the SVG at the first `>`
   hits the XML declaration and drops `<g id="head">` while leaving its `</g>`.
9. **Judging a ring from a path's `d` string is unreliable** — relative curve commands make the
   numbers deltas, not coordinates. Ring removal (`--drop-outline`) works on the raster
   *before* tracing, via scipy connected components: ink regions ≥3% of canvas go, small ones
   (eye, brow) stay.
10. **Quantise before tracing.** Raw PNG antialiasing makes vtracer invent colours. Snap to the
    four brand colours first and you get clean 4–6 path SVGs.

### Useful knobs
`--seam 2 --smooth 5 --corner 110 --splice 80` is the tuned set. `--smooth` is a morphological
close-then-open per colour mask; it took the bill from 46 curve nodes to 34 and removed the
stair-stepping. vtracer's own smoothing cannot fix bumps that are already in the raster.

---

## 3. Diffusion findings

- **Z-Image ignores "the bill has no outline"** — 12/12 renders put it back. Same for
  "one eye only". Don't fight it in the prompt; either adopt the outline as house style or
  fix it in the vector editor.
- **Qwen-Image 2.1 int8 follows instructions far better** — one eye, flat bill, real
  expressions, correct palette. It is the right finals model. But it dropped the D's counter
  in 6/6 and put the head at a different scale in every cell.
- **Generation cannot make a character sheet.** Nothing ties cell 3 to cell 1. 24 seeds = 24
  near-identical ducks, none on-model with the mark. This is a category error, not a quality
  gap — more seeds will not fix it.
- **Prompt-kit lesson:** enumerate the constraint. "Every black line has EXACTLY THE SAME
  THICKNESS: outer edge, inner counter, bill outline, eyebrow bar" achieved a left/right line
  weight ratio of 1.07–1.08, versus 0.70 on the original reference. Vague asks ("even line
  weight") do not move the needle.

---

## 4. Verification methods worth reusing

| Check | How |
|---|---|
| **Line weight evenness** | `./check_line_weight.py IMG --sort` — left-vs-right ink thickness ratio; <1.10 reads as even. |
| **Noise / blank render** | `queue_variations.py::sanity()` — distinct-colour count. |
| **Yellow fringe on the outline** | Render on grey, count yellow pixels adjacent to the background and not adjacent to ink. Returns 0 for a clean mark. |
| **Head identical across sheet cells** | md5 the `<g id="head">` group per file; expect exactly 1 distinct hash. |
| **Small-size legibility** | Render at 40 / 96 / 128 px. Expressions need ≥96 px; the plain mark survives 40 px. |

**Measurement trap that burned a whole diagnosis:** preview PNGs render at 800 px while the
SVG viewBox is 1024. Scanline coordinates taken from a preview are scaled by 0.78 and will
make you "find" defects that aren't there. Always measure at native viewBox scale.

---

## 5. Environment gotchas

- `/scripts` is a network mount and **rejects symlinks** — venvs must go in `$HOME`
  (`~/.venvs/dgq`).
- `nohup ... > out/x.log` can appear to fail on first `tail` — the file appears a beat late.
  Check before assuming the job died.
- `PIL.Image.getchannel('A') == 0` returns a bool, not an array — wrap in `np.asarray()`.
- numpy bools fail `is True` identity tests — cast with `bool()` before identity comparison.
