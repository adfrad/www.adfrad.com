#!/usr/bin/env python3
"""Vectorise a flat 2-colour wordmark render into a clean transparent SVG.

Purpose-built for the adfrad wordmark (the duck to_svg.py has the brand
palette hardcoded; a wordmark is simpler: one ink, one ground).

Pipeline (each step is a LEARNINGS.md lesson from duckgoesquack):
  1. measure bg colour from the corners, ink from the darkest 5% — never guess.
  2. threshold at the luminance midpoint; morphological close-then-open (the
     --smooth trick) to kill antialias fringe without eating stems.
  3. save a hard-quantised 2-colour PNG BEFORE tracing (vtracer invents
     colours from antialiased input).
  4. vtracer stacked/spline; then DROP the background layer (largest area) so
     the SVG is transparent — a bg pixel's nearest colour trap in miniature.
  5. rewrite every remaining fill to the exact measured ink hex.
  6. viewBox from the CONTENT bbox with padding — not the canvas box, or the
     mark floats off-centre.

    ~/.venvs/dgq/bin/python vectorize_wordmark.py IN.png --out out.svg [--preview p.png]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import vtracer
from PIL import Image

INK_FALLBACK = "#141414"


def measure(img: Image.Image):
    a = np.asarray(img.convert("RGB")).astype(np.int32)
    h, w = a.shape[:2]
    corner = np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3),
                             a[-20:, :20].reshape(-1, 3), a[-20:, -20:].reshape(-1, 3)])
    bg = np.median(corner, axis=0).astype(np.uint8)
    lum = a.sum(axis=2)
    thresh = np.percentile(lum, 5)
    ink = a[lum <= thresh].mean(axis=0).round().astype(np.uint8)
    return bg, ink


def quantise(img: Image.Image, bg, ink):
    a = np.asarray(img.convert("RGB")).astype(np.int32)
    mid = (a.sum(axis=2) - 0).astype(np.float64)
    cut = (int(bg.sum()) + int(ink.sum())) / 2
    mask = a.sum(axis=2) < cut  # True = ink
    # morphological close then open, 3x3, 1 pass (the --smooth 5 equivalent)
    from scipy import ndimage
    st = np.ones((3, 3), bool)
    mask = ndimage.binary_closing(mask, structure=st, iterations=1)
    mask = ndimage.binary_opening(mask, structure=st, iterations=1)
    out = np.tile(bg, (a.shape[0], a.shape[1], 1))
    out[mask] = ink
    return Image.fromarray(out.astype(np.uint8)), mask


def hexs(rgb):
    return "#{:02X}{:02X}{:02X}".format(*[int(x) for x in rgb])


def trace(png: Path, svg: Path):
    cfg = vtracer.Config()
    cfg.hierarchical = "stacked"
    cfg.mode = "spline"
    cfg.filter_speckle = 8
    cfg.color_precision = 6
    cfg.corner_threshold = 100
    cfg.splice_threshold = 60
    cfg.path_precision = 3
    cfg.layer_difference = 30
    cfg.convert_file(str(png), str(svg))


def strip_background(svg_text: str, ink_hex: str, bg_hex: str):
    """Drop the ground layer, merge glyphs+counters into ONE even-odd path.

    vtracer stacked output paints back-to-front: path 0 is the ground
    (fill == measured bg), then ink glyphs, then bg-coloured counter blobs
    that punch the holes in stacked mode. Dropping the ground and merging
    every remaining subpath under fill-rule="evenodd" turns those counter
    blobs into real transparent holes — verified by render+IoU afterwards.
    """
    paths = re.findall(r"<path[^>]*>.*?</path>|<path[^>]*/>", svg_text, re.S)
    if not paths:
        raise SystemExit("vtracer produced no paths")
    first_fill = re.search(r'fill="([^"]+)"', paths[0])
    if not first_fill or first_fill.group(1).upper() != bg_hex.upper():
        raise SystemExit(f"path 0 fill {first_fill and first_fill.group(1)} != bg {bg_hex}; "
                         "stacked order assumption broken — inspect by hand")
    ds = []
    for p in paths[1:]:
        m = re.search(r'\bd="([^"]+)"', p)
        if m:
            ds.append(m.group(1))
    if len(ds) != len(paths) - 1:
        raise SystemExit("a path without d= — inspect the trace")
    merged = (f'<path fill="{ink_hex}" fill-rule="evenodd" d="' + " ".join(ds) + '"/>')
    return [merged], paths[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--preview", type=Path)
    ap.add_argument("--pad", type=int, default=40, help="viewBox padding px")
    args = ap.parse_args()

    img = Image.open(args.image).convert("RGB")
    bg, ink = measure(img)
    print(f"bg={hexs(bg)} ink={hexs(ink)}")

    qimg, mask = quantise(img, bg, ink)
    tmp = args.out.with_suffix(".quant.png")
    qimg.save(tmp)
    tmpsvg = args.out.with_suffix(".trace.svg")
    trace(tmp, tmpsvg)

    # content bbox from the mask, with padding
    ys, xs = np.where(mask)
    x0, y0 = max(0, xs.min() - args.pad), max(0, ys.min() - args.pad)
    x1, y1 = min(img.width, xs.max() + args.pad), min(img.height, ys.max() + args.pad)
    vb = f"{x0} {y0} {x1-x0} {y1-y0}"

    paths, dropped = strip_background(tmpsvg.read_text(), hexs(ink), hexs(bg))
    print(f"paths kept={len(paths)} merged (dropped ground path {len(dropped)} chars)")

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">\n'
           + "\n".join(paths) + "\n</svg>\n")
    args.out.write_text(svg)
    print(f"wrote {args.out} viewBox='{vb}'")

    if args.preview:
        import cairosvg
        cairosvg.svg2png(url=str(args.out), write_to=str(args.preview),
                         output_width=int(x1 - x0))
        print(f"preview -> {args.preview}")


if __name__ == "__main__":
    main()
