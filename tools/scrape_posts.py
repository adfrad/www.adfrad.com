#!/usr/bin/env python3
"""Polite scraper for www.adfrad.com (Blogger) -> archive/pages/.

Stdlib only. Reads post URLs from inventory/manifest.csv. Designed to look
like one human browsing with one tab:

- Real desktop Chrome UA (matches the box's actual Chrome major version;
  never contains "headless").
- Full browser header set incl. sec-ch-ua client hints, sec-fetch-*, referer
  chained from the previously visited page (google.com for the first hit).
- Jittered pauses: uniform 2.5-7 s between requests, plus an occasional
  longer "reading a post" pause every ~8 requests.
- Resume-safe: existing non-empty files are skipped.
- Retries once after a long pause on non-200; never hammers.

Raw HTML is stored verbatim; Blogger chrome is stripped later (D-06), never
here. Nothing from the old CSS/design is reused by decision.
"""
import csv
import random
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "inventory" / "manifest.csv"
OUTDIR = ROOT / "archive" / "pages"
LOG = ROOT / "archive" / "scrape.log"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36")

BASE_HEADERS = {
    "User-Agent": UA,
    "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
               "image/avif,image/webp,*/*;q=0.8"),
    "Accept-Language": "en-GB,en;q=0.9",
    "Accept-Encoding": "identity",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "sec-ch-ua": '"Chromium";v="159", "Google Chrome";v="159", "Not?A_Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "cross-site",
    "Sec-Fetch-User": "?1",
}


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def fetch(url: str, referer: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={**BASE_HEADERS, "Referer": referer})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open() as f:
        rows = list(csv.DictReader(f))
    log(f"manifest: {len(rows)} posts")

    referer = "https://www.google.com/"
    done = skipped = failed = 0
    for i, row in enumerate(rows, 1):
        url, slug = row["url"], row["slug"]
        dest = OUTDIR / f"{slug}.html"
        if dest.exists() and dest.stat().st_size > 1000:
            skipped += 1
            referer = url  # keep the browse chain plausible
            continue

        # human-ish pacing
        pause = random.uniform(2.5, 7.0)
        if i % 8 == 0:
            pause += random.uniform(6, 15)  # "actually reading a post"
        time.sleep(pause)

        try:
            status, body = fetch(url, referer)
        except Exception as exc:  # one slow retry, then move on
            log(f"[{i}/{len(rows)}] {slug}: ERROR {exc} — retrying in 20-40s")
            time.sleep(random.uniform(20, 40))
            try:
                status, body = fetch(url, referer)
            except Exception as exc2:
                log(f"[{i}/{len(rows)}] {slug}: FAILED {exc2}")
                failed += 1
                continue

        if status == 200 and len(body) > 1000:
            dest.write_bytes(body)
            done += 1
            log(f"[{i}/{len(rows)}] {slug}: {status} {len(body)}B")
            referer = url
        else:
            log(f"[{i}/{len(rows)}] {slug}: status={status} size={len(body)} — not saved")
            failed += 1

    log(f"DONE ok={done} skipped={skipped} failed={failed}")


if __name__ == "__main__":
    main()
