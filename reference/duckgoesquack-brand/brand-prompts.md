# DuckGoesQuack — Brand Image Prompt Kit

**Brief:** media/content brand, personality-led. Witty & clever (dry humor in a professional
shell), never cartoon-silly. Flat vector minimal, always a literal duck, smug & sly default
expression, icon-only (no text), delivered square 1:1 for podcast artwork and avatars.

**Palette:** ink `#12100E` · duck yellow `#FFC61A` · bill orange `#FF7A1C` · cream `#F7F3EA`

---

## 1. Shared style block

Prepend this to every prompt. It is the consistency engine — the six routes below only swap the
*concept*, never the style.

```
Flat vector logo, geometric minimal, built from simple closed shapes (circles, ovals, single
smooth bezier curves). Solid flat fills only: ink #12100E, duck yellow #FFC61A, bill orange
#FF7A1C, on a flat cream #F7F3EA square background. Generous negative space, uniform visual
weight, generous stroke weights, crisp boolean-geometry edges, no thin hairlines. Centered with
a 15% margin, app-icon safe, must stay legible at 24x24 pixels. Square 1:1 composition.
No text, no letters, no numbers. No gradients, no shadows, no highlights, no outlines, no
texture, no feather detail, no 3D, no photorealism, no background scene, no watermark.
```

**Negative prompt (if the model supports one):**

```
text, letters, typography, gradient, drop shadow, bevel, emboss, glow, 3d render, clay,
photograph, feathers, feather texture, noise, grain, clutter, multiple overlapping elements,
realistic duck, water, pond, landscape, watermark, signature, border, frame
```

---

## 2. The six concept routes

### A — Quack Bubble
*The joke: the bill is the speech-bubble tail. "Duck goes quack" = a duck that speaks.*

```
CONCEPT: A single speech bubble whose tail is a duck bill. The bubble body is a rounded
duck-head circle in duck yellow; where the tail would be, a two-step orange bill juts out and
doubles as the bubble pointer. One small ink dot eye. The whole mark reads as both "a duck" and
"a quote bubble" at the same glance. Extremely reduced, iconic, chat-app-emoji simplicity.
```

**Variations:** A1 bill open (mouth gap) · A2 bill closed, sly · A3 bubble body in ink with a
yellow duck inside it (inverted, for dark mode)

### B — One Eyebrow Up
*The joke: the humor is entirely in the face. Smug, unimpressed, the smartest one present.*

```
CONCEPT: Minimal duck head in three shapes — a large ink-outlined yellow circle for the head,
one horizontal orange oval bill, and one raised straight ink bar for a single cocked eyebrow
above a half-lidded eye. The raised brow is the entire personality: dry, sly, faintly amused.
No beak teeth, no nostrils, no cheek blush, no feathers.
```

**Variations:** B1 half-lidded eye + raised brow · B2 both eyes narrowed to flat lines ·
B3 brow raised and bill slightly open mid-quack

### C — D on the Bill
*The joke: a corporate lettermark that can't stop itself from being a duck.*

```
CONCEPT: A bold geometric letterform mark: a heavy rounded sans-serif initial in ink, with a
flat orange duck bill protruding from its right side at mid-height, and one yellow dot eye
inside the letter's counter. Reads as a confident network lettermark that has a duck sticking
its face out of it. Very thick, very stable, very scalable.
```

**Variations:** C1 bill protruding right · C2 bill as the letter's own stroke terminal ·
C3 yellow letterform on an ink rounded-square tile

### D — Two Ducks, Two Voices
*The joke: a dialogue brand. One duck talks, the other has the take.*

```
CONCEPT: Two duck profiles facing each other in mirror symmetry, forming a compact square
composition. Left duck in solid ink with its bill open (a wedge cut out of the orange bill);
right duck in solid duck yellow with its bill closed and one raised brow. The two heads nearly
touch at the bills, leaving a narrow negative-space channel between them. Balanced, heraldic,
pattern-ready.
```

**Variations:** D1 mirrored pair, open/closed · D2 two ink ducks on yellow field ·
D3 tiled as a seamless repeat pattern for backgrounds

### E — Sound-Quack
*The joke: the duck's body is literally made of broadcast arcs.*

```
CONCEPT: A duck in profile whose body is built from three concentric quarter-arcs of
decreasing thickness, like broadcast or volume-level waves, in ink and duck yellow; the head
is a solid yellow circle with one ink dot eye and a small orange bill. The tail end of the duck
dissolves into the arcs, so the animal reads as a signal being transmitted. Witty, technical,
clean.
```

**Variations:** E1 arcs as the body/tail · E2 arcs radiating from the open bill (quack = sound)
· E3 arcs inside a rounded-square app tile

### F — Mid-Quack Typographic (no letterforms)
*The joke: a wordmark-shaped mark that is actually a duck. Icon-only, so the "type" is faked
with geometry rather than real letters.*

```
CONCEPT: A horizontal mark that reads like a chunky logotype but is pure shape: a row of heavy
rounded ink rectangles and circles of slightly varying height, like abstract letter blocks,
where the final block is a duck head with an open orange bill — the last "letter" quacks. Flat,
architectural, deadpan. Absolutely no real letters, numbers, or glyphs anywhere.
```

**Variations:** F1 five blocks, last one a duck · F2 blocks in two rows (stacked) ·
F3 duck head separated from the block row by a single yellow dot (a full stop / quack beat)

---

## 3. Mascot character sheet

One character, six expressions, one geometry. Prompt per expression, or all six in a grid:

```
Character sheet of ONE consistent flat vector duck mascot, six head-and-shoulders expressions
arranged in a 3x2 grid on flat cream #F7F3EA, each expression identical in shape and scale,
only the eyes and bill changing. Fixed geometry: round yellow head, one wide flat orange oval
bill, single ink dot eye per side, one thin ink eyebrow bar, no feathers, no wings detail, no
neck. Expressions, in order: (1) smug half-lidded smirk, (2) sly raised single brow,
(3) deadpan flat stare, (4) mid-quack with bill open as a wedge, (5) skeptical narrowed eyes,
(6) delighted with eyes squeezed shut and bill wide open. Same palette, flat fills only, no
text, no labels, no numbers under the cells, no gradients, no shadows.
```

---

## 4. How to spin variations

Once a route wins, generate variations along exactly three axes so the set stays comparable:

1. **Inversion** — yellow-on-ink, ink-on-yellow, yellow-on-cream, ink-on-cream. Four lockups per mark.
2. **Reduction** — full mark → head only → bill/eye only. This is the 24px favicon test.
3. **Container** — loose mark, circle badge, rounded-square app tile, podcast 1:1 with a wide ink band.

Anything outside these three axes (new concepts, new palettes, 3D, illustration styles) is a
different conversation — keep it out of the variation batch so you can actually compare results.

## 5. Acceptance checklist per generated image

- [ ] Reads as a duck at a glance, from across the room
- [ ] Still legible at 24×24 px (shrink it before judging)
- [ ] Survives one-color printing (trace it in solid ink only)
- [ ] No accidental text, letters, or glyph artifacts
- [ ] Flat fills only — no gradient, shadow, or bevel smuggled in
- [ ] Fits a square with breathing room, nothing clipped
- [ ] The joke is visible but the mark is not a caricature
