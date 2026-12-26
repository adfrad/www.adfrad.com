# inventory/ — the Blogger source, snapshotted

Read-only faithful snapshot of `www.adfrad.com` (Blogger blog ID
`9083512373957744896`), taken 2026-12-26. Never edit these files; write
transformed output elsewhere (D-02).

| File | Contents |
|---|---|
| `posts.json` | Atom JSON feed, all 74 posts **including full HTML bodies** (`content.$t`), 464 KB |
| `pages.json` | static-pages feed — empty (blog has no pages) |
| `manifest.csv` | one row per post: `published, slug, title, labels, url, has_images` |
| `labels.txt` | 53 labels with post counts, sorted by count |
| `image-urls.txt` | 125 image URLs referenced in post bodies (includes `/sNNNN/` size variants of the same upload — dedupe before downloading) |
| `source-facts.md` | DNS/hosting/platform facts as measured 2026-12-26 |

## Re-fetch recipe (Blogger is still live as of snapshot)

```bash
curl -s 'https://www.adfrad.com/feeds/posts/default?alt=json&max-results=150' -o posts.json
curl -s 'https://www.adfrad.com/feeds/pages/default?alt=json&max-results=150' -o pages.json
# sanity: entries returned must equal openSearch$totalResults (74)
python3 - <<'EOF'
import json
d = json.load(open("posts.json"))["feed"]
print("total:", d["openSearch$totalResults"]["$t"], "entries:", len(d["entry"]))
EOF
```

## Deriving manifest.csv / labels.txt / image-urls.txt

The three derived files come from `posts.json` by script (regex over
`content.$t` for `src="..."` and image-extension URLs; `category[].term` for
labels). When `tools/` grows the extraction script (HANDOFF §7 step 4), it
should regenerate these as a side effect so the snapshot stays reproducible.

## Known feed quirks

- `max-results=150` returns everything in one call; verify no truncation via
  `openSearch$totalResults`.
- The comments feed returns the **plaintext** `Comments are hidden from the
  blog.` — not JSON. That is the finding (no comments to migrate), not an error.
- Post bodies are Blogger-flavoured HTML: inline styles, `<br>` soup,
  `&nbsp;`, images wrapped in `<a>` lightbox links to the `/s1600-h/` variant.
  Expect real cleanup in the conversion step.
