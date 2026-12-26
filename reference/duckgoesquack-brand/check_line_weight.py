#!/usr/bin/env python3
"""Measure whether a mark's ink outline has one even weight.

Scans horizontal lines across the mark, finds runs of near-black ink, and compares the
median thickness on the left of the mark with the median on the right. A monoline logo
should sit near 1.00; the classic failure (line thins out on a curve) shows up well below 1.

    ./check_line_weight.py out/I-d-balanced-line/*.png
    ./check_line_weight.py out/I-d-balanced-line/*.png --sort
"""
from __future__ import annotations

import argparse
import statistics as st
from pathlib import Path

import numpy as np
from PIL import Image


def runs(mask: np.ndarray):
    """(start, end) pairs for contiguous True runs in a 1-D boolean array."""
    idx = np.flatnonzero(np.diff(np.concatenate(([0], mask.view(np.int8), [0]))))
    return list(zip(idx[0::2], idx[1::2]))


def thicknesses(path: Path, ink_max: int = 95, min_run: int = 3):
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    ink = im.max(axis=2) < ink_max
    ys, xs = np.flatnonzero(ink.any(axis=1)), np.flatnonzero(ink.any(axis=0))
    if len(ys) < 20 or len(xs) < 20:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    w = x1 - x0
    left, right = [], []
    for y in range(y0 + int((y1 - y0) * 0.15), y1 - int((y1 - y0) * 0.15), 7):
        for s, e in runs(ink[y, x0:x1 + 1]):
            if e - s < min_run:
                continue
            (left if (s + e) / 2 < w * 0.35 else right).append(e - s)
    if not left or not right:
        return None
    return st.median(left), st.median(right)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+", type=Path)
    ap.add_argument("--sort", action="store_true", help="order by how balanced they are")
    args = ap.parse_args()

    rows = []
    for p in sorted(args.images):
        m = thicknesses(p)
        if m is None:
            print(f"{p.name:44s}  (no ink found)")
            continue
        l, r = m
        rows.append((abs(1 - r / l), l, r, p))

    if args.sort:
        rows.sort(key=lambda t: t[0])
    for dev, l, r, p in rows:
        verdict = "even" if dev < 0.10 else ("slight" if dev < 0.20 else "UNEVEN")
        print(f"{p.name:44s} left {l:5.1f}px  right {r:5.1f}px  ratio {r/l:.2f}  {verdict}")


if __name__ == "__main__":
    main()
