#!/usr/bin/env python3
"""FirstPromoter sub-ID (fp_sid) on Higgsfield affiliate links.

Checks the built dist/ (run scripts/build_site.py first):
- every Higgsfield affiliate href (higgsfield.ai or *.higgsfield.ai with
  fpr=emmanuel-bbfe0e) carries exactly one fp_sid, equal to the page slug that
  /vf-events.js sends for that page (its data-vf-page attribute)
- this includes affiliate anchors stored as HTML strings in JSON data blocks
  inside <script> (the project-budget planner)
- fp_sid comes after fpr and before any #fragment; the separator is &amp; in HTML
- the fpr value is unchanged, and no non-Higgsfield link gets fp_sid
- dist/vf-events.js adds fp_sid to links that page scripts build at runtime,
  using the same PAGE slug
"""
import html
import os
import re
import sys
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analytics  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
HF_FPR = "emmanuel-bbfe0e"
errors = []
counts = {"static": 0, "embedded": 0}


def check(cond, msg):
    if not cond:
        errors.append(msg)


def page_path(fp):
    rel = os.path.relpath(fp, DIST).replace(os.sep, "/")
    rel = rel[: -len("index.html")] if rel.endswith("index.html") else rel
    return "/" + rel


def is_hf(url):
    host = (urlsplit(url).hostname or "").lower()
    return host == "higgsfield.ai" or host.endswith(".higgsfield.ai")


# href="..." in markup, href=\"...\" in JSON inside <script>
HREF = re.compile(r'href=(\\?")([^"\\]*)\1')


def check_href(fp, raw, sid, embedded):
    url = html.unescape(raw)
    try:
        parts = urlsplit(url)
    except ValueError:
        return
    q = parse_qsl(parts.query, keep_blank_values=True)
    keys = [k for k, _ in q]
    hf_aff = is_hf(url) and any(k == "fpr" and v == HF_FPR for k, v in q)
    if not hf_aff:
        check("fp_sid" not in keys, f"{fp}: fp_sid on a non-Higgsfield-affiliate link {raw}")
        return
    counts["embedded" if embedded else "static"] += 1
    sids = [v for k, v in q if k == "fp_sid"]
    check(len(sids) == 1, f"{fp}: affiliate link has {len(sids)} fp_sid values: {raw}")
    if sids:
        check(sids[0] == sid, f"{fp}: fp_sid={sids[0]} but page slug is {sid}: {raw}")
        check(keys.index("fp_sid") > keys.index("fpr"), f"{fp}: fp_sid is before fpr: {raw}")
    check("&fp_sid=" not in raw or "&amp;fp_sid=" in raw, f"{fp}: unescaped & before fp_sid: {raw}")
    check(not parts.fragment or "fp_sid" not in parts.fragment, f"{fp}: fp_sid inside fragment: {raw}")


def test_pages():
    pages = 0
    for dirpath, _, files in os.walk(DIST):
        for name in files:
            if not name.endswith(".html"):
                continue
            fp = os.path.join(dirpath, name)
            doc = open(fp, encoding="utf-8").read()
            m = re.search(r'<script[^>]*src="/vf-events\.js"[^>]*data-vf-page="([^"]*)"', doc)
            sid = m.group(1) if m else analytics.page_slug(page_path(fp))
            check(sid == analytics.page_slug(page_path(fp)),
                  f"{fp}: data-vf-page {sid} differs from analytics.page_slug {analytics.page_slug(page_path(fp))}")
            spans = [(s.start(), s.end()) for s in re.finditer(r"<script\b.*?</script>", doc, re.S | re.I)]
            pages += 1
            for h in HREF.finditer(doc):
                embedded = any(a <= h.start() < b for a, b in spans)
                check_href(os.path.relpath(fp, ROOT), h.group(2), sid, embedded)
    check(pages > 0, "no built HTML pages found")
    check(counts["static"] > 0, "no static Higgsfield affiliate links found")


def test_runtime_script():
    js = open(os.path.join(DIST, "vf-events.js"), encoding="utf-8").read()
    for needle in ("function withSubId(", "'&fp_sid=' + PAGE", "new MutationObserver(", "'contextmenu'"):
        check(needle in js, f"dist/vf-events.js is missing {needle}")


def test_helper():
    a = analytics.add_sub_id
    check(a("https://higgsfield.ai?fpr=emmanuel-bbfe0e", "home")
          == "https://higgsfield.ai?fpr=emmanuel-bbfe0e&amp;fp_sid=home", "homepage base link")
    check(a("https://higgsfield.ai/creator-hub/changelog?fpr=emmanuel-bbfe0e#kling-4", "deals")
          == "https://higgsfield.ai/creator-hub/changelog?fpr=emmanuel-bbfe0e&amp;fp_sid=deals#kling-4",
          "fragment stays last")
    once = a("https://higgsfield.ai/pricing?fpr=emmanuel-bbfe0e", "deals")
    check(a(once, "deals") == once, "idempotent")
    check(a("https://example.com/?fpr=emmanuel-bbfe0e", "deals") == "https://example.com/?fpr=emmanuel-bbfe0e",
          "other hosts untouched")


if __name__ == "__main__":
    for fn in (test_pages, test_runtime_script, test_helper):
        fn()
    if errors:
        raise SystemExit("affiliate sub-id check failed:\n- " + "\n- ".join(errors[:40]))
    print(f"ok affiliate sub-id: {counts['static']} static + {counts['embedded']} embedded "
          "Higgsfield affiliate links carry fp_sid=<page slug>")
