#!/usr/bin/env python3
"""
Colour variations of the winning DuckGoesQuack mark, for the web page.

Three rules, enforced in code:

1. GEOMETRY IS NEVER TOUCHED. The only edits are `fill` values (and, for the
   translucent screen-bug files, one `opacity` attribute on the root <svg>).
   No path is added, removed, moved, reordered or re-traced.
2. ONLY THE YELLOW PART MOVES. In the mark, `shape-1` is the yellow head. In the
   head-* series that is the only path recoloured: the bill keeps brand orange
   #FF7A1C and the outline/eye keep brand ink #12100E. Two deliberate exceptions,
   both forced by measurement: coral heads take a YELLOW bill (orange on coral is
   1.08:1 — the bill vanishes) and the dark-headed files take a WHITE eye/brow (ink
   on near-black is ~1.1:1). The border-* series is the declared exception: the
   outline goes pure white or pure black so a dark head can survive a dark page,
   and the eye+brow is set to contrast the *head*, not to match the border.
3. EVERY OUTPUT IS TRANSPARENT. No background is painted into any file. Each file
   is alpha-tested after rendering.

Series
  head-*      head recoloured to a palette colour; bill + ink untouched
  border-*    white or black border (outline + eye/brow), head recoloured
  bug-*       whole mark one grey, root opacity < 1 — a permanent screen bug
  mono-*      single-colour silhouette

Outputs (out/WINNER/colours/):
  dgq-mark--<series>.svg    the variations
  contact-sheet.png         checkerboard (proof of transparency)
  contact-sheet-on-dark.png every variation on #14161A
  contact-sheet-on-light.png every variation on #F5F2EB
  bug-preview.png           the bug-* files composited over a synthetic video frame
  contrast.txt              WCAG audit + transparency proof
  palette.css               CSS custom properties + context cheat sheet
  VARIANTS.md               the table, generated from this file

Usage:  ~/.venvs/dgq/bin/python make_web_variations.py
"""

from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WINNER_DIR = ROOT / "out" / "WINNER"
MARK = WINNER_DIR / "dgq-mark.svg"          # the winner: 4 paths, transparent
OUT = WINNER_DIR / "colours"
TILE = 240                                   # rendered mark size, px

# --------------------------------------------------------------------------
# Colours
# --------------------------------------------------------------------------
# The mark's own brand inks — these do NOT move in head-*.
BRAND_YELLOW = "#FFC61A"
BRAND_BILL   = "#FF7A1C"
BRAND_INK    = "#12100E"

# modern_indie_dark_mode_palette.md
YELLOW    = "#FFC61A"   # Duck Yellow
CORAL     = "#FF6B4A"   # Warm Coral
INK       = "#14161A"   # Deep Ink Charcoal   (page background)
SURFACE   = "#232731"   # Elevated Charcoal   (cards, nav)
CREAM     = "#F5F2EB"   # Warm Cream          (text)
SAND      = "#9C9588"   # Sandstone           (muted)

WHITE, BLACK = "#FFFFFF", "#000000"
GREY = "#808080"

# Path roles in document order of dgq-mark.svg:
#   shape-1 head (the yellow) | shape-2 bill | shape-3 outline | shape-4 eye+brow
ROLES = ["head", "bill", "outline", "face"]


def head(c, bill=BRAND_BILL, face=BRAND_INK):
    """Only the yellow moves — bill keeps brand orange and the ink stays brand ink,
    unless a variant overrides them (coral heads take a yellow bill; dark heads take
    a white eye, because an ink eye on a near-black head is invisible)."""
    return dict(head=c, bill=bill, outline=BRAND_INK, face=face)


def border(head_c, border_c, face_c, bill_c=BRAND_BILL):
    """Border recoloured; the eye/brow is set to contrast the HEAD, not the border:
    white border + yellow head keeps an ink eye."""
    return dict(head=head_c, bill=bill_c, outline=border_c, face=face_c)


