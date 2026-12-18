#!/usr/bin/env python3
"""Submit every sitemap URL to IndexNow after a successful Pages deploy.

Reads dist/sitemap.xml, POSTs one JSON batch to api.indexnow.org, and prints
the HTTP status. A non-2xx response, or any request error, is a warning.
This script always exits 0 so a search-engine ping cannot fail the deploy.
"""
import json
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SITEMAP = Path("dist/sitemap.xml")
ENDPOINT = "https://api.indexnow.org/indexnow"
HOST = "vidfare.com"
KEY = "52237a276970019be653b2921724b15c"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
# Guide pages. build_site.py writes these into dist/sitemap.xml, and the
# submitted urlList is every sitemap <loc>. This tuple is that guide set.
GUIDE_URLS = (
    "https://vidfare.com/guides/",
    "https://vidfare.com/guides/cheapest-wan-3-0/",
    "https://vidfare.com/guides/cheapest-ai-video-generator/",
    "https://vidfare.com/guides/is-higgsfield-worth-it/",
    "https://vidfare.com/guides/ai-video-project-budget/",
    "https://vidfare.com/guides/seedance-2-5-unlimited/",
    "https://vidfare.com/guides/cheapest-seedance-2-5/",
    "https://vidfare.com/guides/cheapest-happywan/",
    "https://vidfare.com/guides/happywan-vs-wan-3-0/",
    "https://vidfare.com/guides/cheapest-magi-2/",
    "https://vidfare.com/guides/cheapest-kling-4-0/",
    "https://vidfare.com/guides/kling-4-0-vs-kling-3-0/",
    "https://vidfare.com/guides/cheapest-kling-4-5/",
    "https://vidfare.com/guides/kling-4-5-vs-kling-4-0/",
    "https://vidfare.com/guides/cheapest-muse-video-2/",
    "https://vidfare.com/guides/cheapest-seedance-2-6/",
    "https://vidfare.com/guides/ai-short-drama-generator-cost/",
    "https://vidfare.com/guides/ai-music-video-generator-cost/",
    "https://vidfare.com/guides/ai-movie-generator-cost/",
    "https://vidfare.com/guides/wan-3-0-unlimited/",
    "https://vidfare.com/guides/higgsfield-black-friday/",
    "https://vidfare.com/guides/grok-imagine-video-cost/",
    "https://vidfare.com/guides/higgsfield-pricing/",
    "https://vidfare.com/guides/kling-ai-pricing/",
    "https://vidfare.com/guides/is-kling-ai-free/",
    "https://vidfare.com/guides/veo-3-1-pricing/",
    "https://vidfare.com/guides/runway-pricing/",
    "https://vidfare.com/guides/free-ai-video-generators/",
    "https://vidfare.com/guides/free-ai-video-generator-no-sign-up/",
    "https://vidfare.com/guides/best-ai-video-generator/",
    "https://vidfare.com/guides/free-image-to-video-ai/",
    "https://vidfare.com/guides/free-text-to-video-ai/",
    "https://vidfare.com/guides/ai-video-generator-apps/",
    "https://vidfare.com/guides/higgsfield-alternatives/",
    "https://vidfare.com/guides/higgsfield-vs-kling/",
    "https://vidfare.com/guides/higgsfield-vs-runway/",
    "https://vidfare.com/guides/fal-ai-pricing/",
    "https://vidfare.com/guides/cheapest-kling-3-0/",
    "https://vidfare.com/guides/higgsfield-promo-code/",
)


def warn(message):
    print(f"::warning::{message}")


def sitemap_urls(path):
    root = ET.fromstring(path.read_text(encoding="utf-8"))
    urls = []
    seen = set()
    for el in root.iter():
        if el.tag != "loc" and not el.tag.endswith("}loc"):
            continue
        url = (el.text or "").strip()
        if url and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def main():
    if not SITEMAP.is_file():
        warn(f"IndexNow skipped: {SITEMAP} not found")
        return 0
    try:
        urls = sitemap_urls(SITEMAP)
    except ET.ParseError as exc:
        warn(f"IndexNow skipped: could not parse {SITEMAP} ({exc})")
        return 0
    if not urls:
        warn("IndexNow skipped: sitemap contained no URLs")
        return 0
    missing = [url for url in GUIDE_URLS if url not in urls]
    if missing:
        warn("IndexNow guide URL missing from sitemap: " + ", ".join(missing))

    payload = {
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read().decode("utf-8", errors="replace")
    except Exception as exc:
        warn(f"IndexNow request failed: {exc}")
        return 0

    print(f"IndexNow HTTP {status}")
    print(f"Submitted {len(urls)} URL(s)")
    for url in urls:
        print(f"  {url}")
    if body.strip():
        print(body[:1000])
    if status < 200 or status >= 300:
        warn(f"IndexNow returned HTTP {status}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        warn(f"IndexNow failed: {exc}")
        sys.exit(0)
