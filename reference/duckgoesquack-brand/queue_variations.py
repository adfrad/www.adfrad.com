#!/usr/bin/env python3
"""
DuckGoesQuack brand variation generator for local ComfyUI.

Expands the prompt kit (6 concept routes x 3 variations x 4 colour lockups) into
a matrix of jobs, builds an API-format workflow for each, queues them on
ComfyUI's /prompt endpoint, waits, and copies the results into ./out/.

Stdlib only. Requires a running ComfyUI on http://127.0.0.1:8188.

    ./queue_variations.py --dry-run                 # print the matrix, queue nothing
    ./queue_variations.py --stage draft             # Z-Image Turbo, 1024px, everything
    ./queue_variations.py --stage draft --routes A B
    ./queue_variations.py --stage final --routes B  # Qwen-Image 2512, 2048px
    ./queue_variations.py --stage final --routes B --inversions yellow-on-cream
    ./queue_variations.py --list-models
"""
from __future__ import annotations

import argparse
import itertools
import json
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

SERVER = "http://127.0.0.1:8188"
OUT_DIR = Path(__file__).resolve().parent / "out"

# ---------------------------------------------------------------- palette ----
# Four roles only, which is what keeps the model from inventing extra colours:
#   bg     the flat field
#   body   the duck / main mark silhouette
#   bill   the bill, always orange
#   detail eyes, brows, and any small dot or bar
# The lockup name describes body-on-bg.
PALETTES = {
    "yellow-on-cream": dict(
        bg="#F7F3EA", bgname="warm cream",
        body="#FFC61A", bodyname="duck yellow",
        bill="#FF7A1C", billname="orange",
        detail="#12100E", detailname="near-black ink"),
    "yellow-on-ink": dict(
        bg="#12100E", bgname="near-black ink",
        body="#FFC61A", bodyname="duck yellow",
        bill="#FF7A1C", billname="orange",
        detail="#F7F3EA", detailname="warm cream"),
    "ink-on-yellow": dict(
        bg="#FFC61A", bgname="duck yellow",
        body="#12100E", bodyname="near-black ink",
        bill="#FF7A1C", billname="orange",
        detail="#FFC61A", detailname="duck yellow"),
    "cream-on-ink": dict(
        bg="#12100E", bgname="near-black ink",
        body="#F7F3EA", bodyname="warm cream",
        bill="#FF7A1C", billname="orange",
        detail="#12100E", detailname="near-black ink"),
}

