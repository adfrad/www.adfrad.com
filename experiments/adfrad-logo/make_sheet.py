#!/usr/bin/env python3
"""Contact sheet of every draft render, one per route, labelled by file.

    ~/.venvs/dgq/bin/python make_sheet.py            # all routes in out/_draft
    ~/.venvs/dgq/bin/python make_sheet.py A B C
Writes out/_sheets/<route>.png
"""
from __future__ import annotations
import sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DRAFT = HERE / "out" / "_draft"
SHEETS = HERE / "out" / "_sheets"
CELL_W, CELL_H, PAD, LABEL = 460, 260, 12, 24


def font(px):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def main():
    want = set(sys.argv[1:])
    SHEETS.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for png in sorted(DRAFT.rglob("*.png")):
        if "_rejected" in png.parts:
            continue
        route = png.parent.name[0]
        if want and route not in want:
            continue
        groups[route].append(png)

    f = font(18)
    for route, files in sorted(groups.items()):
        cols = 2
        rows = (len(files) + cols - 1) // cols
        W = cols * (CELL_W + PAD) + PAD
        H = rows * (CELL_H + LABEL + PAD) + PAD
        sheet = Image.new("RGB", (W, H), (230, 230, 230))
        d = ImageDraw.Draw(sheet)
        for i, png in enumerate(files):
            r, c = divmod(i, cols)
            x = PAD + c * (CELL_W + PAD)
            y = PAD + r * (CELL_H + LABEL + PAD)
            im = Image.open(png).convert("RGB")
            im.thumbnail((CELL_W, CELL_H))
            sheet.paste(im, (x + (CELL_W - im.width) // 2, y + (CELL_H - im.height) // 2))
            d.text((x + 4, y + CELL_H + 2), png.stem[:52], fill=(0, 0, 0), font=f)
        out = SHEETS / f"{route}.png"
        sheet.save(out)
        print(f"wrote {out} ({len(files)} cells)")


if __name__ == "__main__":
    main()
