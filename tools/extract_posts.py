#!/usr/bin/env python3
"""Extract clean per-post content from inventory/posts.json.

The old Blogger design is discarded by decision — this keeps TEXT and structure
only (headings, lists, code, links, images) and throws away every inline style,
font-family, colour and layout hint. Output is a neutral, semantic subset of
HTML that a fresh design can style from scratch.

Writes:
  content/posts/<slug>.json   {slug,title,published,updated,labels,url,era,body_html}
  content/posts/<slug>.html   cleaned body only (for quick reading)
  content/index.json          all posts' metadata (no body)

Cleaning rules (D-07):
  - Drop <script>, <noscript>, <iframe> (Blogger embeds / gadgets).
  - Unwrap <span>/<font>/<div>: keep inner text, drop inline style/class/id.
  - <br><br> runs -> paragraph breaks; single <br> inside <pre> kept.
  - <pre>/<code> preserved verbatim (whitespace matters).
  - <a> keeps href + title only; lightbox anchors wrapping an <img> collapse
    to the <img> (the full-size image is the link target, already local).
  - <img> keeps src (rewritten to local path via image-map.json if present),
    alt, and nothing else.
  - Lists/tables/headings/b/i/u/strong preserved as tags, no attributes.
  - HTML entities and &nbsp; normalised; trailing whitespace trimmed.
Era tagging (D-11): every post gets an `era` bucket derived from its publish
year — "2009-2012" (49 posts), "2013-2016" (10), "2017-2019" (15). The site
renders this as a subtle vintage notice on old posts; nothing is dropped.
Stdlib only.
"""
import json
import re
from html import unescape
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "inventory" / "posts.json"
MAPFILE = ROOT / "assets-src" / "image-map.json"
IMGDIR = ROOT / "assets-src" / "images"
OUT = ROOT / "content" / "posts"
INDEX = ROOT / "content" / "index.json"

# D-11: era buckets (inclusive year ranges) — all 74 posts migrate, marked by era.
ERAS = ((2009, 2012), (2013, 2016), (2017, 2019))


def era_for(published: str) -> str:
    year = int(published[:4])
    for lo, hi in ERAS:
        if lo <= year <= hi:
            return f"{lo}-{hi}"
    return f"{year}"  # outside known range — never silently drop the post


DROP = {"script", "noscript", "iframe", "style", "object", "embed"}
KEEP_ATTRS = {
    "a": ("href", "title"),
    "img": ("src", "alt"),
}
KEEP_TAGS = {"a", "img", "b", "strong", "i", "em", "u", "pre", "code", "ul",
             "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote",
             "table", "tr", "td", "th", "tbody", "thead", "small", "hr", "p"}
UNWRAP = {"span", "font", "div", "center", "section", "article"}


class Cleaner(HTMLParser):
    def __init__(self, url_map):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.url_map = url_map
        self.skip_depth = 0
        self.a_href_for_img = None

    def handle_starttag(self, tag, attrs):
        if tag in DROP:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        a = dict(attrs)
        if tag in UNWRAP:
            return  # keep inner content, drop the wrapper
        if tag == "br":
            self.out.append("\n")
            return
        if tag in KEEP_TAGS:
            keep = KEEP_ATTRS.get(tag, ())
            parts = []
            for k in keep:
                if k in a and a[k]:
                    v = a[k]
                    if tag == "img" and v in self.url_map and (IMGDIR / self.url_map[v]).exists():
                        v = "assets/images/" + self.url_map[v]
                    parts.append(f'{k}="{v}"')
            if tag == "a":
                self.a_href_for_img = a.get("href")
            self.out.append(f"<{tag}{' ' + ' '.join(parts) if parts else ''}>")

    def handle_endtag(self, tag):
        if tag in DROP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        if tag in UNWRAP:
            return
        if tag == "br":
            return
        if tag in Cleaner.VOID:
            return
        if tag == "a":
            self.a_href_for_img = None
        if tag in KEEP_TAGS:
            self.out.append(f"</{tag}>")

    # void elements: Blogger emits </img> etc.; never pass them through
    VOID = {"img", "br", "hr"}

    def handle_data(self, data):
        if self.skip_depth:
            return
        self.out.append(data)


def tidy(html: str) -> str:
    # normalise nbsp and stray whitespace
    html = html.replace("\u00a0", " ").replace("&nbsp;", " ")
    # collapse runs of blank lines (from <br><br>) into paragraph breaks
    html = re.sub(r"(?:\s*\n\s*){3,}", "\n\n", html)
    # strip empty anchor wrappers that only held whitespace
    html = re.sub(r"<a[^>]*>\s*</a>", "", html)
    # lightbox: an <a> whose only content is an <img> collapses to the img
    # (the href was the full-size image, now downloaded locally)
    html = re.sub(r"<a[^>]*>\s*(<img[^>]*>)\s*</a>", r"\1", html)
    # Blogger emits </img>; it is void
    html = html.replace("</img>", "")
    return html.strip()


def main():
    url_map = json.loads(MAPFILE.read_text()) if MAPFILE.exists() else {}
    entries = json.load(POSTS.open())["feed"].get("entry", [])
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for e in entries:
        url = next((l["href"] for l in e.get("link", []) if l.get("rel") == "alternate"), "")
        slug = url.rstrip("/").split("/")[-1].replace(".html", "")
        raw = e.get("content", {}).get("$t", "")
        p = Cleaner(url_map)
        p.feed(raw)
        body = tidy("".join(p.out))
        meta = {
            "slug": slug,
            "title": unescape(e.get("title", {}).get("$t", "")).strip(),
            "published": e.get("published", {}).get("$t", ""),
            "updated": e.get("updated", {}).get("$t", ""),
            "labels": sorted(c["term"] for c in e.get("category", [])),
            "url": url,
            "era": era_for(e.get("published", {}).get("$t", "1970")),
        }
        (OUT / f"{slug}.json").write_text(json.dumps({**meta, "body_html": body}, indent=1))
        (OUT / f"{slug}.html").write_text(body)
        index.append(meta)
    index.sort(key=lambda m: m["published"], reverse=True)
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(index, indent=1))
    print(f"wrote {len(index)} posts to {OUT} + index")


if __name__ == "__main__":
    main()