# ---------------------------------------------------------------- routes -----
# Each route: slug, the concept paragraph, and 3 variation suffixes.
ROUTES = [
    (
        "A", "quack-bubble",
        "CONCEPT: A single speech bubble whose tail is a duck bill. The bubble body is a "
        "rounded duck-head circle; where the bubble tail would be, a two-step duck bill juts "
        "out and doubles as the pointer. One small dot eye. The whole mark reads as both 'a "
        "duck' and 'a quote bubble' at the same glance. Extremely reduced, iconic, "
        "chat-app-emoji simplicity.",
        [
            ("v1", "the bill is open, a clean wedge-shaped gap in it, as if mid-quack"),
            ("v2", "the bill is closed and flat, the eye half-lidded and sly"),
            ("v3", "inside the bubble sits a tiny reduced duck head, a mark within a mark"),
        ],
    ),
    (
        "B", "one-eyebrow-up",
        "CONCEPT: Minimal duck head built from three shapes: a large circle for the head, one "
        "wide flat horizontal oval bill, and one raised straight bar for a single cocked "
        "eyebrow above a half-lidded eye. The raised brow is the entire personality: dry, sly, "
        "faintly amused. No beak teeth, no nostrils, no cheek blush, no feathers.",
        [
            ("v1", "one eye half-lidded under a single raised brow bar"),
            ("v2", "both eyes narrowed to two flat horizontal lines, utterly deadpan"),
            ("v3", "raised brow plus an open wedge bill, caught mid-quack"),
        ],
    ),
    (
        "C", "d-on-the-bill",
        "CONCEPT: A bold geometric lettermark: a heavy rounded sans-serif capital letter D in "
        "{detailname} {detail}, with a flat duck bill protruding from its right side at "
        "mid-height, and one round dot eye inside the letter's counter. Reads as a confident "
        "broadcast-network lettermark that happens to have a duck sticking its face out of it. "
        "Very thick, very stable, unmistakably the letter D.",
        [
            ("v1", "the bill protrudes from the right edge of the letter at mid-height"),
            ("v2", "the bill is formed by the letter's own stroke terminal folding forward"),
            ("v3", "the letter sits inside a rounded-square app tile, bill breaking the edge"),
        ],
    ),
    (
        "D", "two-ducks-two-voices",
        "CONCEPT: Two duck profiles facing each other in mirror symmetry, forming a compact "
        "square composition. The left duck has its bill open, a wedge cut from it; the right "
        "duck has its bill closed and one raised brow. The two heads nearly touch at the bills, "
        "leaving a narrow negative-space channel between them. Balanced, heraldic, "
        "pattern-ready.",
        [
            ("v1", "left bill open, right bill closed with a raised brow"),
            ("v2", "both ducks the same solid colour, distinguished only by open and closed bills"),
            ("v3", "the mirrored pair tiled as a seamless repeating pattern filling the square"),
        ],
    ),
    (
        "E", "sound-quack",
        "CONCEPT: A duck in profile whose body is built from three concentric quarter-arcs of "
        "decreasing thickness, like broadcast or volume-level waves; the head is a solid circle "
        "with one dot eye and a small bill. The tail end of the duck dissolves into the arcs, so "
        "the animal reads as a signal being transmitted. Witty, technical, clean.",
        [
            ("v1", "the three arcs form the body and tail behind the head"),
            ("v2", "the arcs radiate forward out of the open bill, the quack as sound"),
            ("v3", "the whole duck sits inside a rounded-square tile, arcs bleeding to the edge"),
        ],
    ),
    (
        "F", "mid-quack-typographic",
        "CONCEPT: A horizontal mark that reads like a chunky logotype but is pure abstract "
        "shape: a row of heavy rounded rectangles and circles of slightly varying height, like "
        "abstract letter blocks, where the final block is a duck head with an open bill, so the "
        "last shape quacks. Flat, architectural, deadpan. Absolutely no real letters, numbers, "
        "or glyphs anywhere in the image.",
        [
            ("v1", "five blocks in a row, the last one a duck head with an open bill"),
            ("v2", "the blocks stacked in two rows, the duck head ending the second row"),
            ("v3", "the block row followed by a single detached round dot, a full stop as a quack beat"),
        ],
    ),
    (
        "G", "d-quacking",
        "CONCEPT: A bold geometric lettermark: a heavy SOLID rounded sans-serif capital letter D "
        "in {detailname} {detail}. The letter D itself IS the duck's head: do not draw a duck "
        "body, a wing, a neck, a tail, or any separate duck shape inside or behind the letter. "
        "Inside the letter's counter there is exactly one round duck eye filled {bodyname} "
        "{body}, with a single raised angled eyebrow bar above it in {detailname} {detail}, "
        "giving a smug, opinionated, slightly unimpressed look. A flat duck bill protrudes from "
        "the right edge of the letter at mid-height, and the bill is OPEN: split into an upper "
        "and a lower half with a clear wedge of gap between them, caught mid-quack. Nothing else "
        "appears in the image. Very thick, very stable, unmistakably the letter D.",
        [
            ("v1", "one raised angled eyebrow above a half-lidded eye in the counter, the "
                   "protruding bill open as a clean wedge"),
            ("v2", "the brow angled down toward the bill for a sly look, the bill open wide, "
                   "with two short arc lines radiating forward from the gap to show sound"),
            ("v3", "the brow raised high and the open bill tilted slightly upward, as if "
                   "quacking loudly"),
        ],
    ),
    (
        "H", "d-even-line",
        "CONCEPT: A bold rounded capital letter D that IS a duck's head. The letter is filled "
        "duck yellow with a uniform ink outline of one constant weight running all the way around "
        "its outer edge and all the way around its inner counter, the two weights identical. The "
        "counter stays a real open hole. Inside the counter: one round ink eye, and above it a "
        "straight ink eyebrow bar of constant width, angled down toward the bill for a smug, "
        "opinionated look. A duck bill protrudes from the right edge of the letter at mid-height "
        "and is OPEN, split into an upper and lower half with a clear wedge of gap between them, "
        "caught mid-quack. Do not draw a duck body, wing, neck or tail, and do not draw a second "
        "letter behind this one. Unmistakably the letter D.",
        [
            ("v1", "the uniform ink outline continues around the open bill as well, so every "
                   "edge in the image shares one identical stroke weight"),
            ("v2", "every shape keeps the uniform ink outline EXCEPT the bill: the bill is a "
                   "pure flat orange fill with no outline at all, its edge defined only by its "
                   "own silhouette"),
            ("v3", "the outline is uniform everywhere, and the open bill is tilted slightly "
                   "upward with the gap between its two halves clearly visible"),
        ],
    ),
    (
        "I", "d-balanced-line",
        "CONCEPT: A bold rounded capital letter D that IS a duck's head. The letter is filled "
        "duck yellow and enclosed by a heavy uniform ink monoline that keeps one identical "
        "thickness all the way around its outer edge and all the way around its inner counter. "
        "The counter is a clean open hole. Inside the counter: one round ink eye, and above it a "
        "straight ink eyebrow bar of that same constant width, angled down toward the bill for a "
        "smug, opinionated look. A simple CLOSED flat orange duck bill protrudes from the right "
        "edge of the letter at mid-height: one solid shape, mouth shut, no gap and no mouth line. "
        "Do not draw a duck body, wing, neck or tail, and do not draw a second letter behind "
        "this one. Unmistakably the letter D.",
        [
            ("v1", "one identical monoline weight on every edge in the image, and the bill "
                   "carries that same monoline outline as the letter"),
            ("v2", "every line is the same weight except the bill, which has NO outline at all: "
                   "the bill is a pure flat orange silhouette whose edge is defined only by its "
                   "own shape"),
            ("v3", "the bill outline is deliberately double weight, twice as thick as every "
                   "other line, while the letter, counter, eye and eyebrow all share one "
                   "identical weight"),
        ],
    ),
]

