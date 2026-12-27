#!/usr/bin/env python3
"""Build the adfrad.com static site into dist/ (Terminal Editorial, D-18).

Stdlib only; runs locally and on the Cloudflare Pages builder
(`python3 tools/build_site.py`, output dir `dist`).

v2 (session 2h): graphical homepage — hero with the vertical fan mark,
article PANELS (cards with excerpt + era/label chips), and client-side
search over a build-time `assets/search.json` (self-hosted, no third-party
JS). Everything else as before: /<slug>/ posts, _redirects (D-17), _headers
(noindex until cutover), extensionless canonicals (D-21).
"""
import html as html_mod
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
SITE = "https://www.adfrad.com"
CONTENT = ROOT / "content"
IMG_SRC = ROOT / "assets-src" / "images"
WINNER = ROOT / "experiments/adfrad-logo/out/WINNER"

ERA_NOTE = {
    "2009-2012": "2009–2012 era — the tech may be extinct; kept as published.",
    "2013-2016": "Mid-era post — verify anything time-sensitive.",
    "2017-2019": "Archive post — written before the blog went quiet.",
}

def esc(s):
    return html_mod.escape(s, quote=True)

def strip_tags(h):
    t = re.sub(r"<[^>]+>", " ", h)
    t = html_mod.unescape(t)
    return re.sub(r"\s+", " ", t).strip()

