#!/usr/bin/env python3
"""Build the adfrad.com static site into dist/ (Terminal Editorial, D-18).

Stdlib only; runs locally and on the Cloudflare Pages builder
(`python3 tools/build_site.py`, output dir `dist`).

Inputs : content/index.json + content/posts/*.json (D-07/D-11),
         assets-src/images/ (D-08), assets/fonts/ (D-18),
         WINNER wordmark (D-16, inlined with currentColor).
Outputs: dist/ with /<slug>/ pages, index, label pages, 404, _redirects
         (D-17: 301 map from Blogger paths), _headers (noindex until the
         domain attach — delete at cutover), sitemap, robots, assets/.

Canonicals are extensionless (duckgoesquack D-21); visible hrefs keep
/index.html so python3 -m http.server resolves them locally.
"""
import html as html_mod
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
SITE = "https://www.adfrad.com"          # final domain (canonical target)
CONTENT = ROOT / "content"
IMG_SRC = ROOT / "assets-src" / "images"
MARK = ROOT / "experiments/adfrad-logo/out/WINNER/adfrad-wordmark.svg"

ERA_NOTE = {
    "2009-2012": "Posted in the 2009–2012 era — the tech may be extinct; "
                 "the post is kept exactly as published.",
    "2013-2016": "Mid-era post — verify anything time-sensitive before trusting it.",
    "2017-2019": "Archive post — written before the blog went quiet.",
}

def esc(s):
    return html_mod.escape(s, quote=True)

def wordmark_svg():
    svg = MARK.read_text()
    svg = svg.replace('fill="#111112"', 'fill="currentColor"')
    m = re.search(r'viewBox="([^"]+)"', svg).group(1)
    _, _, w, h = (float(v) for v in m.split())
    return (f'<svg class="mark" viewBox="{m}" role="img" aria-label="adfrad" '
            f'width="{w/8:.0f}" height="{h/8:.0f}">'
            + re.search(r'<path[^>]*>', svg).group(0).rstrip("/>") + "/></svg>")

def page(title, desc, body, path, noindex=False):
    canon = f"{SITE}/{path}".rstrip("/")
    ni = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — adfrad</title>
<meta name="description" content="{esc(desc[:157])}">
<link rel="canonical" href="{canon}">
{ni}<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<header class="site-head"><a class="brand" href="/index.html">{MARK_SVG}</a>
<nav><a href="/index.html">archive</a><a href="/labels/index.html">labels</a></nav>
</header>
<main>
{body}
</main>
<footer>adfrad — sysadmin field notes, 2009–2019. Migrated intact from Blogger.</footer>
</body>
</html>
"""

def rewrite_body(body_html, url_to_slug):
    # root-relative images
    body_html = body_html.replace('src="assets/images/', 'src="/assets/images/')
    # internal Blogger links -> clean paths
    def fix(m):
        path = m.group(1)
        return url_to_slug.get(path, m.group(0))
    body_html = re.sub(
        r'href="https?://(?:www\.)?adfrad\.com(/[^"]*)"',
        lambda m: f'href="/{url_to_slug[m.group(1)]}"' if m.group(1) in url_to_slug else m.group(0),
        body_html)
    return body_html

def build():
    posts = json.loads((CONTENT / "index.json").read_text())
    posts.sort(key=lambda p: p["published"], reverse=True)
    url_to_slug = {p["url"].split("adfrad.com", 1)[1]: p["slug"]
                   for p in posts if "adfrad.com" in p["url"]}
    by_label = {}
    for p in posts:
        for l in p["labels"]:
            by_label.setdefault(l, []).append(p)

    global MARK_SVG
    MARK_SVG = wordmark_svg()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # ---- assets
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(IMG_SRC, OUT / "assets/images")
    (OUT / "assets/favicon.svg").write_text(
        (ROOT / "experiments/adfrad-logo/out/WINNER/adfrad-mark-a--ink.svg")
        .read_text().replace('fill="#111112"', 'fill="currentColor"'))

    # ---- posts
    for p in posts:
        d = json.loads((CONTENT / "posts" / f"{p['slug']}.json").read_text())
        body = rewrite_body(d["body_html"], url_to_slug)
        date = p["published"][:10]
        labels = " ".join(
            f'<a class="tag" href="/labels/{l.lower().replace(" ", "-")}/index.html">{esc(l)}</a>'
            for l in p["labels"])
        main = f"""<article>