def mono(c):
    return dict(head=c, bill=c, outline=c, face=c)


def bug(grey, op):
    return dict(head=grey, bill=grey, outline=grey, face=grey, opacity=op)


V = []
for n, c, note in [
    ("head-coral",      head(CORAL, bill=YELLOW),
     "Warm Coral head with a Duck Yellow bill: orange on coral was 1.08:1 and the bill "
     "disappeared, so the bill moves to yellow (1.79:1). Still a light-ground mark."),
    ("head-cream",      head(CREAM),
     "Warm Cream head: reads as a light duck with an orange bill. Best of the head-* "
     "set on a light ground."),
    ("head-sandstone",  head(SAND),
     "Sandstone head. FLAG: orange bill on sandstone is 1.14:1 — the bill nearly "
     "disappears. Give it a yellow bill too if you want to use it."),
    ("head-charcoal",   head(SURFACE, face=WHITE),
     "Elevated Charcoal head with a white eye/brow (ink on charcoal was 1.27:1). The "
     "ink border still merges on the dark page — use border-white-head-charcoal there."),
    ("head-ink",        head(INK, face=WHITE),
     "Deep Ink Charcoal head, white eye/brow. Reads as a dark duck with a lit eye; "
     "border still merges on the dark page."),
    ("head-white",      head(WHITE),
     "Pure white head, ink border intact. Cleanest on light grounds."),
    ("head-black",      head(BLACK, face=WHITE),
     "Pure black head, white eye/brow. The most extreme dark variant."),
]:
    V.append(dict(name=n, fills=c, note=note))

# name, head, border, face, bill, note. The eye/brow contrasts the head, not the border.
for n, hc, bc, fc, bl, note in [
    ("border-white-head-yellow",   YELLOW,  WHITE, BRAND_INK, BRAND_BILL,
     "Yellow head, white border, ink eye. The default mark for the dark page."),
    ("border-white-head-coral",    CORAL,   WHITE, BRAND_INK, YELLOW,
     "Coral head, white border, ink eye, yellow bill (orange on coral was 1.08:1)."),
    ("border-white-head-charcoal", SURFACE, WHITE, WHITE, BRAND_BILL,
     "Charcoal head, white border, white eye — the fix for head-charcoal on dark."),
    ("border-white-head-ink",      INK,     WHITE, WHITE, BRAND_BILL,
     "Ink head, white border, white eye. Darkest duck that still reads on the page."),
    ("border-black-head-yellow",   YELLOW,  BLACK, BLACK, BRAND_BILL,
     "Yellow head, black border. For light grounds, or inside a cream card."),
    ("border-black-head-coral",    CORAL,   BLACK, BLACK, YELLOW,
     "Coral head, black border, yellow bill."),
    ("border-black-head-cream",    CREAM,   BLACK, BLACK, BRAND_BILL,
     "Cream head, black border. High contrast on both dark and light grounds."),
    ("border-black-head-white",    WHITE,   BLACK, BLACK, BRAND_BILL,
     "White head, black border. The ground-agnostic one: 18.78:1 on cream, and the "
     "black border still reads on the page charcoal at 1.16:1 — use it on surfaces, "
     "not bare background."),
    ("border-black-head-sandstone", SAND,   BLACK, BLACK, BRAND_BILL,
     "Sandstone head, black border. Muted but legible; bill still collides at 1.14:1."),
]:
    V.append(dict(name=n, fills=border(hc, bc, fc, bl), note=note))

for n, grey, op, note in [
    ("bug-grey-20",       GREY, 0.20, "Screen bug, 20% opacity. Barely-there watermark."),
    ("bug-grey-35",       GREY, 0.35, "Screen bug, 35% opacity. The TV-corner default."),
    ("bug-grey-55",       GREY, 0.55, "Screen bug, 55% opacity. For busy or bright backgrounds."),
    ("bug-sandstone-35",  SAND, 0.35, "Warm-grey bug in palette Sandstone at 35%, if neutral grey "
                                      "feels dead next to the warm palette."),
]:
    V.append(dict(name=n, fills=bug(grey, op), note=note))