def excerpt(text, n=150):
    cut = text[: n + 40]
    words = cut.split(" ")
    out = " ".join(words[:n // 1])
    return (out[:n].rsplit(" ", 1)[0] + "…") if len(out) > n else out

def svg_current_color(path):
    return path.read_text().replace('fill="#111112"', 'fill="currentColor"')

def inline_svg(path, cls):
    body = svg_current_color(path)
    vb = re.search(r'viewBox="([^"]+)"', body).group(1)
    inner = "".join(re.findall(r"<path[^>]*>", body))
    return f'<svg class="{cls}" viewBox="{vb}" aria-hidden="true">{inner}</svg>'

MARK_SVG = FAN_SVG = FAN5_SVG = A_SVG = ""

def fan5col_svg():
    """5-colour fan built from the frozen WINNER path (self-contained — the
    scratch duck-fan files are gitignored, the Pages runner only has the
    repo). Geometry = approved fan5-lin: 90/67.5/45/22.5/0 deg about the
    a-pivot; canvas = union of rotated mark bbox + 40 pad (matches
    fan5-lin--ink-transparent.svg). Per-layer CSS vars keep every layer
    visible in each mode."""
    import math
    d = re.search(r'd="([^"]+)"', (WINNER / "adfrad-wordmark.svg").read_text()).group(1)
    x0, y0, w, h = 104.0, 213.0, 1127.0, 310.0
    px, py = 231.0, 403.0
    angles = [90.0, 67.5, 45.0, 22.5, 0.0]
    xs, ys = [], []
    for a in angles:
        r = math.radians(-a)
        c, s = math.cos(r), math.sin(r)
        for x in (x0, x0 + w):
            for y in (y0, y0 + h):
                dx, dy = x - px, y - py
                xs.append(px + dx * c - dy * s); ys.append(py + dx * s + dy * c)
    pad = 40.0
    vb = (f"{min(xs)-pad:.1f} {min(ys)-pad:.1f} "
          f"{max(xs)-min(xs)+2*pad:.1f} {max(ys)-min(ys)+2*pad:.1f}")
    els = []
    for n, a in enumerate(reversed(angles), 1):  # back first -> fan5..fan1
        els.append(f'<path transform="rotate({-a:.2f},{px},{py})" '
                   f'fill="var(--fan{6-n})" fill-rule="evenodd" d="{d}"/>')
    return (f'<svg class="fan" viewBox="{vb}" aria-hidden="true">'
            + "".join(els) + "</svg>")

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
<header class="site-head">
<a class="brand" href="/index.html">{MARK_SVG}</a>
<nav><a href="/index.html#grid">archive</a><a href="/labels/index.html">labels</a>
<a href="/index.html#search" class="nav-search">search</a></nav>
</header>
<main>
{body}
</main>
<footer><span class="foot-mark">{A_SVG}</span> adfrad — sysadmin field notes,
2009–2019 · migrated intact from Blogger</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""

def rewrite_body(body_html, url_to_slug):
    body_html = body_html.replace('src="assets/images/', 'src="/assets/images/')
    body_html = re.sub(
        r'href="https?://(?:www\.)?adfrad\.com(/[^"]*)"',
        lambda m: f'href="/{url_to_slug[m.group(1)]}"' if m.group(1) in url_to_slug else m.group(0),
        body_html)
    return cmdify(body_html)


CMD_START = re.compile(
    r"^(enable|username|password|line|service|no|ip|interface|router|access-class"
    r"|global|static|sudo|apt|apt-get|yum|dnf|systemctl|chmod|chown|cd|mkdir|echo"
    r"|cat|vim|nano|iptables|ssh|scp|git|python|pip|curl|wget|mount|umount|fdisk"
    r"|dd|grep|sed|awk|export|source|exit|write|copy|banner|hostname|crypto|domain"
    r"|logging|snmp|ntp|vlan|switchport|permit|deny|class|policy|access-list|isakmp"
    r"|transform|bgp|ospf|key|peer|group|mode|auth|vrf|route|nat|pat|object|same"
    r"-security|nat-control|crypto)\b")

def is_cmd(line):
    """Heuristic: a line the reader should type (config/CLI), not prose.
    Must contain no HTML tags (checked by caller) and no sentence punctuation
    at the end. Leading whitespace (kept by the extractor) counts as a signal."""
    s = line.strip()
    if not s or len(s) > 120 or re.search(r"[.!?:,]$", s):
        return False
    return bool(
        ("<" in s and ">" in s) or re.search(r"[0-9a-fA-F]{16,}", s)
        or re.match(r"^(\S+[#>$]\s|[$#>]\s)", s) or CMD_START.match(s)
        or line != line.lstrip())

REAL_TAG = re.compile(r"</?(?:a|img|pre|code|b|strong|i|em|u|h[1-6]|ul|ol|li"
                      r"|table|tr|td|th|tbody|thead|blockquote|small|hr|p)\b")

def cmdify(body):
    """Wrap runs of command-looking text blocks in <pre class=cmd> boxes.
    Existing <pre> blocks are protected. Escaping inside the box also fixes
    <placeholder> text the browser used to swallow as a fake tag."""
    parts = re.split(r"(<pre.*?</pre>)", body, flags=re.S)
    for i, part in enumerate(parts):
        if i % 2:
            continue
        blocks = re.split(r"\n\n+", part)
        out, j = [], 0
        while j < len(blocks):
            b = blocks[j]
            lines = [l for l in b.split("\n") if l.strip()]
            if lines and not REAL_TAG.search(b) and all(is_cmd(l) for l in lines):
                group = [b]
                j += 1
                while j < len(blocks):
                    nb = blocks[j]
                    nl = [l for l in nb.split("\n") if l.strip()]
                    if nl and not REAL_TAG.search(nb) and all(is_cmd(l) for l in nl):
                        group.append(nb)
                        j += 1
                    else:
                        break
                joined = "\n".join(g.strip("\n") for g in group)
                out.append('<pre class="cmd">'
                           + html_mod.escape(joined, quote=False) + "</pre>")
            else:
                out.append(b)
                j += 1
        parts[i] = "\n\n".join(out)
    return "".join(parts)

def card(p):
    return f"""<a class="card" href="/{p['slug']}/index.html">
<span class="card-date">{p['published'][:10]}</span>
<h3>{esc(p['title'])}</h3>
<p class="excerpt">{esc(p['_excerpt'])}</p>
<span class="chips"><span class="chip era">{p['era']}</span>""" + \
        "".join(f'<span class="chip">{esc(l)}</span>' for l in p["labels"][:3]) + \
        "</span></a>"

def build():
    global MARK_SVG, FAN_SVG, FAN5_SVG, A_SVG
    posts = json.loads((CONTENT / "index.json").read_text())
    posts.sort(key=lambda p: p["published"], reverse=True)
    for p in posts:
        p["_body_text"] = strip_tags(
            (CONTENT / "posts" / f"{p['slug']}.json").read_text()
            and json.loads((CONTENT / "posts" / f"{p['slug']}.json").read_text())["body_html"])
        p["_excerpt"] = excerpt(p["_body_text"])
    url_to_slug = {p["url"].split("adfrad.com", 1)[1]: p["slug"]
                   for p in posts if "adfrad.com" in p["url"]}
    by_label = {}
    for p in posts:
        for l in p["labels"]:
            by_label.setdefault(l, []).append(p)

    MARK_SVG = inline_svg(WINNER / "adfrad-wordmark.svg", "mark")
    FAN_SVG = inline_svg(WINNER / "adfrad-wordmark-vertical--ink.svg", "fan")
    FAN5_SVG = fan5col_svg()
    A_SVG = inline_svg(WINNER / "adfrad-mark-a--ink.svg", "amark")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(IMG_SRC, OUT / "assets/images")
    (OUT / "assets/favicon.svg").write_text(
        svg_current_color(WINNER / "adfrad-mark-a--ink.svg"))

    # ---- posts
    for p in posts:
        d = json.loads((CONTENT / "posts" / f"{p['slug']}.json").read_text())
        body = rewrite_body(d["body_html"], url_to_slug)
        labels = " ".join(
            f'<a class="tag" href="/labels/{l.lower().replace(" ", "-")}/index.html">{esc(l)}</a>'
            for l in p["labels"])
        main = f"""<article>
<h1>{esc(p['title'])}</h1>
<p class="meta">{p['published'][:10]} · {labels}</p>
<p class="era">{ERA_NOTE.get(p.get('era',''), '')}</p>
<div class="post-body">
{body}
</div>
<p class="back"><a href="/index.html">← archive</a></p>
</article>"""
        (OUT / p["slug"]).mkdir()
        (OUT / p["slug"] / "index.html").write_text(
            page(p["title"], p["_excerpt"], main, p["slug"]))

    # ---- homepage: hero + search + panels
    cards = "\n".join(card(p) for p in posts)
    idx = f"""<section class="hero">
<div class="hero-text">
<h1>sysadmin<br>field notes</h1>
<p>Seventy-four fixes from a decade in the trenches — Exchange to Cisco ASA,
Android root jobs to Graylog ports. Every post kept exactly as published,
era-tagged, and searchable.</p>
</div>
<div class="hero-mark">{FAN5_SVG}</div>
</section>
<section class="search-wrap" id="search">
<input id="q" type="search" placeholder="search 74 posts — try “exchange”, “cisco”, “android”…"
       autocomplete="off" aria-label="Search posts">
<div id="search-count" class="meta" aria-live="polite"></div>
</section>
<section class="panels" id="grid">
{cards}
</section>
<section class="panels hidden" id="results"></section>
<script src="/assets/search.js" defer></script>"""
    (OUT / "index.html").write_text(
        page("Sysadmin field notes", "adfrad — a decade of sysadmin fixes, "
             "kept as published, searchable.", idx, ""))

    # ---- search index + client
    idx_data = [{"s": p["slug"], "t": p["title"], "d": p["published"][:10],
                 "e": p["era"], "l": p["labels"], "x": p["_excerpt"],
                 "b": p["_body_text"][:1200]} for p in posts]
    (OUT / "assets/search.json").write_text(
        json.dumps(idx_data, ensure_ascii=False, separators=(",", ":")))
    (OUT / "assets/search.js").write_text(SEARCH_JS)
    (OUT / "assets/site.js").write_text(SITE_JS)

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
             f'<div class="nf">{FAN5_SVG}<div><h1>404</h1><p>That page isn\'t here. '
             '<a href="/index.html">← the archive</a> might have what you want.</p></div></div>',
             "404", noindex=True))
    reds = ["# Blogger-era paths -> clean URLs (D-17). Generated by tools/build_site.py."]
    for p in posts:
        reds.append(f"{p['url'].split('adfrad.com', 1)[1]} /{p['slug']}/ 301")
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

    (OUT / "assets/site.css").write_text(STYLE)
    n = sum(1 for _ in OUT.rglob("*.html"))
    print(f"built {n} html pages -> {OUT}")

