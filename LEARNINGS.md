# www.adfrad.com migration — technical learnings

Reference material, not resume state. Resume state is in `HANDOFF.md`.
Sections §1–§5 are **imported verbatim in substance** from the DuckGoesQuack
project (`/scripts/duckgoesquack/LEARNINGS.md`) on 2026-12-26 — they apply
here because this project reuses the same image pipeline and the same host
environment. New local findings go in §6+.

---

## 1. ComfyUI on this ROCm/AMD box (imported)

| Finding | Detail |
|---|---|
| **`qwen_image_2512_fp8_e4m3fn` renders solid black.** | Do not use. The fp8 model collapses on ROCm — not a prompt problem. |
| **The 2512 Lightning LoRA on top of it produces noise.** | Same root cause. |
| **Qwen-Image 2.1 int8 works**, but only via `ManualSigmas` + `CFGGuider`. | Plain `KSampler` does not reproduce the template. Chain: `UNETLoader(qwen_image_2.1_int8_convrot)` → `CLIPLoader(qwen3vl_8b_int8_convrot, type=qwen_image)` → `VAELoader(qwen_image_2.1_vae_bf16)` → `CFGGuider(cfg=1.0)` → `KSamplerSelect(euler)` → `ManualSigmas("1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0")` → `RandomNoise` → `SamplerCustomAdvanced`. |
| **Qwen int8 max stable size is 1328 px.** | At 2048 it silently emits noise. Sanity-check every batch by distinct-colour count (>30 000 = noise, <8 = blank). |
| **Always `POST /free` before a run.** | ComfyUI's `--cache-ram` corrupts the model cache after model swaps → silent noise. If a batch comes out as noise, suspect this first. |
| **Z-Image Turbo graph** | `UNETLoader(z_image_turbo_bf16)` → `CLIPLoader(qwen_3_4b, type=lumina2)` → `VAELoader(ae)` → `ModelSamplingAuraFlow(shift=3.0)` → `KSampler(steps=8, cfg=1.0, res_multistep/simple)`. 1024 px, ~10 s. |
| **Diffusion cannot make a character sheet / logo system.** | 24 seeds = 24 near-identical-but-off-model variants. If on-model consistency matters, build from the winner's vector paths (duckgoesquack's core insight), don't re-generate. |
| **Prompt-kit lesson:** enumerate constraints literally. | "Every black line has EXACTLY THE SAME THICKNESS: …" achieved ratio 1.07 vs 0.70 for a vague ask. Vague asks don't move the needle. |

Reference scripts to copy from: `/scripts/duckgoesquack/queue_variations.py`
(batch queue + sanity), `to_svg.py` (raster→brand-quantised SVG),
`make_web_variations.py` (colour variants with byte-identical geometry),
`check_line_weight.py` (line-weight audit).

## 2. `to_svg.py` raster→SVG traps (imported)

These are the nasty ones: the SVG still rendered, just *wrong*.

1. **int16 overflow in colour distance** — squared channel diffs reach ~180 000
   and overflow int16. Use int32.
2. **Antialias seams become a colour** — grow the ink mask N px into neighbours
   (`--seam 2`) or outlines get eaten.
3. **Palette indices must be resolved by colour name, never position.**
4. **Ink must *claim* the ground it grows into** — a naive fallback hands the
   stripped pixels straight back.
5. **vtracer stacks colour layers largest-first** — force paint order
   (background → fills → outlines) with `reorder_layers()`.
6. **Prune transparency before colour-snapping** — the magenta sentinel's
   nearest brand colour may be a real fill.
7. **Regex traps:** `d="` matches inside `id="shape-1"` (use `(?<![a-zA-Z])d="`);
   cutting an SVG at the first `>` hits the XML declaration.
8. **Quantise before tracing.** Raw PNG antialiasing makes vtracer invent
   colours. Snap to the palette first → clean 4–6 path SVGs.
9. Tuned knobs: `--seam 2 --smooth 5 --corner 110 --splice 80`.

## 3. Verification methods worth reusing (imported)

| Check | How |
|---|---|
| Line-weight evenness | `check_line_weight.py IMG --sort`; ratio <1.10 reads even |
| Noise/blank render | distinct-colour count |
| Head identical across sheet cells | md5 the `<g id="head">` group per file |
| Small-size legibility | render at 40/96/128 px |
| **Measurement trap** | preview PNGs may be scaled vs the SVG viewBox — always measure at native viewBox scale, never off a preview |

## 4. Cloudflare Pages gotchas (imported from the duckgoesquack *site* repo)

