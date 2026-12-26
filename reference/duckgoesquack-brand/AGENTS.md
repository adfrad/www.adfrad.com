# DuckGoesQuack brand assets — agent instructions

Two documents hold this project's memory. Read both before changing anything:

- **`HANDOFF.md`** — what is locked (the mark geometry, the palette, the
  border-colour rule), what was tried and rejected, and what remains.
- **`LEARNINGS.md`** — technical gotchas from the generation runs.

## The update protocol — do this, don't be asked

- Any **decision with a real alternative** (a new mark variant, a palette change,
  a new expression, a tooling change) gets an entry in `HANDOFF.md` in the same
  commit as the change, with what was rejected and why. Supersede entries by
  citing them; never rewrite history.
- Any **measurement** (contrast ratio, stroke weight, bounding box) goes into
  `HANDOFF.md` with how it was obtained, so nobody re-derives it differently.
- Any **bug or dead end** goes into `LEARNINGS.md`.
- If a document is wrong, fix it in the commit that proves it wrong.

## Hard rules

- Do not re-trace, re-order or nudge a path in the locked mark. Author new
  files; never edit `out/dgq-mark.svg`.
- Palette is closed. No fifth colour, no gradients, no shadows, no 3D.
- Never cream/white text on yellow; never sandstone on yellow (1.89:1).
- On the dark page charcoal background, use `border-white-*` variants — the
  mark's own ink border is 1.05:1 against it.

## Downstream

The website at `/home/adam/sites/duckgoesquack/` copies marks from
`out/WINNER/`. If you change a winner file, re-copy it there and re-run that
project's `tools/check.js`.
