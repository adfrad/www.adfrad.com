#!/usr/bin/env python3
"""Build one labelled contact sheet per concept route from out/<route>-*/.

    ./make_sheets.py            # writes out/_sheets/<route>.png
    ./make_sheets.py A B        # only some routes
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "out"
SHEETS = OUT / "_sheets"
CELL = 340
PAD = 10
LABEL = 26

PAL_ORDER = ["yellow-on-cream", "yellow-on-ink", "ink-on-yellow", "cream-on-ink"]


def font(px: int):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def main() -> None:
    want = sys.argv[1:]
    SHEETS.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for png in sorted(OUT.glob("*/**.png")) or sorted(OUT.glob("*/*.png")):
        route = png.parent.name[0]
        if want and route not in want:
            continue
        groups[route].append(png)

    f_head, f_lab = font(30), font(19)
    for route, files in sorted(groups.items()):
        def key(p: Path):
            stem = p.stem
            var = next((stem[1:3] for i in (1,) if stem[1] == "v"), "v9")
            pal = next((i for i, n in enumerate(PAL_ORDER) if f"-{n}_" in stem), 9)
            return (var, pal)
        files.sort(key=key)
        cols = len(PAL_ORDER)
        rows = (len(files) + cols - 1) // cols
        W = cols * (CELL + PAD) + PAD
        H = rows * (CELL + PAD + LABEL) + PAD + 56
        sheet = Image.new("RGB", (W, H), "#2a2a2a")
        d = ImageDraw.Draw(sheet)
        d.text((PAD + 4, PAD), f"Route {route}", font=f_head, fill="#fff")
        for i, png in enumerate(files):
            r, c = divmod(i, cols)
            x = PAD + c * (CELL + PAD)
            y = PAD + 46 + r * (CELL + PAD + LABEL)
            im = Image.open(png).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
            sheet.paste(im, (x, y))
            tag = png.stem.split("_s")[0]
            d.text((x + 2, y + CELL + 3), tag, font=f_lab, fill="#ddd")
        dest = SHEETS / f"route-{route}.png"
        sheet.save(dest)
        print(dest)


if __name__ == "__main__":
    main()
