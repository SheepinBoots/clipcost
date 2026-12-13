"""Pages that had short meta descriptions now have 120-160 characters.

Checks the built pages in dist/ that meta_descriptions.py covers (Bing listed
/models/, /about/, /data/ and /guides/ai-video-project-budget/). For each one:
the meta description is MIN_LEN-MAX_LEN characters, og:description and
twitter:description repeat it, and any JSON-LD description on the page equals it.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta_descriptions as md  # noqa: E402

DIST = Path(__file__).resolve().parent.parent / "dist"
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
PATHS = [
    "/models/", "/about/", "/data/", "/guides/ai-video-project-budget/",
    "/newsletter/", "/contact/", "/deals/", "/changes/", "/deals/black-friday/",
]
errors = []


def meta(src, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', src)
    return html.unescape(m.group(1)) if m else None


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


for path in PATHS:
    fp = DIST / path.lstrip("/") / "index.html"
    if not fp.is_file():
        errors.append(f"{path}: not built")
        continue
    src = fp.read_text(encoding="utf-8")
    desc = meta(src, "name", "description")
    if not desc:
        errors.append(f"{path}: no meta description")
        continue
    if not md.MIN_LEN <= len(desc) <= md.MAX_LEN:
        errors.append(f"{path}: meta description is {len(desc)} characters, want {md.MIN_LEN}-{md.MAX_LEN}")
    for attr, name in (("property", "og:description"), ("name", "twitter:description")):
        if meta(src, attr, name) != desc:
            errors.append(f"{path}: {name} does not match the meta description")
    for m in LD.finditer(src):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        for node in walk(obj):
            if node.get("@type") in ("WebPage", "Article", "CollectionPage") and "description" in node:
                if node["description"] != desc:
                    errors.append(f"{path}: {node['@type']} JSON-LD description does not match the meta description")

if errors:
    print("FAIL test_meta_descriptions")
    for err in errors:
        print(" -", err)
    sys.exit(1)
print(f"ok test_meta_descriptions ({len(PATHS)} pages)")
