"""Guide, clip-cost and compare pages carry one Article node that matches the page.

For every article page in dist/sitemap.xml: exactly one Article, headline equal
to the visible h1, description equal to the meta description, and
datePublished/dateModified equal to the page's WebPage node. Section index
pages and the Flow credits calculator get no Article.
"""
import html as _html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import article_schema  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
errors = []


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def types(n):
    t = n.get("@type")
    return set(t) if isinstance(t, list) else {t}


for path, want in [
    ("/guides/runway-pricing/", True),
    ("/cost/10-second/", True),
    ("/compare/kling-3-0-vs-veo-3-1/", True),
    ("/guides/", False),
    ("/cost/", False),
    ("/guides/google-flow-credits-calculator/", False),
    ("/models/kling-3-0/", False),
    ("/reports/2026-w49/", False),
]:
    if article_schema.is_article_path(path) != want:
        errors.append(f"is_article_path({path}) != {want}")

sitemap = (DIST / "sitemap.xml").read_text(encoding="utf-8")
paths = [u.replace("https://vidfare.com", "") for u in re.findall(r"<loc>([^<]+)</loc>", sitemap)]
article_paths = [p for p in paths if article_schema.is_article_path(p)]
if len(article_paths) < 30:
    errors.append(f"only {len(article_paths)} article pages in the sitemap")
for path in paths:
    fp = DIST / path.lstrip("/") / "index.html"
    if not fp.is_file():
        continue
    src = fp.read_text(encoding="utf-8")
    nodes = []
    for m in LD.finditer(src):
        try:
            nodes.extend(walk(json.loads(m.group(1))))
        except json.JSONDecodeError as exc:
            errors.append(f"{path}: JSON-LD does not parse ({exc})")
    arts = [n for n in nodes if "Article" in types(n)]
    if path not in article_paths:
        if arts and not path.startswith("/reports/"):
            errors.append(f"{path}: has an Article but is not an article page")
        continue
    if len(arts) != 1:
        errors.append(f"{path}: {len(arts)} Article nodes, want 1")
        continue
    a = arts[0]
    for key in ("headline", "image", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage"):
        if not a.get(key):
            errors.append(f"{path}: Article.{key} missing")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", src, re.S)
    h1_text = " ".join(_html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).split()) if h1 else ""
    if a.get("headline") != h1_text:
        errors.append(f"{path}: headline {a.get('headline')!r} != h1 {h1_text!r}")
    if len(a.get("headline", "")) > 110:
        errors.append(f"{path}: headline longer than 110 characters")
    desc = re.search(r'<meta name="description" content="([^"]*)"', src)
    if desc and a.get("description") != _html.unescape(desc.group(1)):
        errors.append(f"{path}: description does not match the meta description")
    pages = [n for n in nodes if "WebPage" in types(n) and n.get("dateModified")]
    if pages:
        wp = pages[0]
        for key in ("datePublished", "dateModified"):
            if a.get(key) != wp.get(key):
                errors.append(f"{path}: Article.{key} {a.get(key)} != WebPage {wp.get(key)}")
    if a.get("author", {}).get("name") and a["author"]["name"] not in src.split("<script")[0] + re.sub(r"<script.*?</script>", "", src, flags=re.S):
        errors.append(f"{path}: author name is not shown on the page")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print(f"ok Article schema on {len(article_paths)} pages")
