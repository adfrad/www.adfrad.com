#!/usr/bin/env python3
"""Compose web hero images from the winning mark + the e1-smug mascot expression.

Everything is flat: brand rule is no gradients, no shadows. Text is deliberately NOT baked
in -- the whole project keeps letterforms out of generated art, so each layout leaves a
marked clear area for a real headline set later in the vector editor. Run with --guides to
see those areas drawn.

    ~/.venvs/dgq/bin/python make_hero.py
"""
from __future__ import annotations

import re
from pathlib import Path

OUT = Path("out/hero")
MARK = Path("out/mascot/e1-smug.svg")
FLAT = Path("out/dgq-mark-flat.svg")          # no outline -- the one that survives dark grounds
CREAM, INK = "#F7F3EA", "#12100E"

# The mark's drawn content does not fill its 1024 box: it spans x203-909 y147-876. Placing
# by the box instead of the content leaves the mark visibly off-centre and undersized.
BOX = (203, 147, 909, 876)
CW, CH = BOX[2] - BOX[0], BOX[3] - BOX[1]     # content w/h in mark units

# name -> (canvas w, canvas h, mark visual HEIGHT, mark x, mark y, field, source, type-safe)
LAYOUTS = {
    "hero-wide":    (1600, 900, 620,  860, 140, CREAM, MARK, (100, 250, 620, 330)),
    "hero-centred": (1600, 900, 640,  490, 130, CREAM, MARK, (490, 800, 620, 80)),
    "hero-dark":    (1600, 900, 620,  860, 140, INK,   FLAT, (100, 250, 620, 330)),
    "og-image":     (1200, 630, 430,  714, 100, CREAM, MARK, (80, 160, 520, 300)),
    "hero-square":  (1080, 1080, 660, 220, 180, CREAM, MARK, (120, 840, 840, 120)),
}


def body(path: Path, drop: str | None = None) -> str:
    """The mark's content without its <svg> wrapper, optionally minus one fill colour.

    Cuts at the end of the <svg> tag, not the first '>': the file opens with an XML
    declaration, and cutting there drops <g id="head"> while leaving its </g>.
    """
    txt = path.read_text()
    m = re.search(r"<svg\b[^>]*>", txt)
    inner = re.sub(r"</svg>\s*$", "", txt[m.end():].strip()).strip()
    if drop:
        inner = re.sub(r'<path[^>]*fill="' + drop + r'"[^>]*/>\s*', "", inner)
    return inner


def compose(w, h, msize, mx, my, field, src, safe, guides=False, drop=None) -> str:
    s = msize / CH
    mark = (f'<g id="mark" transform="translate({mx} {my}) scale({s:.6f}) '
            f'translate({-BOX[0]} {-BOX[1]})">\n  {body(src, drop)}\n</g>')
    parts = [f'<?xml version="1.0" encoding="UTF-8"?>',
             f'<svg version="1.1" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}">',
             f'<rect id="field" width="{w}" height="{h}" fill="{field}"/>',
             mark]
    if guides:
        x, y, bw, bh = safe
        parts.append(f'<rect id="type-safe-area" x="{x}" y="{y}" width="{bw}" height="{bh}" '
                     f'fill="none" stroke="#FF7A1C" stroke-width="3" stroke-dasharray="14 10"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--guides", action="store_true", help="also write -guide.svg with type areas")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for name, (w, h, size, mx, my, field, src, safe) in LAYOUTS.items():
        variants = [("", False)] + ([("-guide", True)] if args.guides else [])
        for suffix, guides in variants:
            svg = OUT / f"{name}{suffix}.svg"
            # the flat mark carries a cream field; on an ink ground it paints a cream blob
            drop = CREAM if (field == INK and src == FLAT) else None
            svg.write_text(compose(w, h, size, mx, my, field, src, safe, guides, drop))
            made.append(svg)
            print(f"{svg}  {svg.stat().st_size/1024:.1f} KB  {w}x{h}")

    try:
        import io
        from cairosvg import svg2png
        from PIL import Image, ImageDraw
    except ImportError:
        print("cairosvg/PIL missing; SVGs written, no PNGs")
        return

    thumbs = []
    for svg in made:
        if svg.name.endswith("-guide.svg"):
            continue
        png = svg.with_suffix(".png")
        svg2png(url=str(svg), write_to=str(png), output_width=LAYOUTS[svg.stem][0])
        im = Image.open(png)
        t = im.convert("RGB").copy()
        t.thumbnail((560, 560), Image.LANCZOS)
        thumbs.append((svg.stem, t))
        print(f"  png: {png}  {im.size}")

    pad, cols = 14, 2
    cw = max(t.width for _, t in thumbs)
    ch = max(t.height for _, t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + pad + 24) + pad),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (label, t) in enumerate(thumbs):
        r, c = divmod(i, cols)
        x, y = pad + c * (cw + pad), pad + r * (ch + pad + 24)
        sheet.paste(t, (x, y))
        d.text((x + 2, y + t.height + 4), label, fill=(18, 16, 14))
    sheet.save(OUT / "sheet.png")
    print("sheet:", OUT / "sheet.png")


if __name__ == "__main__":
    main()
