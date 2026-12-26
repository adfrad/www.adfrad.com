#!/usr/bin/env python3
"""Generate the DuckGoesQuack mascot expression sheet.

One expression per render, then a 3x2 grid composed here in PIL. Asking a diffusion model for
six consistent panels in a single image produces six different ducks; generating six images
from one locked prompt and tiling them keeps the geometry identical.

    python3 make_mascot.py --stage draft                 # Z-Image, ~10s each
    python3 make_mascot.py --stage final --expressions e1 e4
    python3 make_mascot.py --grid-only                   # recompose from what is on disk
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
import uuid
from pathlib import Path

import queue_variations as qv

OUT_DIR = Path("out/_mascot")

# Locked to the winning mark (dgq-mark.svg): a D-shaped yellow head carrying a heavy ink
# outline of constant weight. Draft run 1 tried to give the bill NO outline and Z-Image put it
# back in 12/12, so the outline is now part of the house style on every shape -- which is more
# consistent with the monoline mark anyway. What actually needs forbidding is the extra junk
# the model smuggles in: a second eye, a mouth line, and a darker orange for the lower lobe.
MASCOT_STYLE = (
    "Flat vector mascot character sheet, geometric minimal, matching a lettermark logo. "
    "HEAD GEOMETRY, identical in every image: a duck head shaped exactly like a capital letter "
    "D, a dead-straight vertical left edge and one single continuous semicircular curve on the "
    "right, filled flat duck yellow #FFC61A. "
    "STRICT SIDE PROFILE: exactly ONE eye is visible in the whole image, one solid round ink "
    "dot. There is no second eye, no far-side eye, no extra dot anywhere on the head. "
    "On the right curve, at mid height, a duck bill pointing right, drawn as ONE single solid "
    "flat orange #FF7A1C shape: a rounded upper lobe and a slightly narrower lower lobe joined "
    "into one silhouette. The bill is one flat orange colour from edge to edge with NO mouth "
    "line, NO split between upper and lower lobe, NO darker orange, NO interior line of any "
    "kind. "
    "OUTLINE RULE: the head, the bill and the letter's inner counter are each enclosed by the "
    "SAME heavy near-black ink #12100E outline of ONE CONSTANT STROKE WEIGHT. No shape is left "
    "unoutlined and no shape gets a double outline. "
    "Above the eye, one straight ink eyebrow bar of constant width, never a tapered brush "
    "stroke, never bent into an L or a hook. "
    "FRAMING: head only, no body, no neck, no shoulders, no wings, no feathers, no feet. Head "
    "centered, facing right, filling about 70 percent of the canvas. "
    "Exactly four colours in the whole image and nothing else: a flat warm cream background "
    "field, hex #F7F3EA; the head filled duck yellow #FFC61A; the bill filled orange #FF7A1C; "
    "and every outline, the eye and the eyebrow in near-black ink #12100E. There is no fifth "
    "colour: no darker orange, no brown, no white, no grey. "
    "Flat solid fills only: no gradients, no shading, no highlights, no shadows, no texture, no "
    "3D, no photorealism, no line art, no cel shading. "
    "One single head, centered on a plain empty background. Square 1:1 composition. "
    "No text, no letters, no numbers, no labels, no wordmark, no watermark."
)

# Solid variant: the D keeps its silhouette but the counter is filled in, which frees the
# cheek area for the bill instead of fighting it.
MASCOT_STYLE_SOLID = MASCOT_STYLE.replace(
    "the head, the bill and the letter's inner counter are each enclosed",
    "the head and the bill are each enclosed").replace(
    "right, filled flat duck yellow #FFC61A.",
    "right, filled flat duck yellow #FFC61A as one solid shape with NO hole and NO inner "
    "counter cut out of it.")

# Only this sentence changes between renders. Keep it that way: the less that varies, the more
# the model repeats the geometry.
EXPRESSIONS = [
    ("e1", "smug",
     "EXPRESSION: smug and self-satisfied. There is ONE eye and it is half-lidded: a solid ink "
     "dot cut across the top by a straight horizontal ink lid line. Above it a clear straight "
     "ink eyebrow bar, angled slightly down toward the bill. The bill is tilted a few degrees "
     "up at the tip. The eyebrow bar is present and visible."),
    ("e2", "sly",
     "EXPRESSION: sly and up to something. One straight ink eyebrow bar raised high and angled, "
     "the single eye narrowed into a thin ink lens shape, bill closed and level."),
    ("e3", "deadpan",
     "EXPRESSION: deadpan flat stare, bone dry. The single eye is a wide open round solid ink "
     "dot, and above it ONE perfectly level straight ink eyebrow bar, clearly separated from the "
     "eye and clearly visible. Bill closed and level. Nothing else changes."),
    ("e4", "quacking",
     "EXPRESSION: mid-quack, caught mid-call. The bill is open into a wide solid orange wedge "
     "pointing right, the upper lobe tilted up and the lower lobe tilted down, the whole open "
     "bill still ONE flat solid orange #FF7A1C shape with no dark interior, no teeth, no tongue. "
     "The single eye is wide open and round, eyebrow bar angled down toward the bill."),
    ("e5", "skeptical",
     "EXPRESSION: skeptical and unimpressed. The single eye narrowed to a flat-topped lens, the "
     "one ink eyebrow bar lowered and pressed flat against the top of the eye, bill closed and "
     "level."),
    ("e6", "delighted",
     "EXPRESSION: delighted, laughing. The single eye is squeezed SHUT, drawn as ONE upward "
     "arching ink arc like a closed eyelid: there is NO round open eye and NO dot in this "
     "expression. The bill is open into a wide solid orange wedge, eyebrow bar lifted high."),
]

NEGATIVE = (
    "text, letters, numbers, labels, captions, watermark, signature, "
    "gradient, shading, shadow, highlight, 3d render, photorealistic, fur, feather detail, "
    "wing, body, neck, shoulders, feet, two heads, duckling, "
    "second eye, two eyes, three eyes, extra eye, far side eye, extra dot, "
    "extra eyebrow, two eyebrows, bent eyebrow, hooked eyebrow, "
    "mouth line, open mouth, teeth, tongue, dark mouth, two-tone bill, split bill, "
    "darker orange, burnt orange, brown, fifth colour, white, grey, blue, green, "
    "wing, flipper, tail feather, letter drawn on the body, letter inside the duck, "
    "tapered brush stroke, calligraphic stroke, uneven line weight, double outline, "
    "speech bubble, background scenery, frame, border, "
    "grid of multiple heads, collage, split panel"
)


def build_jobs(seeds: int, base_seed: int, want: list[str], style: str) -> list[dict]:
    jobs = []
    for tag, name, desc in EXPRESSIONS:
        if want and tag not in want:
            continue
        for s in range(seeds):
            jobs.append({
                "id": f"{tag}-{name}",
                "tag": tag, "name": name,
                "prompt": style + " " + desc,
                "negative": NEGATIVE,
                "seed": (base_seed + len(jobs) * 7919) % (2 ** 63),
            })
    return jobs


def normalise(im):
    """Crop to the drawn mark and re-pad on a square canvas.

    The model puts the head at a different scale in every render, which makes a character
    sheet impossible to compare. Cropping to the ink bbox and re-centring removes the one
    variable that is not actually part of the brief.
    """
    import numpy as np
    from PIL import Image
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = a[2, 2]                      # corner pixel is always the field colour
    ink = (np.abs(a - bg).max(axis=2) > 40)
    if not ink.any():
        return im
    ys, xs = np.nonzero(ink)
    pad = 24
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad),
           min(a.shape[1], xs.max() + pad), min(a.shape[0], ys.max() + pad))
    cut = im.convert("RGB").crop(box)
    side = max(cut.size)
    canvas = Image.new("RGB", (side, side), tuple(int(v) for v in bg))
    canvas.paste(cut, ((side - cut.width) // 2, (side - cut.height) // 2))
    return canvas


def compose_sheet(root: Path, out: Path, cell: int = 512) -> Path | None:
    """Tile the first good render of each expression into a 3x2 grid."""
    from PIL import Image, ImageDraw

    cells = []
    for tag, name, _ in EXPRESSIONS:
        d = root / f"{tag}-{name}"
        files = sorted(d.glob("*.png")) if d.exists() else []
        if not files:
            print(f"  ! no image for {tag}-{name}", file=sys.stderr)
            continue
        im = normalise(Image.open(files[0]))
        im.thumbnail((cell, cell), Image.LANCZOS)
        canvas = Image.new("RGB", (cell, cell + 26), (247, 243, 234))
        canvas.paste(im, ((cell - im.width) // 2, 0))
        ImageDraw.Draw(canvas).text((10, cell + 6), f"{tag}  {name}", fill=(18, 16, 14))
        cells.append(canvas)
    if not cells:
        return None
    cols, rows = 3, (len(cells) + 2) // 3
    sheet = Image.new("RGB", (cols * cell + (cols + 1) * 12,
                              rows * (cell + 26) + (rows + 1) * 12), (255, 255, 255))
    for i, c in enumerate(cells):
        r, col = divmod(i, cols)
        sheet.paste(c, (12 + col * (cell + 12), 12 + r * (cell + 26 + 12)))
    sheet.save(out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=qv.STAGES, default="draft")
    ap.add_argument("--expressions", nargs="*", help="subset like: e1 e4 e6")
    ap.add_argument("--seeds", type=int, default=2, help="renders per expression")
    ap.add_argument("--seed", type=int, default=770001)
    ap.add_argument("--size", type=int, help="override square size in px")
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--grid-only", action="store_true", help="just recompose the sheet")
    ap.add_argument("--solid", action="store_true",
                    help="fill in the D's counter so the bill has room on the cheek")
    ap.add_argument("--server", default=qv.SERVER)
    ap.add_argument("--output-root", default="/home/adam/ComfyUI-Shared/output")
    args = ap.parse_args()

    qv.SERVER = args.server
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.grid_only:
        sheet = compose_sheet(out_dir, out_dir / "sheet.png")
        print(sheet or "nothing to compose")
        return

    builder, size, label = qv.STAGES[args.stage]
    size = args.size or size
    jobs = build_jobs(args.seeds, args.seed, args.expressions or [],
                      MASCOT_STYLE_SOLID if args.solid else MASCOT_STYLE)
    print(f"stage={args.stage} ({label})  size={size}px  {len(jobs)} renders")

    client_id = uuid.uuid4().hex
    qv.free_memory()
    out_root = Path(args.output_root)
    t0 = time.time()
    done = failed = 0

    for i, j in enumerate(jobs, 1):
        prefix = f"mascot/{j['id']}_s{j['seed']}"
        graph = builder(j["prompt"], j["negative"], j["seed"], size, prefix)
        tag = f"[{i}/{len(jobs)}] {j['id']}"
        try:
            pid = qv.post_prompt(graph, client_id)
            rec = qv.wait(pid)
            good = []
            for f in qv.collect(rec, out_dir / j["id"], out_root):
                ok, why = qv.sanity(f)
                if ok:
                    good.append(f)
                else:
                    (out_dir / "_rejected").mkdir(exist_ok=True)
                    shutil.move(str(f), out_dir / "_rejected" / f.name)
                    print(f"{tag} REJECTED {f.name}: {why}", file=sys.stderr, flush=True)
            done += len(good)
            print(f"{tag} done  {', '.join(f.name for f in good) or 'NO USABLE OUTPUT'}",
                  flush=True)
        except (RuntimeError, TimeoutError) as e:
            failed += 1
            print(f"{tag} FAILED  {e}", file=sys.stderr, flush=True)

    print(f"\n{done} images in {out_dir}  ({failed} failures, {time.time() - t0:.0f}s)")
    sheet = compose_sheet(out_dir, out_dir / "sheet.png")
    if sheet:
        print("sheet:", sheet)


if __name__ == "__main__":
    main()