# Lettermark routes are the only ones allowed real letterforms.
LETTER_ROUTES = {"C", "G", "H", "I"}

# Route H wants a uniform OUTLINE style, which contradicts the default "no strokes at all".
STYLE_OUTLINE = (
    "Flat vector logo, geometric minimal, built from a few simple closed shapes. Every shape is "
    "a solid flat fill enclosed by a single ink outline of ONE CONSTANT STROKE WEIGHT: the "
    "outline must be exactly the same thickness everywhere it appears, with no tapering, no "
    "calligraphic thick-thin variation, no wobble, and no place where the line dies out or stops. "
    "The eyebrow is a straight bar of constant width, never a tapered brush stroke. "
    "Exactly four colours in the whole image: a flat {bgname} background field, hex {bg}; the "
    "mark's main body filled {bodyname} {body}; the duck bill filled {billname} {bill}; and all "
    "outlines, the eye and the eyebrow in {detailname} {detail}. Use no other colour, in "
    "particular no white and no grey. No shading, no gradients, no highlights, no shadows, no "
    "texture, no feather detail, no 3D, no photorealism. One single mark, centered, filling "
    "about 75 percent of the canvas on a plain empty background. Square 1:1 composition, app-icon "
    "safe, legible at 24 by 24 pixels. {text_rule} No watermark."
)

# Route I: the only thing that matters is one balanced monoline weight everywhere.
STYLE_BALANCED = (
    "Flat vector logo, geometric minimal, drawn in a strict UNIFORM MONOLINE style. Every black "
    "line in this image has EXACTLY THE SAME THICKNESS, with no exceptions: the outline of the "
    "letter's outer edge, the outline of the letter's inner counter, the outline of the bill, and "
    "the eyebrow bar are all one identical weight. The straight left edge, the top edge, the "
    "bottom edge and the curved right side of the letter all carry that same weight: the line "
    "must not thin out, go hairline, or disappear anywhere, and above all it must not thin out on "
    "the curve. The line is a heavy monoline, roughly one twelfth of the letter's height, with "
    "rounded joins. No tapered strokes, no calligraphic thick-thin variation, no line that fades "
    "or stops partway, no outline that is heavy on one side of a shape and light on the other. "
    "Exactly four colours in the whole image: a flat warm cream background field, hex #F7F3EA; "
    "the letter filled duck yellow #FFC61A; the bill filled orange #FF7A1C; and every line, the "
    "eye and the eyebrow in near-black ink #12100E. Use no other colour, in particular no white "
    "and no grey. Flat solid fills only: no gradients, no shading, no highlights, no shadows, no "
    "texture, no 3D, no photorealism. One single mark, centered, filling about 75 percent of the "
    "canvas on a plain empty background. Square 1:1 composition, app-icon safe, legible at 24 by "
    "24 pixels. {text_rule} No watermark."
)

