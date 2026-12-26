#!/usr/bin/env python3
"""Download every image referenced by the Blogger posts into assets-src/images/.

Reads inventory/posts.json (authoritative — re-extracts <img src> from the
actual bodies rather than trusting the pre-derived list), dedupes Blogger's
/sNNNN/ size variants (same upload, different render size: keep the largest),
downloads politely (same pacing discipline as scrape_posts.py), and writes:

  assets-src/images/<file>            the images
  assets-src/image-map.json           { original_url -> local filename }
                                      (every size variant maps to the file)
  assets-src/image-map.csv            flat table for the rewrite step

Blogger URL anatomy:
  https://blogger.googleusercontent.com/img/b/R29vZ2xl/<UPLOAD-ID>/<sNNNN>/name.png
The upload id is the stable part; /s1600-h/ vs /s400/ are variants.
"""
import csv
import json
import random
import re
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "inventory" / "posts.json"
OUTDIR = ROOT / "assets-src" / "images"
MAPJSON = ROOT / "assets-src" / "image-map.json"
MAPCSV = ROOT / "assets-src" / "image-map.csv"
LOG = ROOT / "archive" / "images.log"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
    "Referer": "https://www.adfrad.com/",
}

IMG_RE = re.compile(r'<img[^>]+src="([^"]+)"', re.I)
# base INCLUDES the upload-id segment: /img/b/R29vZ2xl/<UPLOAD-ID>/ ; the
# next segment is the size variant (s320, s1600-h, ...).
BLOGGER_RE = re.compile(r"^(https?://[^/]+/img/[bB]/[^/]+/[^/]+/)([^/]+)/(.+)$")


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def size_rank(s: str) -> int:
    m = re.match(r"s(\d+)", s)
    n = int(m.group(1)) if m else 0
    if "h" in s:  # s1600-h is the "high" original
        n += 100000
    return n


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    posts = json.load(POSTS.open())["feed"].get("entry", [])
    urls = set()
    for e in posts:
        html = e.get("content", {}).get("$t", "")
        urls.update(IMG_RE.findall(html))
    urls = {u for u in urls if u.startswith("http")}
    log(f"{len(urls)} raw image URLs in {len(posts)} posts")

    # group size variants by (base, filename)
    groups: dict[tuple, list[tuple[int, str]]] = defaultdict(list)
    plain: set[str] = set()
    for u in sorted(urls):
        m = BLOGGER_RE.match(u)
        if m:
            base, size, name = m.groups()
            groups[(base, urllib.parse.unquote(name))].append((size_rank(size), u))
        else:
            plain.add(u)
    log(f"deduped to {len(groups)} blogger uploads + {len(plain)} external images")

    url_map: dict[str, str] = {}
    rows = []
    todo = []
    for (base, name), variants in sorted(groups.items()):
        variants.sort(reverse=True)
        best = variants[0][1]
        local = re.sub(r"[^A-Za-z0-9._-]+", "-", urllib.parse.unquote(name))
        # prefix with a short hash of the upload id to avoid name collisions
        hid = re.sub(r"[^A-Za-z0-9]", "", base)[-10:][:8]
        local = f"{hid}-{local}"
        for _, v in variants:
            url_map[v] = local
        rows.append([best, local, len(variants)])
        todo.append((best, local))
    for u in sorted(plain):
        local = re.sub(r"[^A-Za-z0-9._-]+", "-", u.split("/")[-1]) or "img"
        url_map[u] = local
        rows.append([u, local, 1])
        todo.append((u, local))

    for i, (url, local) in enumerate(todo, 1):
        dest = OUTDIR / local
        if dest.exists() and dest.stat().st_size > 100:
            continue
        time.sleep(random.uniform(1.0, 2.5))  # images are cheap; still polite
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            dest.write_bytes(data)
            log(f"[{i}/{len(todo)}] {local} <- {len(data)}B")
        except Exception as exc:
            log(f"[{i}/{len(todo)}] FAIL {url}: {exc}")

    MAPJSON.write_text(json.dumps(url_map, indent=1))
    with MAPCSV.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["best_url", "local", "variants"])
        w.writerows(rows)
    got = len(list(OUTDIR.iterdir()))
    log(f"DONE files={got}/{len(todo)} map entries={len(url_map)}")


if __name__ == "__main__":
    main()