SITE_JS = """
document.querySelectorAll('pre').forEach(pre => {
  const btn = document.createElement('button');
  btn.className = 'copybtn'; btn.type = 'button'; btn.textContent = 'copy';
  btn.setAttribute('aria-label', 'Copy code to clipboard');
  btn.addEventListener('click', async () => {
    const text = [...pre.childNodes].filter(n => n !== btn)
      .map(n => n.textContent).join('');
    try { await navigator.clipboard.writeText(text); btn.textContent = 'copied ✓'; }
    catch { btn.textContent = 'select + ctrl-c'; }
    setTimeout(() => btn.textContent = 'copy', 1500);
  });
  pre.appendChild(btn);
});
"""

SEARCH_JS = """
(async function(){
  const q=document.getElementById('q'), grid=document.getElementById('grid'),
        res=document.getElementById('results'), count=document.getElementById('search-count');
  if(!q) return;
  let posts=null;
  const esc=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const card=p=>`<a class="card" href="/${p.s}/index.html"><span class="card-date">${p.d}</span><h3>${esc(p.t)}</h3><p class="excerpt">${esc(p.x)}</p><span class="chips"><span class="chip era">${p.e}</span>${p.l.slice(0,3).map(l=>`<span class="chip">${esc(l)}</span>`).join('')}</span></a>`;
  const score=(p,terms)=>{let s=0;const t=p.t.toLowerCase(),b=p.b.toLowerCase(),ls=p.l.join(' ').toLowerCase();
    for(const w of terms){ if(t.includes(w))s+=8; if(ls.includes(w))s+=5; if(b.includes(w))s+=1;} return s;};
  q.addEventListener('input',()=>{
    const terms=q.value.toLowerCase().split(/\\s+/).filter(Boolean);
    if(!terms.length){grid.classList.remove('hidden');res.classList.add('hidden');count.textContent='';return;}
    (posts?Promise.resolve():fetch('/assets/search.json').then(r=>r.json()))
      .then(j=>{posts=j;
        const hits=posts.map(p=>[p,score(p,terms)]).filter(x=>x[1]>0)
          .sort((a,b)=>b[1]-a[1]).slice(0,24);
        grid.classList.add('hidden');res.classList.remove('hidden');
        count.textContent=hits.length?`${hits.length} match${hits.length>1?'es':''}`:'no matches — try broader terms';
        res.innerHTML=hits.map(x=>card(x[0])).join('');});
  });
})();
"""