STYLE_FOR = {"H": STYLE_OUTLINE, "I": STYLE_BALANCED}

# Extra negatives for routes whose concept needs something forbidden that the global list allows.
EXTRA_NEG = {
    "G": "duck body, duckling inside the letter, wing, neck, tail, hollow outlined letter, "
         "letter drawn as a stroke only",
    "H": "duck body, wing, neck, tail, second letter behind the mark, tapered brush stroke, "
         "calligraphic stroke, thick thin line contrast, uneven line weight, broken outline, "
         "partial outline, outline that fades out",
    "I": "uneven line weight, thick thin contrast, tapered stroke, calligraphic stroke, brush "
         "stroke, line that thins on the curve, hairline outline, broken outline, outline that "
         "stops partway, white patch, white hole in the letter, grey, second letter behind the "
         "mark, duck body, wing, neck, tail, open bill, gap in the bill",
}

# ------------------------------------------------------------ style blocks --
STYLE = (
    "Flat vector logo in the style of a modern tech brand mark: geometric minimal, built from a "
    "few simple closed shapes (circles, ovals, single smooth bezier curves). Every shape is a "
    "SOLID FLAT FILL and its own edge defines the form. Absolutely no outline strokes, no "
    "keylines, no borders drawn around shapes, no strokes at all. No shading, no gradients, no "
    "highlights, no shadows, no texture, no feather detail, no 3D, no photorealism. "
    "Exactly four colours in the whole image: a flat {bgname} background field, hex {bg}; the "
    "mark's main body shapes filled {bodyname} {body}; the duck bill filled {billname} {bill}; "
    "and small details such as the eye dot and eyebrow filled {detailname} {detail}. Use no "
    "other colour, in particular no white and no grey. "
    "One single mark, centered, occupying about 70 percent of the canvas, on a plain empty "
    "background with nothing else in it. The mark is a pure flat silhouette: no shine mark, no "
    "glossy highlight, no reflection, no specular dot, no ring or circle drawn around the head, "
    "and no thin line details such as a wing outline. Square 1:1 composition, app-icon safe, "
    "must stay legible at 24 by 24 pixels. {text_rule} No watermark."
)

# Route C is a lettermark, so it is the one place real letterforms are allowed.
NO_TEXT = "No text, no letters, no numbers, no wordmark."
LETTER_OK = ("The only letterform allowed is the single capital letter D described below; "
             "no other letters, words or numbers anywhere.")

NEGATIVE = (
    "outline, keyline, stroke around shape, black border around shapes, white shape, grey, "
    "extra colours, text, letters, typography, wordmark, gradient, drop shadow, bevel, emboss, "
    "glow, 3d render, clay, photograph, feathers, feather texture, noise, grain, clutter, "
    "multiple overlapping elements, realistic duck, water, pond, landscape, watermark, "
    "signature, border, frame, picture frame, background scenery, "
    "shine, glossy highlight, reflection, specular highlight, white dot highlight, "
    "ring around head, circle outline, wing outline, thin line detail, rounded tile with border"
)

# ---------------------------------------------------------------- models -----
# Each entry is a function of nothing returning (graph_nodes_dict, id_of_sampler).
def graph_zimage(pos: str, neg: str, seed: int, size: int, prefix: str) -> dict:
    """Z-Image Turbo: 6B, 8 steps, ~seconds per image. Best for the draft sweep."""
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {"class_type": "ModelSamplingAuraFlow", "inputs": {"shift": 3.0, "model": ["1", 0]}},
        "8": {"class_type": "EmptySD3LatentImage", "inputs": {"width": size, "height": size, "batch_size": 1}},
        "9": {"class_type": "KSampler", "inputs": {
            "model": ["7", 0], "positive": ["4", 0], "negative": ["6", 0], "latent_image": ["8", 0],
            "seed": seed, "steps": 8, "cfg": 1.0, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1.0}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
        "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": f"duckgoesquack/{prefix}"}},
    }


