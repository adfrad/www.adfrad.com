#!/usr/bin/env python3
"""Build the DuckGoesQuack expression sheet from the winning mark's own geometry.

The mark (dgq-mark.svg) already IS a duck head. It decomposes into four paths:

    shape-1  yellow   head fill        LOCKED
    shape-3  ink      heavy outline    LOCKED
    shape-2  orange   bill             swapped: closed / open
    shape-4  ink      eye + brow       replaced by an authored face state

shape-1 and shape-3 are copied byte-for-byte into every cell, so the head is provably
identical six times -- which is the entire point of a character sheet and the one thing a
diffusion model cannot do.

    ~/.venvs/dgq/bin/python make_mascot_svg.py
"""
from __future__ import annotations

import re
from pathlib import Path

MARK = Path("out/dgq-mark.svg")
OUT = Path("out/mascot")
VIEW = 1024

# Measured off dgq-mark.svg: eye circle centre/radius, bill anchor, monoline weights.
EYE = (494, 405, 44)          # cx, cy, r
BROW_W = 28                   # the mark's brow is lighter than its 68px outline
BILL_ANCHOR = (560, 500)      # where the bill meets the head


def paths() -> dict[str, str]:
    """Return the mark's paths keyed by their id."""
    txt = MARK.read_text()
    out = {}
    for m in re.finditer(r"<path[^>]*>", txt):
        e = m.group(0)
        out[re.search(r'id="([^"]+)"', e).group(1)] = e
    if not {"shape-1", "shape-2", "shape-3"} <= set(out):
        raise SystemExit(f"{MARK} is missing expected paths: {sorted(out)}")
    return out


# --------------------------------------------------------------- face parts --
def eye_open(cx=EYE[0], cy=EYE[1], r=EYE[2]):
    return f'<circle id="eye" cx="{cx}" cy="{cy}" r="{r}"/>'


def eye_lens(cx, cy, r, lid):
    """Round eye with the top sliced off by a straight lid -- half-lidded, unimpressed."""
    x = (r * r - (lid - cy) ** 2) ** 0.5
    return (f'<path id="eye" d="M{cx - x:.1f},{lid:.1f} '
            f'A{r},{r} 0 1 0 {cx + x:.1f},{lid:.1f} Z"/>')


def eye_shut(cx, cy, r):
    """Eye squeezed shut: one arc bowing upward, same round caps as the brow."""
    return (f'<path id="eye" fill="none" stroke="#12100E" stroke-width="{BROW_W}" '
            f'stroke-linecap="round" d="M{cx - r},{cy + 8} Q{cx},{cy - r * 0.9} {cx + r},{cy + 8}"/>')


def brow(x1, y1, x2, y2):
    return (f'<line id="brow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="#12100E" stroke-width="{BROW_W}" stroke-linecap="round"/>')


# The open bill is ONE solid orange wedge, same rule as the closed bill (one flat shape, no
# outline). Tested against a mirrored copy of the bill, a scaled jaw lobe and two rounded
# bars: those read as two bills, a blob, or sausages. A single wedge reads as a quack.
BILL_OPEN = ("M565,468 L852,410 Q880,416 868,446 L642,505 L840,566 Q864,586 838,602 "
             "L565,532 Q543,500 565,468 Z")


def bill_open():
    return f'<path id="bill" fill="#FF7A1C" d="{BILL_OPEN}"/>'


# ------------------------------------------------------------- expressions --
# Only the eye, the brow and the bill change. cx,cy,r come from EYE.
CX, CY, R = EYE

EXPRESSIONS = [
    # smug: barely-lidded eye, brow angled down toward the bill
    ("e1", "smug",
     brow(430, 346, 540, 390), eye_lens(CX, CY, R, CY - 12), "closed"),
    # sly: brow thrown up high, eye narrowed to a lens
    ("e2", "sly",
     brow(426, 318, 540, 352), eye_lens(CX, CY + 4, R, CY - 24), "closed"),
    # deadpan: everything level, eye fully open
    ("e3", "deadpan",
     brow(432, 338, 540, 338), eye_open(), "closed"),
    # quacking: brow angled down, eye wide, bill open
    ("e4", "quacking",
     brow(430, 336, 540, 372), eye_open(), "open"),
    # skeptical: brow pressed flat and low onto a narrow eye
    ("e5", "skeptical",
     brow(430, 358, 540, 358), eye_lens(CX, CY + 6, R, CY - 24), "closed"),
    # delighted: eye squeezed to an arc, brow lifted, bill open
    ("e6", "delighted",
     brow(428, 316, 540, 336), eye_shut(CX, CY, R), "open"),
]



def build(p: dict[str, str], brow_el: str, eye_el: str, bill: str) -> str:
    head = (f'<g id="head">\n  {p["shape-1"]}\n  {p["shape-3"]}\n</g>\n')
    bill_el = p["shape-2"] if bill == "closed" else bill_open()
    face = f'<g id="face" fill="#12100E">\n  {brow_el}\n  {eye_el}\n</g>'
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg version="1.1" xmlns="http://www.w3.org/2000/svg" width="{VIEW}" height="{VIEW}" '
            f'viewBox="0 0 {VIEW} {VIEW}">\n{head}  {bill_el}\n  {face}\n</svg>\n')


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    p = paths()
    files = []
    for tag, name, br, eye, bill in EXPRESSIONS:
        svg = build(p, br, eye, bill)
        f = out / f"{tag}-{name}.svg"
        f.write_text(svg)
        files.append((f"{tag} {name}", f))
        print(f"{f}  {f.stat().st_size/1024:.1f} KB")

    try:
        from cairosvg import svg2png
        from PIL import Image, ImageDraw
    except ImportError:
        print("cairosvg/PIL missing; SVGs written, no sheet")
        return

    cell = 512
    pad = 16
    cols = 3
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cell + pad) + pad,
                              rows * (cell + pad + 26) + pad), (255, 255, 255))
    for i, (label, f) in enumerate(files):
        png = svg2png(url=str(f), output_width=cell)
        import io
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        # the marks are transparent; composite onto the brand field or the sheet comes out black
        field = Image.new("RGBA", im.size, (247, 243, 234, 255))
        field.alpha_composite(im)
        r, c = divmod(i, cols)
        x = pad + c * (cell + pad)
        y = pad + r * (cell + pad + 26)
        sheet.paste(field.convert("RGB"), (x, y))
        ImageDraw.Draw(sheet).text((x + 4, y + cell + 4), label, fill=(18, 16, 14))
    sheet.save(out / "sheet.png")
    print("sheet:", out / "sheet.png")


if __name__ == "__main__":
    main()