<h1>{esc(p['title'])}</h1>
<p class="meta">{date} · {labels}</p>
<p class="era">{ERA_NOTE.get(p.get('era',''), '')}</p>
<div class="post-body">
{body}
</div>
<p class="back"><a href="/index.html">← archive</a></p>
</article>"""
        (OUT / p["slug"]).mkdir()
        (OUT / p["slug"] / "index.html").write_text(
            page(p["title"], re.sub(r"<[^>]+>", " ", body), main, p["slug"]))

    # ---- index (grouped by year)
    items, year = [], None
    for p in posts:
        y = p["published"][:4]
        if y != year:
            if year: items.append("</ul>")
            items.append(f'<h2 class="year">{y}</h2><ul class="posts">')
        items.append(
            f'<li><span class="date">{p["published"][5:10]}</span> '
            f'<a href="/{p["slug"]}/index.html">{esc(p["title"])}</a></li>')
    items.append("</ul>")
    idx = ('<h1>Archive</h1><p class="meta">74 posts, 2009–2019. Every fix '
           'kept as published, era-tagged.</p>' + "\n".join(items))
    (OUT / "index.html").write_text(
        page("Sysadmin field notes", "adfrad — a decade of sysadmin fixes, "
             "kept as published.", idx, ""))

    # ---- labels
    (OUT / "labels").mkdir()
    lis = "\n".join(
        f'<li><a href="/labels/{l.lower().replace(" ", "-")}/index.html">{esc(l)}</a> '
        f'<span class="count">{len(ps)}</span></li>'
        for l, ps in sorted(by_label.items(), key=lambda kv: (-len(kv[1]), kv[0])))
    (OUT / "labels" / "index.html").write_text(
        page("Labels", "All labels.", f"<h1>Labels</h1><ul class='posts'>{lis}</ul>",
             "labels"))
    for l, ps in by_label.items():
        ls = l.lower().replace(" ", "-")
        (OUT / "labels" / ls).mkdir(exist_ok=True)
        lis = "\n".join(
            f'<li><span class="date">{p["published"][:10]}</span> '
            f'<a href="/{p["slug"]}/index.html">{esc(p["title"])}</a></li>'
            for p in ps)
        (OUT / "labels" / ls / "index.html").write_text(
            page(f"Label: {l}", f"Posts labelled {l}.",
                 f"<h1>{esc(l)}</h1><ul class='posts'>{lis}</ul>",
                 f"labels/{ls}"))

    # ---- 404, redirects, headers, sitemap, robots
    (OUT / "404.html").write_text(
        page("Not found", "Page not found.",
             "<h1>404</h1><p>That page isn't here. <a href='/index.html'>Archive</a> "
             "might have what you want.</p>", "404", noindex=True))
    reds = ["# Blogger-era paths -> clean URLs (D-17). Generated by tools/build_site.py."]
    for p in posts:
        old = p["url"].split("adfrad.com", 1)[1]
        reds.append(f"{old} /{p['slug']}/ 301")
    (OUT / "_redirects").write_text("\n".join(reds) + "\n")
    (OUT / "_headers").write_text(
        "# DELETE THIS FILE AT DOMAIN CUTOVER — cannot be scoped by hostname.\n"
        "# Keeps the pages.dev preview out of search while Blogger still serves.\n\n"
        "/*\n  X-Robots-Tag: noindex, nofollow\n")
    sm = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in posts:
        sm.append(f"<url><loc>{SITE}/{p['slug']}</loc>"
                  f"<lastmod>{p['published'][:10]}</lastmod></url>")
    sm.append(f"<url><loc>{SITE}/</loc></url><url><loc>{SITE}/labels</loc></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm) + "\n")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "
                                    f"{SITE}/sitemap.xml\n")

    # ---- stylesheet
    (OUT / "assets/site.css").write_text(STYLE)
    n = sum(1 for _ in OUT.rglob("*.html"))
    print(f"built {n} html pages -> {OUT}")

STYLE = """
@import url("/assets/fonts/fonts.css");
:root{
  --bg:#FAFAFA; --surface:#FFFFFF; --text:#14161A; --muted:#5A564F;
  --border:#E4E1DA; --accent:#A16207; --accent2:#C2410C; --code-bg:#F0EEE9;
  --mono:'JetBrains Mono',monospace; --sans:'IBM Plex Sans',sans-serif;
}
@media (prefers-color-scheme: dark){:root{
  --bg:#14161A; --surface:#232731; --text:#F5F2EB; --muted:#9C9588;
  --border:#2E333D; --accent:#FFC61A; --accent2:#FF6B4A; --code-bg:#1B1E24;
}}
*{box-sizing:border-box}
body{margin:0;font:400 17px/1.65 var(--sans);color:var(--text);background:var(--bg);
 max-width:72ch;margin-inline:auto;padding:0 1.25rem}
.site-head{display:flex;align-items:baseline;justify-content:space-between;
 padding:1.5rem 0 .75rem;border-bottom:1px solid var(--border)}
.brand{color:var(--text)} .brand .mark{display:block;width:150px;height:auto}
nav{font:500 13px/1 var(--mono);text-transform:lowercase;letter-spacing:.04em}
nav a{color:var(--muted);text-decoration:none;margin-left:1.25rem}
nav a:hover{color:var(--accent)}
h1{font-size:1.7rem;line-height:1.25;margin:.6em 0 .2em}
h2{font-size:1.25rem;margin:1.4em 0 .4em}
h3{font-size:1.05rem}
a{color:var(--accent)} a:hover{color:var(--accent2)}
.meta,.year,.count,.era,.back,.date{font-family:var(--mono);font-size:.8rem;color:var(--muted)}
.era{background:var(--code-bg);border-left:3px solid var(--accent);padding:.5rem .75rem;
 border-radius:3px;font-size:.75rem;line-height:1.5}
.year{font:600 1.05rem var(--mono);color:var(--muted);border-bottom:1px solid var(--border);
 padding-bottom:.25rem}
ul.posts{list-style:none;padding:0;margin:.25rem 0 1.5rem}
ul.posts li{margin:.4rem 0}
.date{display:inline-block;min-width:3.5em}
.tag{font:400 .75rem var(--mono);background:var(--code-bg);border-radius:3px;
 padding:.1rem .45rem;margin-right:.3rem;text-decoration:none}
.post-body img{max-width:100%;height:auto;border:1px solid var(--border)}
pre{background:var(--code-bg);padding:.75rem 1rem;overflow-x:auto;border-radius:4px;
 font:400 .85rem/1.55 var(--mono)}
code{font:.9em var(--mono)} pre code{font:inherit}
blockquote{border-left:3px solid var(--border);margin-inline:1rem;padding-left:1rem;color:var(--muted)}
footer{border-top:1px solid var(--border);margin-top:3rem;padding:1rem 0 2rem;
 font:400 .78rem var(--mono);color:var(--muted)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (prefers-reduced-motion: no-preference){a{transition:color .15s}}
"""

if __name__ == "__main__":
    build()