STYLE = """
@import url("/assets/fonts/fonts.css");
:root{
  --bg:#FAFAFA; --surface:#FFFFFF; --text:#14161A; --muted:#5A564F;
  --border:#E4E1DA; --accent:#A16207; --accent2:#C2410C; --code-bg:#F0EEE9;
  --brand:#14161A;
  --mono:'JetBrains Mono',monospace; --sans:'IBM Plex Sans',sans-serif;
}
@media (prefers-color-scheme: dark){:root{
  --bg:#14161A; --surface:#232731; --text:#F5F2EB; --muted:#9C9588;
  --border:#2E333D; --accent:#FFC61A; --accent2:#FF6B4A; --code-bg:#1B1E24;
  --brand:#FFC61A;
}}
*{box-sizing:border-box}
body{margin:0;font:400 17px/1.65 var(--sans);color:var(--text);background:var(--bg);
 max-width:1080px;margin-inline:auto;padding:0 1.25rem}
.site-head{display:flex;align-items:center;justify-content:space-between;
 padding:1.5rem 0 .75rem;border-bottom:1px solid var(--border)}
.brand{color:var(--brand)} .brand .mark{display:block;width:160px;height:auto}
nav{font:500 13px/1 var(--mono);letter-spacing:.04em}
nav a{color:var(--muted);text-decoration:none;margin-left:1.25rem}
nav a:hover{color:var(--accent)}
main{min-height:60vh}
h1{font-size:1.7rem;line-height:1.25;margin:.6em 0 .2em}
h2{font-size:1.25rem;margin:1.4em 0 .4em}
a{color:var(--accent)} a:hover{color:var(--accent2)}
.meta,.count,.era,.back,.date{font-family:var(--mono);font-size:.8rem;color:var(--muted)}
/* hero */
.hero{display:grid;grid-template-columns:1fr auto;gap:2rem;align-items:center;
 padding:2.5rem 0 1.5rem}
.hero-text h1{font-size:clamp(2.2rem,6vw,3.4rem);font-weight:700;line-height:1.05;
 margin:0 0 .6rem;letter-spacing:-.02em}
.hero-text p{max-width:46ch;color:var(--muted)}
.hero-mark{color:var(--brand)}
.hero-mark .fan{width:min(260px,38vw);height:auto;display:block}
/* search */
.search-wrap{margin:1rem 0 2rem}
#q{width:100%;font:400 1rem var(--mono);padding:.8rem 1rem;color:var(--text);
 background:var(--surface);border:1px solid var(--border);border-radius:6px}
#q:focus{border-color:var(--accent);outline:none}
#search-count{margin-top:.5rem;min-height:1.2em}
/* panels */
.panels{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));
 gap:1rem;margin-bottom:2.5rem}
.hidden{display:none}
.card{display:flex;flex-direction:column;gap:.4rem;background:var(--surface);
 border:1px solid var(--border);border-radius:8px;padding:1rem 1.1rem;
 color:var(--text);text-decoration:none;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-3px);border-color:var(--accent);color:var(--text)}
.card h3{font-size:1.02rem;line-height:1.35;margin:0}
.card-date{font:500 .72rem var(--mono);color:var(--accent)}
.excerpt{font-size:.85rem;color:var(--muted);margin:0;line-height:1.5;flex:1}
.chips{display:flex;flex-wrap:wrap;gap:.3rem}
.chip{font:400 .68rem var(--mono);background:var(--code-bg);border-radius:3px;
 padding:.12rem .45rem;color:var(--muted)}
.chip.era{color:var(--accent2);border:1px solid var(--border)}
/* 5-colour fan vars: front->back, tuned per mode so every layer is visible */
:root{--fan1:#D97706; --fan2:#EA580C; --fan3:#9C9588; --fan4:#14161A; --fan5:#57534E;}
@media (prefers-color-scheme: dark){:root{--fan1:#FFC61A; --fan2:#FF6B4A;
  --fan3:#9C9588; --fan4:#F5F2EB; --fan5:#3F4550;}}
.hero-mark .fan{color:var(--brand)}
/* command boxes */
pre.cmd{position:relative;border:1px solid var(--border);
 border-left:3px solid var(--accent2);padding-right:4.5rem;white-space:pre-wrap}
pre{position:relative}
.copybtn{position:absolute;top:.45rem;right:.45rem;font:600 .65rem var(--mono);
 background:var(--surface);border:1px solid var(--border);border-radius:4px;
 padding:.2rem .5rem;cursor:pointer;color:var(--muted)}
.copybtn:hover{color:var(--accent);border-color:var(--accent)}
/* images: text wraps around, image left-aligned */
.post-body img{float:left;margin:.4rem 1.4rem .9rem 0;max-width:min(52%,460px)}
.post-body::after{content:"";display:block;clear:both}
@media (max-width:640px){.post-body img{float:none;display:block;max-width:100%;
 margin:.75rem 0}}
/* posts */
article{max-width:72ch}
.era{background:var(--code-bg);border-left:3px solid var(--accent);padding:.5rem .75rem;
 border-radius:3px;font-size:.75rem;line-height:1.5}
ul.posts{list-style:none;padding:0;margin:.25rem 0 1.5rem}
ul.posts li{margin:.4rem 0}
.date{display:inline-block;min-width:5.5em}
.tag{font:400 .75rem var(--mono);background:var(--code-bg);border-radius:3px;
 padding:.1rem .45rem;margin-right:.3rem;text-decoration:none}
.post-body img{max-width:100%;height:auto;border:1px solid var(--border)}
pre{background:var(--code-bg);padding:.75rem 1rem;overflow-x:auto;border-radius:4px;
 font:400 .85rem/1.55 var(--mono)}
code{font:.9em var(--mono)} pre code{font:inherit}
blockquote{border-left:3px solid var(--border);margin-inline:1rem;padding-left:1rem;color:var(--muted)}
/* 404 */
.nf{display:flex;gap:2rem;align-items:center;color:var(--brand)}
.nf .fan{width:140px;height:auto}
.nf div{color:var(--text)}
/* footer */
footer{border-top:1px solid var(--border);margin-top:3rem;padding:1rem 0 2rem;
 font:400 .78rem var(--mono);color:var(--muted);display:flex;align-items:center;gap:.6rem}
.foot-mark{color:var(--brand)} .foot-mark .amark{width:22px;height:22px;display:block}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (prefers-reduced-motion: no-preference){a,.card{transition:color .15s,transform .15s,border-color .15s}}
@media (max-width:640px){.hero{grid-template-columns:1fr}.hero-mark{order:-1;text-align:center}}
"""

if __name__ == "__main__":
    build()