for n, c, note in [
    ("mono-cream",     CREAM,   "One-colour cream silhouette. Footer, favicon, tiny sizes."),
    ("mono-ink",       INK,     "One-colour ink silhouette for light grounds."),
    ("mono-coral",     CORAL,   "One-colour Warm Coral."),
    ("mono-yellow",    YELLOW,  "One-colour Duck Yellow."),
    ("mono-sandstone", SAND,    "One-colour Sandstone. Disabled / muted state."),
]:
    V.append(dict(name=n, fills=mono(c), note=note))

# --------------------------------------------------------------------------
# SVG surgery
# --------------------------------------------------------------------------
FILL_RE = re.compile(r'fill="#[0-9A-Fa-f]{6}"')
SVG_TAG_RE = re.compile(r"<svg ")


def load() -> tuple[str, list[str]]:
    text = MARK.read_text()
    found = len(FILL_RE.findall(text))
    if found != len(ROLES):
        raise SystemExit(f"{MARK.name}: expected {len(ROLES)} fills, found {found} — "
                         "the mark changed; refusing to guess.")
    return text


def build(text: str, fills: dict) -> str:
    """Swap the four fills in document order; add root opacity for the bug files."""
    order = [fills[r] for r in ROLES]
    it = iter(order)
    out = FILL_RE.sub(lambda m: f'fill="{next(it)}"', text)
    if next(it, None) is not None:
        raise SystemExit("variant has more fills than the mark has paths")
    if "opacity" in fills:
        out = SVG_TAG_RE.sub(f'<svg opacity="{fills["opacity"]}" ', out, count=1)
    return out


# --------------------------------------------------------------------------
# WCAG helpers
# --------------------------------------------------------------------------
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    r, g, b = (c / 255 for c in rgb(h))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------
def render(svg_text: str, size: int) -> Image.Image:
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=size,
                           output_height=size)
    return Image.open(BytesIO(png)).convert("RGBA")


def transparent_share(img: Image.Image) -> float:
    return img.getchannel("A").histogram()[0] / (img.width * img.height)


def mean_alpha(img: Image.Image) -> float:
    h = img.getchannel("A").histogram()
    return sum(i * c for i, c in enumerate(h)) / (img.width * img.height) / 255