- `path_includes: []` ⇒ **every git build silently skipped**. Correct value
  `["*"]`. Empty collections are not neutral when a CLI forces a field the API
  treats as optional.
- No `404.html` ⇒ unmatched paths return home with **200**. Status codes lie
  once a fallback page exists; compare the body.
- Pages strips `.html` with a 308, no switch ⇒ canonicals/sitemap must be
  extensionless; internal links may stay `.html` for local `http.server`.
- Build command should **stage by exclusion**, never a hand-written list —
  a root-level `robots.txt`/`sitemap.xml`/`_headers` added later must not be
  silently dropped from the deploy.
- `_headers` matches on **path, never hostname** — a `noindex` for a staging
  host also hits production. Same for `*.pages.dev`.
- Custom hostname order: attach the domain to the Pages project **first**,
  then add the DNS record; reverse gives 522.
- A custom domain on **external DNS always serves the production branch**;
  branch aliases need proxied Cloudflare records.
- Apex on external DNS needs CNAME flattening ⇒ Cloudflare DNS. Subdomains are
  just a CNAME, any DNS host. (Relevant here: `adfrad.com` apex is a Squarespace
  forward at Google Domains.)
- `cf` cannot create the GitHub App installation link — dashboard only.
- `cf` OAuth token expires same-day on this box (no keyring); expect re-login.
- Pages detects `functions/` from the **source** root, independent of
  `destination_dir`.

## 5. Environment gotchas (imported)

- `/scripts` is a network mount and **rejects symlinks** — venvs must live in
  `$HOME` (`~/.venvs/dgq`).
- `nohup … > out/x.log` can appear to fail on first `tail` — the file appears a
  beat late. Check before assuming the job died.
- `PIL.Image.getchannel('A') == 0` returns a bool, not an array — wrap in
  `np.asarray()`.
- numpy bools fail `is True` identity tests — cast with `bool()`.
- Headless Chrome defaults to `prefers-reduced-motion: reduce` — test both.
- Local resolver caches stale DNS after record changes; trust the
  **authoritative** `dig`; `resolvectl flush-caches`.

## 6. Local findings (this project)

- **Qwen-Image 2.1 int8 renders short lowercase words reliably** — `adfrad`
  spelled correctly in 60/60 renders (drafts + finals). The duckgoesquack
  "never generate text" rule is word-specific, not absolute; still spell-check
  every render by eye (contact sheets make it fast).
- Wordmark vectorising (see `experiments/adfrad-logo/vectorize_wordmark.py`):
  - vtracer stacked output = ground path first, then fills, then bg-coloured
    counter blobs. Drop path 0, merge everything into ONE `fill-rule="evenodd"`
    path → counters become transparent holes. No bw mode in this vtracer build
    (`cfg.bw` read-only); call `cfg.convert_file(in, out)`.
  - Identifying the ground by path-string length is wrong (a full-canvas rect
    is a tiny path); by raw `d` numbers is wrong (relative curves = deltas).
    Use stacked order + fill-colour assertion.
  - IoU audits must compare in matching coordinates — a cropped viewBox
    stretched over the full-canvas mask reads 0.08 for a perfect trace.
- Blogger URL anatomy: `…/img/b/<ns>/<UPLOAD-ID>/<sSIZE>/name` — the upload-id
    is its own segment; group size variants on it, not on the namespace.
- ComfyUI on this box is NOT auto-started. Launch with
  `/home/adam/ComfyUI-Installs/ComfyUI/start-comfyui.sh --listen 127.0.0.1 --port 8188`
  — the launcher carries the ROCm 7.14 idle-spin LD_PRELOAD fix and the shared
  model-paths YAML. Qwen int8 1152×640 ≈ 10 s, 1328×768 ≈ 15 s.
- `www.adfrad.com` is Blogger: the Atom feed
  (`/feeds/posts/default?alt=json`) carries full post HTML bodies, so a
  migration needs no HTML scraping. `max-results=150` returned all 74 in one
  call; check `openSearch$totalResults` vs entries returned to prove no
  truncation.
- The comments feed returns the plaintext string `Comments are hidden from the
  blog.` (not JSON) when comments are off — a JSON parse error there is a
  *finding*, not a bug.
- Image URLs in bodies come in size-variant pairs (`/s1600-h/` + `/s400/` of
  the same upload) — dedupe on the path segment before `/sNNNN/` when
  downloading.
- The apex `adfrad.com` is a Squarespace **forward** (`server: Squarespace`,
  301 → www) while `www` points at Blogger via `ghs.google.com`. The domain's
  nameservers are `ns-cloud-c{1..4}.googledomains.com` (Google Domains).
