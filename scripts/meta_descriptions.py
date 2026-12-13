"""Lengthen short meta descriptions.

Bing Webmaster Tools reported meta descriptions that are too short on /models/,
/about/, /data/ and /guides/ai-video-project-budget/. The same check finds a few
more pages under 120 characters. This module gives each of them a 120-160
character description written from what the page itself says.

build_site.py runs this after page_dates.apply(). The description sits in <head>
(meta description, og:description, twitter:description and the JSON-LD
description that restates it) and is not visible page content, so the page
content hash is taken before the change and dateModified, the sitemap lastmod
and the visible Last updated line do not move.

Only a description shorter than MIN_LEN is replaced. A page whose source
description is later made long enough keeps its own text.
"""
import html as _html
import json
import os
import re

import schema_ld

MIN_LEN = 120
MAX_LEN = 160

_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
_DESC = re.compile(r'<meta name="description" content="([^"]*)">')
_TAGS = (
    '<meta name="description" content="{}">',
    '<meta property="og:description" content="{}">',
    '<meta name="twitter:description" content="{}">',
)


def replacements(g):
    """Full descriptions for pages whose source description is a fixed short line."""
    brand = g["BRAND"]
    return {
        "/about/": (
            f"How {brand} sources each AI video price with a link and check date, turns credit plans "
            "into cost per second, re-checks daily, and how the site is funded."
        ),
        "/data/": (
            f"{brand} AI video prices are a public JSON file you can read with no account or key, "
            "and open CORS. How to read it, share a calculator link, and credit the data."
        ),
        "/models/": (
            f"Every AI video model {brand} prices, {len(g['models'])} in all, each with its own page "
            "of sourced cost-per-second comparisons across APIs and credit plans."
        ),
        "/newsletter/": (
            f"{brand} Weekly is one free email every Friday: which AI video prices changed, which new "
            "models launched, and the cheapest way to run each one."
        ),
        "/contact/": (
            f"Email {g['CONTACT_EMAIL']} with a question about a {brand} AI video price, a deal, or the "
            "site. Sponsorship and advertising questions go to the same address."
        ),
        "/deals/": (
            "Live AI video discounts, plan sales, promo codes, and unlimited windows from vendor pages "
            "and official accounts, with end dates and the $/s math."
        ),
        "/changes/": (
            "Every AI video price change our daily check detects, with dates and source links: "
            "Wan, Kling, Veo, Seedance, Runway, Higgsfield and more."
        ),
    }


# Pages whose description is built from live data (a price, a date or the deal
# status). The data part stays first; this sentence from the page's own intro is
# added only when the result still fits in MAX_LEN.
SUFFIXES = {
    "/deals/black-friday/": (
        "This page lists holiday-sale wording in current AI video deals, then each live deal with its end date."
    ),
    "/guides/ai-video-project-budget/": (
        "The list ranks every platform and plan by total cost, cheapest first."
    ),
}


def new_description(g, path, old):
    """The longer description for path, or None to keep old."""
    if len(old) >= MIN_LEN:
        return None
    full = replacements(g).get(path)
    if full is not None:
        if not MIN_LEN <= len(full) <= MAX_LEN:
            raise SystemExit(f"{path} new meta description is {len(full)} characters, want {MIN_LEN}-{MAX_LEN}")
        return full
    suffix = SUFFIXES.get(path)
    if suffix is not None:
        joined = f"{old.rstrip()} {suffix}"
        if len(joined) <= MAX_LEN:
            return joined
    return None


def swap(g, src, old, new):
    """Replace old with new in the description meta tags and in JSON-LD description fields."""
    e = g["e"]
    for tag in _TAGS:
        src = src.replace(tag.format(e(old)), tag.format(e(new)))

    def fix(m):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            return m.group(0)
        changed = False
        for node in schema_ld._walk(obj):
            if node.get("description") == old:
                node["description"] = new
                changed = True
        return g["ld_script"](obj) if changed else m.group(0)

    return _LD.sub(fix, src)


def lengthen(g, paths):
    """Rewrite short descriptions on the built pages. Returns the paths that changed."""
    done = []
    wanted = set(replacements(g)) | set(SUFFIXES)
    for path in paths:
        if path not in wanted:
            continue
        fp = os.path.join(g["DIST"], path.lstrip("/"), "index.html")
        if not os.path.isfile(fp):
            continue
        with open(fp, encoding="utf-8") as f:
            src = f.read()
        m = _DESC.search(src)
        if not m:
            continue
        old = _html.unescape(m.group(1))
        new = new_description(g, path, old)
        if not new or new == old:
            continue
        out = swap(g, src, old, new)
        if out != src:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(out)
            done.append(path)
    return done
