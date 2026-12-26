#!/usr/bin/env python3
"""Generate the colour set for the winner wordmark (geometry byte-identical).

Same discipline as duckgoesquack make_web_variations.py: only the fill hex
changes; the path data is never touched. Emits a contrast audit too.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "out" / "adfrad-wordmark.svg"
OUT = HERE / "out" / "WINNER"

INK = "#111112"
VARIANTS = {
    "adfrad-wordmark--ink.svg": INK,            # the winner, as traced
    "adfrad-wordmark--white.svg": "#FFFFFF",    # for dark grounds
    "adfrad-wordmark--black.svg": "#000000",    # pure black print
}

def rel_lum(hexc):
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    svg = SRC.read_text()
    lines = ["# adfrad wordmark colour set — generated, geometry identical\n",
             "\n| file | fill | vs #FFFFFF | vs #141414 | vs #FAFAF8 |\n",
             "|---|---|---|---|---|\n"]
    grounds = ["#FFFFFF", "#141414", "#FAFAF8"]
    for name, fill in VARIANTS.items():
        out = svg.replace(f'fill="{INK}"', f'fill="{fill}"')
        assert out != svg or fill == INK
        (OUT / name).write_text(out)
        row = [f"| `{name}` | `{fill}` |"]
        for g in grounds:
            row.append(f" {contrast(fill, g):.2f}:1 |")
        lines.append("".join(row) + "\n")
    (OUT / "COLOURS.md").write_text("".join(lines))
    print((OUT / "COLOURS.md").read_text())

if __name__ == "__main__":
    main()