def graph_qwen(pos: str, neg: str, seed: int, size: int, prefix: str) -> dict:
    """Qwen-Image 2.1 (int8 convrot) — the finals model.

    NOTE: qwen_image_2512_fp8_e4m3fn renders solid black on this ROCm/AMD box, and the
    Qwen-Image-2512-Lightning LoRA on top of it produces noise. This int8 2.1 set is the one
    that actually works here, and it needs the ManualSigmas + CFGGuider path from the official
    Qwen-Image 2.1 template (cfg 1.0, 8 sigmas, euler) rather than a plain KSampler.
    """
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors", "type": "qwen_image"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": size, "height": size, "batch_size": 1}},
        "7": {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0], "cfg": 1.0}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "9": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0"}},
        "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "11": {"class_type": "SamplerCustomAdvanced", "inputs": {
            "noise": ["10", 0], "guider": ["7", 0], "sampler": ["8", 0],
            "latent_image": ["6", 0], "sigmas": ["9", 0]}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": f"duckgoesquack/{prefix}"}},
    }


STAGES = {
    # stage -> (builder, size, label)
    "draft": (graph_zimage, 1024, "Z-Image Turbo"),
    "final": (graph_qwen, 1328, "Qwen-Image 2.1 int8"),
}

# ------------------------------------------------------------------- api -----
def free_memory() -> None:
    """Unload cached models before a run.

    Repeated model swapping corrupts ComfyUI's --cache-ram weights on this box: a long mixed
    session started returning pure noise in ~6s per render while still reporting "success".
    Unloading first restores correct output.
    """
    try:
        req = urllib.request.Request(
            f"{SERVER}/free", data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=60)
    except Exception as e:  # not fatal: older builds may lack the endpoint
        print(f"note: could not free model cache ({e})", file=sys.stderr)


