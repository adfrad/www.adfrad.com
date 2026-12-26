# Mark colour variations — web page

Source: `out/WINNER/dgq-mark.svg`. Geometry is byte-identical in every file;
**only the yellow head moves** in `head-*` (bill stays brand orange `#FF7A1C`,
outline and eye stay brand ink `#12100E`). `border-*` is the deliberate
exception: the outline goes pure white or pure black, because the mark's own ink
border is only 1.05:1 against the page charcoal — on a dark page it simply
vanishes. The eye/brow is set to contrast the head, not to match the border.
Two deliberate breaks from "only the yellow moves": coral heads take a **yellow**
bill (orange on coral measured 1.08:1 — the bill vanished), and the dark-headed
`head-*` files take a **white** eye/brow for the same reason.
**Every file is transparent** — no background is painted in.

Regenerate: `~/.venvs/dgq/bin/python make_web_variations.py`

| File | head | bill | border | eye+brow | why |
|---|---|---|---|---|---|
| `dgq-mark--head-coral.svg` | `#FF6B4A` | `#FFC61A` | `#12100E` | `#12100E` | Warm Coral head with a Duck Yellow bill: orange on coral was 1.08:1 and the bill disappeared, so the bill moves to yellow (1.79:1). Still a light-ground mark. |
| `dgq-mark--head-cream.svg` | `#F5F2EB` | `#FF7A1C` | `#12100E` | `#12100E` | Warm Cream head: reads as a light duck with an orange bill. Best of the head-* set on a light ground. |
| `dgq-mark--head-sandstone.svg` | `#9C9588` | `#FF7A1C` | `#12100E` | `#12100E` | Sandstone head. FLAG: orange bill on sandstone is 1.14:1 — the bill nearly disappears. Give it a yellow bill too if you want to use it. |
| `dgq-mark--head-charcoal.svg` | `#232731` | `#FF7A1C` | `#12100E` | `#FFFFFF` | Elevated Charcoal head with a white eye/brow (ink on charcoal was 1.27:1). The ink border still merges on the dark page — use border-white-head-charcoal there. |
| `dgq-mark--head-ink.svg` | `#14161A` | `#FF7A1C` | `#12100E` | `#FFFFFF` | Deep Ink Charcoal head, white eye/brow. Reads as a dark duck with a lit eye; border still merges on the dark page. |
| `dgq-mark--head-white.svg` | `#FFFFFF` | `#FF7A1C` | `#12100E` | `#12100E` | Pure white head, ink border intact. Cleanest on light grounds. |
| `dgq-mark--head-black.svg` | `#000000` | `#FF7A1C` | `#12100E` | `#FFFFFF` | Pure black head, white eye/brow. The most extreme dark variant. |
| `dgq-mark--border-white-head-yellow.svg` | `#FFC61A` | `#FF7A1C` | `#FFFFFF` | `#12100E` | Yellow head, white border, ink eye. The default mark for the dark page. |
| `dgq-mark--border-white-head-coral.svg` | `#FF6B4A` | `#FFC61A` | `#FFFFFF` | `#12100E` | Coral head, white border, ink eye, yellow bill (orange on coral was 1.08:1). |
| `dgq-mark--border-white-head-charcoal.svg` | `#232731` | `#FF7A1C` | `#FFFFFF` | `#FFFFFF` | Charcoal head, white border, white eye — the fix for head-charcoal on dark. |
| `dgq-mark--border-white-head-ink.svg` | `#14161A` | `#FF7A1C` | `#FFFFFF` | `#FFFFFF` | Ink head, white border, white eye. Darkest duck that still reads on the page. |
| `dgq-mark--border-black-head-yellow.svg` | `#FFC61A` | `#FF7A1C` | `#000000` | `#000000` | Yellow head, black border. For light grounds, or inside a cream card. |
| `dgq-mark--border-black-head-coral.svg` | `#FF6B4A` | `#FFC61A` | `#000000` | `#000000` | Coral head, black border, yellow bill. |
| `dgq-mark--border-black-head-cream.svg` | `#F5F2EB` | `#FF7A1C` | `#000000` | `#000000` | Cream head, black border. High contrast on both dark and light grounds. |
| `dgq-mark--border-black-head-white.svg` | `#FFFFFF` | `#FF7A1C` | `#000000` | `#000000` | White head, black border. The ground-agnostic one: 18.78:1 on cream, and the black border still reads on the page charcoal at 1.16:1 — use it on surfaces, not bare background. |
| `dgq-mark--border-black-head-sandstone.svg` | `#9C9588` | `#FF7A1C` | `#000000` | `#000000` | Sandstone head, black border. Muted but legible; bill still collides at 1.14:1. |
| `dgq-mark--bug-grey-20.svg` | `#808080` | `#808080` | `#808080` (opacity 0.2) | `#808080` | Screen bug, 20% opacity. Barely-there watermark. |
| `dgq-mark--bug-grey-35.svg` | `#808080` | `#808080` | `#808080` (opacity 0.35) | `#808080` | Screen bug, 35% opacity. The TV-corner default. |
| `dgq-mark--bug-grey-55.svg` | `#808080` | `#808080` | `#808080` (opacity 0.55) | `#808080` | Screen bug, 55% opacity. For busy or bright backgrounds. |
| `dgq-mark--bug-sandstone-35.svg` | `#9C9588` | `#9C9588` | `#9C9588` (opacity 0.35) | `#9C9588` | Warm-grey bug in palette Sandstone at 35%, if neutral grey feels dead next to the warm palette. |
| `dgq-mark--mono-cream.svg` | `#F5F2EB` | `#F5F2EB` | `#F5F2EB` | `#F5F2EB` | One-colour cream silhouette. Footer, favicon, tiny sizes. |
| `dgq-mark--mono-ink.svg` | `#14161A` | `#14161A` | `#14161A` | `#14161A` | One-colour ink silhouette for light grounds. |
| `dgq-mark--mono-coral.svg` | `#FF6B4A` | `#FF6B4A` | `#FF6B4A` | `#FF6B4A` | One-colour Warm Coral. |
| `dgq-mark--mono-yellow.svg` | `#FFC61A` | `#FFC61A` | `#FFC61A` | `#FFC61A` | One-colour Duck Yellow. |
| `dgq-mark--mono-sandstone.svg` | `#9C9588` | `#9C9588` | `#9C9588` | `#9C9588` | One-colour Sandstone. Disabled / muted state. |

## Picking one

- **Page background `#14161A`** → `border-white-head-yellow`. The mark's own ink
   border `#12100E` is 1.05:1 against the page charcoal, so every `head-*`
   file is a light-ground mark: on the dark page it has no contour.
- **Cards `#232731` / nav** → `border-white-head-*`.
- **Light grounds `#F5F2EB`** → `border-black-head-*`, or any `head-*`.
- **Permanent corner bug** → `bug-grey-35` (see `bug-preview.png`, composited
  over a synthetic frame). 20% for quiet, 55% for busy footage.
- **Footer / favicon / 16–32 px** → `mono-cream` on dark, `mono-ink` on light.

Measured ratios are in `contrast.txt`; `contact-sheet-on-dark.png` and
`contact-sheet-on-light.png` show every file on each ground, and
`contact-sheet.png` proves transparency on a checkerboard.