def corners_clear(img: Image.Image) -> bool:
    w, h = img.width, img.height
    return all(img.getpixel(p)[3] == 0 for p in
               [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2), (w // 2, 1), (1, h // 2)])


def over(img, colour):
    base = Image.new("RGBA", img.size, (*rgb(colour), 255))
    base.alpha_composite(img)
    return base.convert("RGB")


def checker(img, cell=16, a="#EDE9E0", b="#CFC9BD"):
    base = Image.new("RGB", img.size, rgb(a))
    d = ImageDraw.Draw(base)
    for y in range(0, img.height, cell):
        for x in range(0, img.width, cell):
            if ((x // cell) + (y // cell)) % 2:
                d.rectangle([x, y, min(x + cell - 1, img.width - 1),
                             min(y + cell - 1, img.height - 1)], fill=rgb(b))
    base.paste(img, (0, 0), img)
    return base


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_sheet(tiles, title, path):
    cols, pad, inner = 4, 20, 16
    label_h, foot_h, top_band = 28, 56, 44
    box = TILE + 2 * inner
    cw, ch = box + pad, label_h + box + foot_h
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * cw + pad, top_band + rows * ch + pad), rgb("#0E1013"))
    d = ImageDraw.Draw(sheet)
    d.text((pad + 4, 12), title, font=font(20), fill=rgb(CREAM))
    for i, (v, img) in enumerate(tiles):
        cx = pad + (i % cols) * cw
        cy = top_band + (i // cols) * ch
        tile = checker(img)
        d.text((cx + 4, cy + 4), v["name"], font=font(18), fill=rgb(CREAM))
        box_y = cy + label_h
        sheet.paste(tile, (cx + inner, box_y + inner))
        f = v["fills"]
        line1 = f"head {f['head']}  bill {f['bill']}"
        line2 = f"border {f['outline']}  eye {f['face']}"
        if "opacity" in f:
            line2 += f"  opacity {f['opacity']}"
        d.text((cx + 4, box_y + box + 8), line1, font=font(14), fill=rgb(SAND))
        d.text((cx + 4, box_y + box + 26), line2, font=font(14), fill=rgb(SAND))
    sheet.save(path)


def video_frame(w, h, kind):
    """Three synthetic 'TV shot' backgrounds to judge a screen bug against."""
    g = Image.linear_gradient("L").resize((w, h))
    frame = Image.new("RGB", (w, h), (0, 0, 0))
    frame.paste(Image.merge("RGB", [g, g, g]), (0, 0))
    scale = {"dark": 0.22, "mid": 0.55, "bright": 0.92}[kind]
    frame = frame.point(lambda p: int(p * scale))
    d = ImageDraw.Draw(frame)
    if kind == "dark":
        d.ellipse([int(w * .12), int(h * .25), int(w * .55), int(h * .95)], fill=(44, 40, 36))
        d.rectangle([int(w * .62), int(h * .10), w, int(h * .55)], fill=(70, 66, 60))
    elif kind == "mid":
        d.rectangle([0, int(h * .62), w, h], fill=(58, 44, 34))
        d.ellipse([int(w * .08), int(h * .18), int(w * .46), int(h * .78)], fill=(122, 96, 66))
        d.ellipse([int(w * .50), int(h * .30), int(w * .80), int(h * .72)], fill=(86, 104, 118))
    else:
        d.rectangle([0, int(h * .70), w, h], fill=(196, 186, 168))
        d.ellipse([int(w * .10), int(h * .10), int(w * .50), int(h * .62)], fill=(238, 232, 218))
        d.rectangle([int(w * .66), 0, w, int(h * .62)], fill=(250, 246, 236))
    return frame


# --------------------------------------------------------------------------
def emit_docs(audit):
    css = [
        "/* DuckGoesQuack — Modern Indie / Dark Mode palette + mark colour variations.",
        "   Generated by make_web_variations.py. Every mark file is transparent.",
        "   head-* change ONLY the yellow; border-* take the outline+eye to white/black. */",
        "",
        ":root {",
        "  /* Brand & accents */",
        f"  --color-duck-yellow: {YELLOW};",
        f"  --color-warm-coral:  {CORAL};",
        "",
        "  /* Backgrounds & surfaces */",
        f"  --color-bg-main:     {INK};",
        f"  --color-bg-surface:  {SURFACE};",
        "",
        "  /* Typography & borders */",
        f"  --color-text-primary: {CREAM};",
        f"  --color-text-muted:   {SAND};",
        "",
        "  /* The mark's own fixed parts */",
        f"  --mark-bill: {BRAND_BILL};",
        f"  --mark-ink:  {BRAND_INK};",
        "}",
        "",
        "/* Which file goes where (all in out/WINNER/colours/) */",
    ] + [f"   {v['name']:<28} " +
         " ".join(f"{k}={x}" for k, x in v["fills"].items()) for v in V] + ["*/", ""]

    css += [
        "/* Screen bug: a permanent corner logo. Files already carry opacity on the",
        "   root <svg>, so just place them; tune with CSS if you need it elsewhere. */",
        ".dgq-bug   { position: fixed; right: 16px; bottom: 16px; width: 72px;",
        "             pointer-events: none; }          /* never block clicks */",
        "@media (prefers-color-scheme: light) { .dgq-bug { opacity: .75; } }",
        "",
        "/* The CSS-driven route: inline a mono-* file and colour it with `color:`. */",
        ".dgq-mark          { color: var(--color-text-primary); }",
        ".dgq-mark--accent  { color: var(--color-duck-yellow); }",
        ".dgq-mark--muted   { color: var(--color-text-muted); }",
        "",
    ]
    (OUT / "palette.css").write_text("\n".join(css))

    md = [
        "# Mark colour variations — web page",
        "",
        "Source: `out/WINNER/dgq-mark.svg`. Geometry is byte-identical in every file;",
        "**only the yellow head moves** in `head-*` (bill stays brand orange `#FF7A1C`,",
        "outline and eye stay brand ink `#12100E`). `border-*` is the deliberate",
        "exception: the outline goes pure white or pure black, because the mark's own ink",
        "border is only 1.05:1 against the page charcoal — on a dark page it simply",
        "vanishes. The eye/brow is set to contrast the head, not to match the border.",
        "Two deliberate breaks from \"only the yellow moves\": coral heads take a **yellow**",
        "bill (orange on coral measured 1.08:1 — the bill vanished), and the dark-headed",
        "`head-*` files take a **white** eye/brow for the same reason.",
        "**Every file is transparent** — no background is painted in.",
        "",
        "Regenerate: `~/.venvs/dgq/bin/python make_web_variations.py`",
        "",
        "| File | head | bill | border | eye+brow | why |",
        "|---|---|---|---|---|---|",
    ]
    for v in V:
        f = v["fills"]
        op = f" (opacity {f['opacity']})" if "opacity" in f else ""
        md.append(f"| `dgq-mark--{v['name']}.svg` | `{f['head']}` | `{f['bill']}` | "
                  f"`{f['outline']}`{op} | `{f['face']}` | {v['note']} |")
    md += [
        "",
        "## Picking one",
        "",
        f"- **Page background `{INK}`** → `border-white-head-yellow`. The mark's own ink",
        f"   border `{BRAND_INK}` is 1.05:1 against the page charcoal, so every `head-*`",
        "   file is a light-ground mark: on the dark page it has no contour.",
        f"- **Cards `{SURFACE}` / nav** → `border-white-head-*`.",
        f"- **Light grounds `{CREAM}`** → `border-black-head-*`, or any `head-*`.",
        "- **Permanent corner bug** → `bug-grey-35` (see `bug-preview.png`, composited",
        "  over a synthetic frame). 20% for quiet, 55% for busy footage.",
        "- **Footer / favicon / 16–32 px** → `mono-cream` on dark, `mono-ink` on light.",
        "",
        "Measured ratios are in `contrast.txt`; `contact-sheet-on-dark.png` and",
        "`contact-sheet-on-light.png` show every file on each ground, and",
        "`contact-sheet.png` proves transparency on a checkerboard.",
        "",
    ]
    (OUT / "VARIANTS.md").write_text("\n".join(md))


# --------------------------------------------------------------------------
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    text = load()
    tiles, audit = [], []

    for v in V:
        svg = build(text, v["fills"])
        (OUT / f"dgq-mark--{v['name']}.svg").write_text(svg)
        img = render(svg, TILE)
        tiles.append((v, img))
        if not corners_clear(img):
            raise SystemExit(f"{v['name']}: something is painted at the canvas edge")

        f = v["fills"]
        op = f.get("opacity", 1.0)
        # effective colour of a translucent mark against each ground
        def mix(c, g):
            a = op
            return "#%02X%02X%02X" % tuple(round(a * x + (1 - a) * y)
                                           for x, y in zip(rgb(c), rgb(g)))
        row = {}
        for gname, g in (("dark", INK), ("light", CREAM)):
            contour_src = f["outline"]
            row[gname] = (f"{ratio(mix(contour_src, g), g):5.2f}:1 merged"
                          if contour_src == g else
                          f"{ratio(mix(contour_src, g), g):5.2f}:1")
            row[gname + "_face"] = f"{ratio(mix(f['face'], g), mix(f['head'], g)):5.2f}:1"
        row["bill"] = f"{ratio(f['bill'], f['head']):5.2f}:1"
        audit.append((v, row, transparent_share(img), mean_alpha(img), op))

    build_sheet(tiles, "DuckGoesQuack — colour variations (checkerboard = transparent)",
                OUT / "contact-sheet.png")
    # explicit single-ground sheets
    for name, g in (("contact-sheet-on-dark.png", INK), ("contact-sheet-on-light.png", CREAM)):
        cols, pad, inner = 4, 20, 16
        label_h, foot_h, top_band = 28, 40, 44
        box = TILE + 2 * inner
        cw, ch = box + pad, label_h + box + foot_h
        rows = -(-len(tiles) // cols)
        sheet = Image.new("RGB", (cols * cw + pad, top_band + rows * ch + pad), rgb("#0E1013"))
        d = ImageDraw.Draw(sheet)
        d.text((pad + 4, 12), f"Every variation on {g}", font=font(20), fill=rgb(CREAM))
        for i, (v, img) in enumerate(tiles):
            cx = pad + (i % cols) * cw
            cy = top_band + (i // cols) * ch
            d.text((cx + 4, cy + 4), v["name"], font=font(18), fill=rgb(CREAM))
            sheet.paste(over(img, g), (cx + inner, cy + label_h + inner))
        sheet.save(OUT / name)

    # bug preview: every bug file against three synthetic backgrounds
    bugs = [(v, img) for v, img in tiles if "opacity" in v["fills"]]
    if bugs:
        cw, chh, pad, lab_l, lab_t = 300, 176, 14, 96, 30
        kinds = [("dark", "dark scene"), ("mid", "mid scene"), ("bright", "bright scene")]
        W = lab_l + len(bugs) * (cw + pad) + pad
        H = lab_t + len(kinds) * (chh + pad) + pad
        strip = Image.new("RGB", (W, H), rgb("#0E1013"))
        d = ImageDraw.Draw(strip)
        for j, (v, _img) in enumerate(bugs):
            d.text((lab_l + j * (cw + pad) + 4, 8), v["name"], font=font(18), fill=rgb(CREAM))
        for i, (kind, label) in enumerate(kinds):
            y = lab_t + i * (chh + pad)
            d.text((6, y + chh // 2 - 9), label, font=font(16), fill=rgb(SAND))
            for j, (v, _img) in enumerate(bugs):
                frame = video_frame(cw, chh, kind)
                bug_img = render(build(text, v["fills"]), 104)
                frame.paste(bug_img, (cw - 104 - 16, 16), bug_img)   # corner, like a real bug
                frame.paste(bug_img, (16, chh - 104 - 16), bug_img)  # and the opposite corner
                strip.paste(frame, (lab_l + j * (cw + pad), y))
        strip.save(OUT / "bug-preview.png")

    lines = ["Colour variations of dgq-mark.svg — only the yellow head moves (border-* "
             "also moves the outline+eye to white/black).",
             "Every file is transparent. Ratios are measured after compositing the "
             "file's own opacity onto the ground.",
             "contour = border vs ground · face = eye/brow vs head · bill = bill vs head", ""]
    hdr = (f"{'variation':<28} {'transp':>7} {'contour@dark':>12} {'contour@light':>13} "
           f"{'face@dark':>10} {'face@light':>11} {'bill':>8}")
    lines += [hdr, "-" * len(hdr)]
    for v, r, share, alpha, op in audit:
        lines.append(f"{v['name']:<28} {share:>6.1%} {r['dark']:>12} {r['light']:>13} "
                     f"{r['dark_face']:>10} {r['light_face']:>11} {r['bill']:>8}")
    lines += ["", "Notes", "-----"]
    for v, _r, _s, _a, _o in audit:
        lines.append(f"{v['name']}: {v['note']}")
    lines.append("")
    (OUT / "contrast.txt").write_text("\n".join(lines))
    print("\n".join(lines))
    emit_docs(audit)
    print(f"\nwrote {len(V)} transparent SVGs + sheets + docs to {OUT}")


if __name__ == "__main__":
    main()
