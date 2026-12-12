"""Article JSON-LD for guide, clip-cost and compare pages.

These pages are written articles: one author, a headline, a published date and
a modified date. The Article node restates what the page already shows (the
h1, the meta description, the byline and the page dates), so build_site.py adds
it after page_dates.apply(). The content hash is taken before the node exists,
which means adding it does not move dateModified, the sitemap lastmod, or the
visible Last updated line.
"""
import html as _html
import json
import os
import re

import schema_ld

# Section prefixes whose child pages are articles. The section index pages
# (/guides/ itself) are lists, not articles.
ARTICLE_SECTIONS = ("/guides/", "/cost/", "/compare/")
# Tool pages inside /guides/ that are calculators rather than articles.
NOT_ARTICLES = {"/guides/google-flow-credits-calculator/"}

_H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
_DESC = re.compile(r'<meta name="description" content="([^"]*)"')
_OG_IMAGE = re.compile(r'<meta property="og:image" content="([^"]*)"')
_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def is_article_path(path):
    if path in NOT_ARTICLES:
        return False
    for prefix in ARTICLE_SECTIONS:
        if path.startswith(prefix) and path != prefix and path.count("/") == 3:
            return True
    return False


def _page_dates(page_html):
    """datePublished and dateModified from the page's own WebPage node, if it has one."""
    for m in _LD.finditer(page_html):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        for node in schema_ld._walk(obj):
            t = node.get("@type")
            if (t == "WebPage" or (isinstance(t, list) and "WebPage" in t)) and node.get("dateModified"):
                return node.get("datePublished"), node.get("dateModified")
    return None, None


def _text(fragment):
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def article_ld(g, path, page_html):
    """Article node built from the page's own h1, description, image and dates."""
    url = g["SITE_URL"] + path
    h1 = _H1.search(page_html)
    title = _TITLE.search(page_html)
    headline = _text(h1.group(1)) if h1 else ""
    if not headline and title:
        headline = _text(title.group(1)).split(" | ")[0]
    if not headline:
        return None
    desc = _DESC.search(page_html)
    image = _OG_IMAGE.search(page_html)
    # Same dates as the page's WebPage node, which page_dates.apply() has just stamped.
    published, modified = _page_dates(page_html)
    node = {
        "@context": "https://schema.org",
        "@type": "Article",
        "@id": url + "#article",
        "headline": headline,
        "url": url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": [_html.unescape(image.group(1)) if image else g["OG_IMAGE"]],
        "datePublished": published or schema_ld.date_published(g, path),
        "dateModified": modified or schema_ld.date_modified(g, path),
        "inLanguage": "en",
        "author": {"@type": "Person", "name": g["EDITOR_NAME"], "url": g["SITE_URL"] + "/about/"},
        "publisher": {
            "@type": "Organization",
            "@id": g["ORG_ID"],
            "name": g["BRAND"],
            "url": g["SITE_URL"] + "/",
            "logo": {"@type": "ImageObject", "url": g["LOGO_URL"], "width": 512, "height": 512},
        },
    }
    if desc:
        node["description"] = _html.unescape(desc.group(1))
    return node


def add_article_ld(g, urls):
    """Append an Article block to every article page in urls. Returns the paths changed."""
    done = []
    for path in urls:
        if not is_article_path(path):
            continue
        fp = os.path.join(g["DIST"], path.lstrip("/"), "index.html")
        if not os.path.isfile(fp):
            continue
        with open(fp, encoding="utf-8") as f:
            src = f.read()
        if '"@type": "Article"' in src:
            continue
        node = article_ld(g, path, src)
        if not node:
            continue
        tag = g["ld_script"](node)
        out = src.replace("</head>", tag + "</head>", 1) if "</head>" in src else tag + src
        with open(fp, "w", encoding="utf-8") as f:
            f.write(out)
        done.append(path)
    return done
