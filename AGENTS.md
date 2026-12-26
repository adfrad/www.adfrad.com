# www.adfrad.com migration — agent instructions

**`HANDOFF.md` in this directory is this project's memory. It is not optional
background and it is not a one-time read.**

## Read first

Before touching anything here, read `HANDOFF.md` in full — §1 (state of play)
and §7 (open work) at minimum. It holds the numbered decision log, the measured
facts about the source site and infrastructure, every bug already found, and the
next actions in priority order. `LEARNINGS.md` holds technical gotchas already
paid for in lost hours, imported from the duckgoesquack project and growing
locally.

## The update protocol — do this, don't be asked

You are responsible for keeping `HANDOFF.md` true. Do not wait to be reminded.

1. **On starting work** — skim §1 and §7 so you know what is done and what is
   next. Re-verify anything time-sensitive (auth tokens, DNS) before acting on it.

2. **Whenever you make a decision with a real alternative** — content pipeline,
   URL scheme, image handling, design/brand direction, Pages config, what to
   keep vs drop, how something is verified — append a `D-nn` entry to §3
   **in the same commit as the change**. Write what was rejected and why, not
   just what was chosen. If you overturn an existing decision, add a new entry
   that cites and supersedes it; never delete or rewrite the old one.

3. **Whenever you measure something** — counts, contrast ratios, deploy times,
   file sizes, DNS answers — put the number in §4 with how it was obtained, so
   nobody re-derives it differently.

4. **Whenever you fix a bug** — add a row to §6 with cause and fix, especially
   if the cause was non-obvious.

5. **Before pushing** — append a dated entry to §8 Session log: what changed,
   what was tried and rejected, verification result. Update §1 State of play to
   match reality.

6. **If you find the document wrong** — fix it immediately, in the commit that
   proves it wrong. A stale handoff doc is worse than none.

Keep it terse. Facts, numbers, rejections — not narrative. If a section is
growing into prose, move it to a README next to the thing it describes and
leave a pointer.

## Experimentation rules

- All throwaway work goes in `experiments/` in a directory prefixed with `_`
  (e.g. `experiments/_logo_draft1`). Anything not under `_` in `experiments/`
  is a keeper; the final choice is copied to `experiments/WINNER/` with a
  README saying why.
- Never edit files under `inventory/` — they are a faithful snapshot of the
  source. Transformations write to new locations.
- Scratch output that proves a point gets its measurement recorded in
  `HANDOFF.md` §4 before the scratch dir is deleted.

## Hard rules (full list and rationale in HANDOFF.md §2)

- `inventory/` is read-only source data.
- Do not invent legally load-bearing facts (company number, VAT, real people,
  addresses) in migrated copy.
- The live Blogger site keeps serving until the cutover is verified; do not
  change DNS at the registrar without an explicit go-ahead.
- Secrets (registrar logins, API keys) never go in this repo. Secrets live in
  `~/.config/…` files with mode 600, and `HANDOFF.md` records *where* they are,
  not *what* they are.
- `/scripts` is a network mount that **rejects symlinks** — no venvs, no
  symlinked assets here (this bit duckgoesquack; see LEARNINGS.md §5).