def post_prompt(graph: dict, client_id: str) -> str:
    body = json.dumps({"prompt": graph, "client_id": client_id}).encode()
    req = urllib.request.Request(
        f"{SERVER}/prompt", data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["prompt_id"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise SystemExit(f"ComfyUI rejected the workflow ({e.code}):\n{detail[:2000]}")


def wait(prompt_id: str, timeout: int = 900) -> dict:
    start = time.time()
    while time.time() - start < timeout:
        with urllib.request.urlopen(f"{SERVER}/history/{prompt_id}", timeout=30) as r:
            hist = json.load(r)
        if prompt_id in hist:
            rec = hist[prompt_id]
            status = rec.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"job {prompt_id[:8]} errored: "
                                   f"{json.dumps(rec.get('status'))[:600]}")
            if rec.get("outputs"):
                return rec
        time.sleep(1.0)
    raise TimeoutError(f"job {prompt_id[:8]} timed out after {timeout}s")


def sanity(path: Path):
    """Reject collapsed renders without looking at them.

    A flat vector logo has few distinct colours; noise has millions and black has almost none.
    This caught a whole batch of 2048px int8 failures that otherwise looked "successful".
    """
    try:
        from PIL import Image
    except ImportError:
        return True, "pill-missing"
    with Image.open(path) as im:
        im = im.convert("RGB")
        n = len(im.getcolors(maxcolors=1_000_000) or [])
    if n > 30_000:
        return False, f"noise? {n} distinct colours"
    if n < 8:
        return False, f"blank? only {n} distinct colours"
    return True, f"{n} colours"


def collect(rec: dict, dest_dir: Path, out_root: Path) -> list[Path]:
    """Copy every image a finished job produced into dest_dir."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for node_out in rec.get("outputs", {}).values():
        for img in node_out.get("images", []):
            src = out_root / img.get("subfolder", "") / img["filename"]
            if src.exists():
                dest = dest_dir / img["filename"]
                shutil.copy2(src, dest)
                saved.append(dest)
            else:
                print(f"    ! missing on disk: {src}", file=sys.stderr)
    return saved


# ----------------------------------------------------------------- build -----
def build_jobs(args) -> list[dict]:
    routes = {r[0]: r for r in ROUTES}
    chosen = args.routes or list(routes)
    palettes = args.inversions or list(PALETTES)
    jobs = []
    for code in chosen:
        if code not in routes:
            raise SystemExit(f"unknown route {code!r}; choose from {', '.join(routes)}")
        _, slug, concept, variations = routes[code]
        want_v = args.variations or [v[0] for v in variations]
        for (vtag, vdesc), pal_name in itertools.product(variations, palettes):
            if vtag not in want_v:
                continue
            pal = PALETTES[pal_name]
            text_rule = LETTER_OK if code in LETTER_ROUTES else NO_TEXT
            prompt = (STYLE_FOR.get(code, STYLE).format(text_rule=text_rule, **pal) + " " +
                      concept.format(**pal) + " " +
                      "VARIATION: " + vdesc + ".")
            jobs.append({
                "id": f"{code}{vtag}-{pal_name}",
                "route": code, "slug": slug, "vtag": vtag, "palette": pal_name,
                "prompt": prompt,
                "negative": NEGATIVE + ", " + EXTRA_NEG.get(code, ""),
                "seed": (args.seed + len(jobs) * 7919) % (2**63),
            })
    return jobs


# ---------------------------------------------------------------- main -------
def main() -> None:
    global SERVER
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=STAGES, default="draft")
    ap.add_argument("--routes", nargs="*", help="subset of A B C D E F")
    ap.add_argument("--variations", nargs="*", help="subset of v1 v2 v3")
    ap.add_argument("--inversions", nargs="*", choices=list(PALETTES), help="colour lockups")
    ap.add_argument("--seeds", type=int, default=1, help="images per concept (different seeds)")
    ap.add_argument("--seed", type=int, default=20251225, help="base seed")
    ap.add_argument("--size", type=int, help="override square size in px")
    ap.add_argument("--limit", type=int, help="queue only the first N jobs (smoke test)")
    ap.add_argument("--dry-run", action="store_true", help="print the matrix and exit")
    ap.add_argument("--server", default=SERVER)
    ap.add_argument("--output-root", default="/home/adam/ComfyUI-Shared/output",
                    help="where ComfyUI writes SaveImage output")
    ap.add_argument("--out", default=str(OUT_DIR), help="local folder to copy results into")
    args = ap.parse_args()

    out_dir = Path(args.out)

    SERVER = args.server

    jobs = build_jobs(args)
    if args.limit:
        jobs = jobs[: args.limit]

    builder, size, label = STAGES[args.stage]
    size = args.size or size

    print(f"stage={args.stage} ({label})  size={size}px  jobs={len(jobs)}")
    if args.dry_run:
        for j in jobs:
            print(f"  {j['id']:<28} seed={j['seed']}")
        print(f"\nsample prompt ({jobs[0]['id']}):\n{jobs[0]['prompt']}\n")
        print(f"total {len(jobs)} images -> {OUT_DIR}/<route>-<slug>/")
        return

    client_id = uuid.uuid4().hex
    free_memory()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_root = Path(args.output_root)
    t0 = time.time()
    done = failed = 0

    for i, j in enumerate(jobs, 1):
        for s in range(args.seeds):
            seed = j["seed"] + s * 104729
            prefix = f"{j['route']}-{j['slug']}/{j['id']}_s{seed}"
            graph = builder(j["prompt"], j["negative"], seed, size, prefix)
            tag = f"[{i}/{len(jobs)}] {j['id']}"
            try:
                pid = post_prompt(graph, client_id)
                print(f"{tag} queued  {pid[:8]}", flush=True)
                rec = wait(pid)
                files = collect(rec, out_dir / f"{j['route']}-{j['slug']}", out_root)
                good = []
                for f in files:
                    ok, why = sanity(f)
                    if ok:
                        good.append(f)
                    else:
                        bad = out_dir / "_rejected"
                        bad.mkdir(exist_ok=True)
                        shutil.move(str(f), bad / f.name)
                        print(f"{tag} REJECTED {f.name}: {why}", file=sys.stderr, flush=True)
                done += len(good)
                print(f"{tag} done    {', '.join(f.name for f in good) or 'NO USABLE OUTPUT'}",
                      flush=True)
            except (RuntimeError, TimeoutError) as e:
                failed += 1
                print(f"{tag} FAILED  {e}", file=sys.stderr, flush=True)

    print(f"\n{done} images in {out_dir}  ({failed} failures, "
          f"{time.time() - t0:.0f}s elapsed)")


if __name__ == "__main__":
    main()
