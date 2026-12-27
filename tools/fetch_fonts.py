#!/usr/bin/env python3
"""Download + self-host the site fonts (D-18: no third-party runtime requests).

Fetches latin-subset woff2 files from Google Fonts for IBM Plex Sans (400,
500, 600, 700 + italic 400) and JetBrains Mono (400, 700), rewrites the CSS
to local paths, and writes assets/fonts/fonts.css. Fonts are OFL-licensed;
LICENSE notes go in assets/fonts/OFL.txt. Re-run only to change weights.
"""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
FAMILIES = [
    "family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400",
    "family=JetBrains+Mono:wght@400;700",
]

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    css_out, seen = [], {}
    for fam in FAMILIES:
        css = get(f"https://fonts.googleapis.com/css2?{fam}&display=swap")
        css = css.decode()
        # keep only latin subset blocks
        for block in re.findall(r"/\* latin \*/\s*(@font-face \{[^}]+\})", css):
            url = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
            if url in seen:
                name = seen[url]
            else:
                fam_name = re.search(r"font-family: '([^']+)'", block).group(1)
                style = re.search(r"font-style: (\w+)", block).group(1)
                weight = re.search(r"font-weight: (\d+)", block).group(1)
                name = f"{fam_name.replace(' ', '')}-{weight}-{style}.woff2"
                (OUT / name).write_bytes(get(url))
                seen[url] = name
            block = re.sub(r"url\([^)]+\)", f"url({name})", block)
            block = block.replace("https://fonts.gstatic.com/l/font?", f"# kept latin subset: {url}")
            css_out.append(block)
    (OUT / "fonts.css").write_text(
        "/* Self-hosted latin subsets, fetched by tools/fetch_fonts.py (OFL). */\n"
        + "\n".join(css_out) + "\n")
    lic = get("https://raw.githubusercontent.com/google/fonts/main/ofl/"
              "ibmplexsans/OFL.txt").decode()
    lic += "\n\n=== JetBrains Mono ===\n" + get(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/"
        "jetbrainsmono/OFL.txt").decode()
    (OUT / "OFL.txt").write_text(lic)
    n = len(seen)
    print(f"wrote {n} woff2 files + fonts.css + OFL.txt to {OUT}")

if __name__ == "__main__":
    main()
