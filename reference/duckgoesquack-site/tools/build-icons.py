#!/usr/bin/env python3
"""Regenerate the raster icons from the vector marks.

Needs the dgq virtualenv (cairosvg + Pillow):

    ~/.venvs/dgq/bin/python tools/build-icons.py

Run from the site root. Reads assets/marks/*.svg, writes assets/*.png|svg.
The og-image is ink-on-yellow: the reference's yellow-tile move, and the only
place the ink silhouette is used, because a yellow duck on a yellow field is
invisible.
"""
import os
import shutil
import sys

import cairosvg
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKS = os.path.join(ROOT, "assets", "marks")
INK = (20, 22, 26, 255)      # --ink
YELLOW = (255, 198, 26, 255)  # --yellow


def raster(name, size, bg=None, pad=0.06):
    src = os.path.join(MARKS, name)
    if not os.path.exists(src):
        sys.exit(f"missing mark: {src}")
    cairosvg.svg2png(url=src, write_to="/tmp/_dgq.png",
                     output_width=size, output_height=size)
    im = Image.open("/tmp/_dgq.png").convert("RGBA")
    if bg is None:
        return im
    canvas = Image.new("RGBA", (size, size), bg)
    inner = int(size * (1 - 2 * pad))
    im = im.resize((inner, inner), Image.LANCZOS)
    canvas.alpha_composite(im, ((size - inner) // 2, (size - inner) // 2))
    return canvas


# Favicon: yellow head + black border reads on light and dark browser tabs.
shutil.copy(os.path.join(MARKS, "dgq-mark--border-black-head-yellow.svg"),
            os.path.join(ROOT, "assets", "favicon.svg"))
raster("dgq-mark--border-black-head-yellow.svg", 48).save(
    os.path.join(ROOT, "assets", "favicon.png"))
raster("dgq-mark--border-white-head-yellow.svg", 180, bg=INK).save(
    os.path.join(ROOT, "assets", "apple-touch-icon.png"))

# og-image: 1200x630, ink duck on a Duck Yellow field.
W, H = 1200, 630
cairosvg.svg2png(url=os.path.join(MARKS, "dgq-mark--mono-ink.svg"),
                 write_to="/tmp/_dgq_og.png", output_width=470, output_height=470)
og = Image.new("RGBA", (W, H), YELLOW)
og.alpha_composite(Image.open("/tmp/_dgq_og.png").convert("RGBA"),
                   ((W - 470) // 2, (H - 470) // 2))
og.convert("RGB").save(os.path.join(ROOT, "assets", "og-image.png"), optimize=True)

for f in ("favicon.svg", "favicon.png", "apple-touch-icon.png", "og-image.png"):
    p = os.path.join(ROOT, "assets", f)
    print(f"{f:24} {os.path.getsize(p):>7} bytes")
