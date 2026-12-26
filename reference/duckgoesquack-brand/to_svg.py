#!/usr/bin/env python3
"""Trace a flat brand mark to an editable SVG with exact palette colours.

The raster comes out of the generator with antialiased edges and a faint gradient on the
bill. Tracing it directly makes vtracer invent near-miss colours. So this quantises every
pixel to the brand palette FIRST, traces the result, then snaps the SVG fills back to the
exact hex values. You get a handful of clean paths, each filled with a real brand colour,
ready to open in Inkscape / Figma / Illustrator and clean up by hand.

    ~/.venvs/dgq/bin/python to_svg.py out/_i_draft/I-d-balanced-line/Iv3-yellow-on-cream_s1349484_00001_.png
    ~/.venvs/dgq/bin/python to_svg.py IMAGE --preview      # also render a check PNG
    ~/.venvs/dgq/bin/python to_svg.py IMAGE --no-quantise  # trace the raster as-is
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image
import numpy as np
import vtracer

# name -> hex, in draw order (background first)
BRAND = {
    "cream":  "#F7F3EA",
    "ink":    "#12100E",
    "yellow": "#FFC61A",
    "orange": "#FF7A1C",
}


# Sentinel used for "no colour here" when the source has transparency. Deliberately not a
# brand colour so it can be found and deleted from the traced SVG afterwards.
SENTINEL = "#FF00FF"


def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def disk(r: int) -> np.ndarray:
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r + 1e-9


def clean_masks(idx: np.ndarray, ncol: int, smooth: int, seam: int,
                sentinel, priority) -> np.ndarray:
    """Flatten bumps and absorb antialias hairlines before tracing.

    smooth : open/close radius in px per colour mask. vtracer traces exactly what it is
             given, so a two-pixel bump on the bill becomes a wobbly curve forever.
             Closing then opening with a disk removes bumps and notches below that size.
    seam   : grow the ink mask N px into every neighbouring colour. The source has a 1px
             antialiased blend between the black outline and the yellow that quantises to
             yellow -- that is where the yellow hairline comes from.
    """
    if smooth <= 0 and seam <= 0:
        return idx
    from scipy import ndimage

    masks = {}
    for i in range(ncol):
        if i == sentinel:
            continue
        m = (idx == i)
        if smooth > 0:
            st = disk(smooth)
            m = ndimage.binary_closing(m, structure=st, border_value=1)
            m = ndimage.binary_opening(m, structure=st, border_value=0)
        masks[i] = m

    ink = priority[0]
    if seam > 0 and ink in masks:
        grown = ndimage.binary_dilation(masks[ink], iterations=seam)
        masks[ink] = masks[ink] | grown          # ink must claim the ground it grows into,
        for i in masks:                          # otherwise the fallback below hands it back
            if i != ink:
                masks[i] &= ~grown

    out = np.full(idx.shape, -1, dtype=np.int32)
    # Ink claims first (it owns its outline), then the bill, then everything else.
    rank = {c: n for n, c in enumerate(priority)}
    for i in sorted(masks, key=lambda i: rank.get(i, len(priority))):
        take = masks[i] & (out == -1)
        if sentinel is not None:
            take &= (idx != sentinel)
        out[take] = i
    if sentinel is not None:
        out[idx == sentinel] = sentinel
    out[out == -1] = idx[out == -1]
    return out


def quantise(src: Path, dst: Path, smooth: int = 0, seam: int = 0) -> bool:
    """Snap every pixel to the nearest brand colour, killing antialiasing and gradients.

    Transparent pixels become SENTINEL instead of being read as black. Returns whether the
    source had any transparency.
    """
    im = Image.open(src)
    had_alpha = im.mode in ("RGBA", "LA") and (np.asarray(im)[..., 3] < 128).any()
    im = im.convert("RGB")
    # int32, not int16: squared channel differences reach ~180k and silently overflow int16,
    # which made every pixel snap to a near-random palette entry.
    arr = np.asarray(im).astype(np.int32)
    palette = np.array([_rgb(h) for h in BRAND.values()], dtype=np.int32)
    sentinel_idx = None
    if had_alpha:
        alpha = np.asarray(Image.open(src).convert("RGBA"))[..., 3]
        sentinel = np.array(_rgb(SENTINEL), dtype=np.int32)
        palette = np.vstack([palette, sentinel])
        arr[alpha < 128] = sentinel
        sentinel_idx = len(palette) - 1
    # distance from each pixel to each palette entry
    d = ((arr[:, :, None, :] - palette[None, None, :, :]) ** 2).sum(axis=3)
    order = list(BRAND.values())
    priority = [order.index(BRAND[k]) for k in ("ink", "orange") if k in BRAND]
    idx = clean_masks(d.argmin(axis=2).astype(np.int32), len(palette), smooth, seam,
                      sentinel_idx, priority)
    out = palette[idx].astype(np.uint8)
    Image.fromarray(out, "RGB").save(dst)
    return had_alpha


def snap_fills(svg: str) -> tuple[str, int]:
    """Replace traced fill colours with the exact brand hex they are closest to."""
    names = list(BRAND)
    pal = np.array([_rgb(BRAND[n]) for n in names])
    count = 0

    def repl(m: re.Match) -> str:
        nonlocal count
        hexcol = m.group("c")
        col = np.array(_rgb(hexcol))
        best = names[int(((pal - col) ** 2).sum(axis=1).argmin())]
        count += 1
        return f'fill="{BRAND[best]}"'

    return re.sub(r'fill="(?P<c>#[0-9a-fA-F]{6})"', repl, svg), count


PATH_RE = re.compile(r"<path\b[^>]*?/>|<path\b[^>]*?>.*?</path>", re.S)


def _drop_paths(svg: str, pred) -> tuple[str, int]:
    """Remove path elements matching pred(elem_text). Matches whole elements only, so text
    after the last path (the closing tag) is never swallowed."""
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        if pred(m.group(0)):
            n += 1
            return ""
        return m.group(0)

    return PATH_RE.sub(repl, svg), n


def drop_background(svg: str, colour: str) -> tuple[str, int]:
    """Delete whole paths filled with `colour`, leaving that region transparent."""
    return _drop_paths(svg, lambda e: f'fill="{colour}"' in e)


def drop_ink_ring(rgb: np.ndarray, area_frac: float = 0.03) -> tuple[np.ndarray, int]:
    """Remove large ink regions (a leftover outline band) but keep small ones (eye, brow).

    Done on the raster, before tracing: judging a ring from a path's `d` string is unreliable
    because relative curve commands make the raw numbers meaningless as coordinates.
    """
    from scipy import ndimage
    ink = (rgb.max(axis=2) < 95)
    labels, n = ndimage.label(ink)
    if n == 0:
        return rgb, 0
    sizes = ndimage.sum(np.ones_like(labels), labels, index=range(1, n + 1))
    sentinel = np.array(_rgb(SENTINEL), dtype=np.int32)
    out = rgb.copy()
    dropped = 0
    for i, size in enumerate(sizes, start=1):
        if size >= area_frac * rgb.shape[0] * rgb.shape[1]:
            out[labels == i] = sentinel
            dropped += 1
    return out, dropped


def trace(png: Path, out_svg: Path, quantise_first: bool, detail: int,
          drop_ring: bool = False, smooth: int = 0, seam: int = 0,
          corner: int = 100, splice: int = 60) -> bool:
    src = png
    tmp = None
    had_alpha = False
    if quantise_first:
        tmp = Path(tempfile.gettempdir()) / f"quant_{png.stem}.png"
        had_alpha = quantise(png, tmp, smooth, seam)
        if drop_ring:
            q = Image.open(tmp).convert("RGB")
            arr, dropped = drop_ink_ring(np.asarray(q))
            print(f"  raster: removed {dropped} large ink region(s), kept the small ones")
            Image.fromarray(arr.astype(np.uint8), "RGB").save(tmp)
        src = tmp

    cfg = vtracer.Config()
    cfg.hierarchical = "stacked"      # paint back-to-front, no holes to punch
    cfg.mode = "spline"               # bezier curves, not polygon facets
    cfg.filter_speckle = detail       # ignore blobs smaller than this (px)
    cfg.color_precision = 8
    cfg.corner_threshold = corner     # higher = fewer, smoother corners
    cfg.splice_threshold = splice     # higher = smoother joins between segments
    cfg.path_precision = 3
    cfg.layer_difference = 20         # higher = fewer colour layers

    cfg.convert_file(str(src), str(out_svg))
    if tmp and tmp.exists():
        tmp.unlink()
    return had_alpha


def _path_bbox(d: str):
    """Rough bbox of a path from the numbers in its `d` string. Good enough to tell a
    mark-sized ring from a small eye or brow."""
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]
    xs, ys = nums[0::2], nums[1::2]
    if len(xs) < 2 or len(ys) < 2:
        return None
    return max(xs) - min(xs), max(ys) - min(ys)


def drop_large_paths(svg: str, colour: str, frac: float = 0.5, viewbox: int = 1024) -> tuple[str, int]:
    """Delete paths of `colour` that span most of the canvas (an outline ring), keeping
    small ones of the same colour (eye, brow)."""
    def is_ring(elem: str) -> bool:
        if f'fill="{colour}"' not in elem:
            return False
        d = re.search(r'\bd="([^"]*)"', elem)
        box = _path_bbox(d.group(1)) if d else None
        return bool(box and box[0] > frac * viewbox and box[1] > frac * viewbox)

    return _drop_paths(svg, is_ring)


# Paint order for the flattened SVG: field, then body, then bill, then ink on top.
PAINT_RANK = {"cream": 0, "yellow": 1, "orange": 2, "ink": 3}


def reorder_layers(svg: str) -> tuple[str, int]:
    """Re-stack paths so ink paints last.

    vtracer stacks colour layers largest-area-first, so the yellow body can be painted on
    top of the ink outline. Its spline then overshoots the ink by a pixel and reads as a
    yellow hairline along the outside of the black. Painting ink last hides the overshoot.
    """
    found = list(PATH_RE.finditer(svg))
    if len(found) < 2:
        return svg, 0

    def rank(elem: str) -> int:
        m = re.search(r'fill="(#[0-9A-Fa-f]{6})"', elem)
        if not m:
            return 99
        want = m.group(1).upper()
        for name, hexcol in BRAND.items():
            if hexcol.upper() == want:
                return PAINT_RANK.get(name, 4)
        return 4

    elems = [m.group(0) for m in found]
    order = sorted(range(len(elems)), key=lambda i: (rank(elems[i]), i))  # stable
    if order == list(range(len(elems))):
        return svg, 0
    head, tail = svg[: found[0].start()], svg[found[-1].end():]
    return head + "\n  ".join(elems[i] for i in order) + tail, len(elems)


def tidy(svg_text: str) -> str:
    """Add a viewBox (vtracer only emits width/height, which Figma and Illustrator want)
    and give the anonymous paths readable ids."""
    n = 0

    def path_id(m: re.Match) -> str:
        nonlocal n
        n += 1
        return f'<path id="shape-{n}"'

    svg_text = re.sub(r"<path\b(?![^>]*id=)", path_id, svg_text)

    m = re.search(r'<svg\b[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', svg_text)
    if m and "viewBox" not in m.group(0):
        w, h = m.group(1), m.group(2)
        svg_text = svg_text.replace(
            m.group(0), m.group(0) + f' viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet"', 1)
    return svg_text


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--out", type=Path, default=None, help="output .svg path")
    ap.add_argument("--no-quantise", action="store_true")
    ap.add_argument("--detail", type=int, default=8,
                    help="filter_speckle: raise to drop stray specks, lower to keep detail")
    ap.add_argument("--background", choices=["auto", "transparent", "cream"], default="auto",
                    help="auto keeps transparency if the source had it, else a cream field")
    ap.add_argument("--drop-outline", action="store_true",
                    help="remove ink paths that span the whole mark (a leftover outline ring), "
                         "keeping the small ink shapes such as eye and brow")
    ap.add_argument("--smooth", type=int, default=0,
                    help="open/close radius (px) to flatten bumps on each colour mask")
    ap.add_argument("--seam", type=int, default=0,
                    help="grow ink N px into neighbours to absorb antialias hairlines")
    ap.add_argument("--corner", type=int, default=100, help="vtracer corner threshold")
    ap.add_argument("--splice", type=int, default=60, help="vtracer splice threshold")
    ap.add_argument("--preview", action="store_true", help="also render a PNG to eyeball")
    args = ap.parse_args()

    if not args.image.exists():
        sys.exit(f"no such file: {args.image}")
    out = args.out or args.image.with_suffix(".svg")

    had_alpha = trace(args.image, out, not args.no_quantise, args.detail,
                      args.drop_outline, args.smooth, args.seam, args.corner, args.splice)
    text = out.read_text()

    want_transparent = (args.background == "transparent" or
                        (args.background == "auto" and had_alpha))
    dropped = 0
    if want_transparent:
        # prune BEFORE snapping, or the sentinel gets snapped to the nearest brand colour
        # (magenta is closest to cream) and becomes impossible to identify afterwards
        text, dropped = drop_background(text, SENTINEL)
    text, snapped = snap_fills(text)
    text, moved = reorder_layers(text)
    text = tidy(text)
    out.write_text(text)

    paths = text.count("<path")
    colours = sorted(set(re.findall(r'fill="(#[0-9A-F]{6})"', text)))
    bg = "transparent" if want_transparent else "cream field"
    print(f"{out}  {out.stat().st_size/1024:.1f} KB  {paths} paths  {bg}"
          + (f"  ({dropped} bg paths dropped)" if dropped else "")
          + (f"  ({moved} paths re-stacked, ink last)" if moved else ""))
    print("  colours:", " ".join(colours))

    if args.preview:
        import cairosvg
        png = out.with_suffix(".preview.png")
        cairosvg.svg2png(url=str(out), write_to=str(png), output_width=800)
        print("  preview:", png)


if __name__ == "__main__":
    main()
