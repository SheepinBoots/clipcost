"""Plain contents list and stable heading anchors for long guides.

The list is HTML in the page, with fragment links (href="#section") to each
main h2. It is not built by JavaScript and it is not sticky.

Which guides, measured 2026-12-16 from the guide body with the newsletter
signup removed:

Included when the page is at least as long as the shortest guide named as
long (Veo 3.1 pricing: about 2,800 words and 8 sections). The next shorter
guide (Higgsfield promo codes, about 2,300 words) sits with the short guides
named to skip, such as Higgsfield vs Runway (about 2,000 words).

An h2 that already has an id keeps it. New ids are slugs of the heading,
with a month-and-year phrase removed so a heading that only rotates the
month keeps the same anchor.
"""
import html
import re

# Long, multi-section guides. Short guides are not in this set.
TOC_GUIDES = frozenset({
    "/guides/ai-movie-generator-cost/",
    "/guides/ai-music-video-generator-cost/",
    "/guides/ai-short-drama-generator-cost/",
    "/guides/ai-video-generator-apps/",
    "/guides/best-ai-video-generator/",
    "/guides/cheapest-happywan/",
    "/guides/cheapest-kling-3-0/",
    "/guides/cheapest-seedance-2-5/",
    "/guides/cheapest-wan-3-0/",
    "/guides/fal-ai-pricing/",
    "/guides/free-ai-video-generator-no-sign-up/",
    "/guides/free-ai-video-generators/",
    "/guides/free-text-to-video-ai/",
    "/guides/grok-imagine-video-cost/",
    "/guides/happywan-vs-wan-3-0/",
    "/guides/higgsfield-alternatives/",
    "/guides/higgsfield-pricing/",
    "/guides/is-higgsfield-worth-it/",
    "/guides/kling-ai-pricing/",
    "/guides/runway-pricing/",
    "/guides/veo-3-1-pricing/",
})

_H2 = re.compile(r"<h2\b([^>]*)>(.*?)</h2>", re.S | re.I)
_ID = re.compile(r'\bid="([^"]*)"')
_TAG = re.compile(r"<[^>]+>")
_MONTH = (
    r"(?:january|february|march|april|may|june|july|august|"
    r"september|october|november|december)"
)
_DATE_PHRASE = re.compile(
    rf"\b(?:in|on)\s+{_MONTH}\s+\d{{4}}\b|\b{_MONTH}\s+\d{{4}}\b|\bon\s+\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{4}}-\d{{2}}-\d{{2}}\b",
    re.I,
)
_NEWS_HEADING = "Get the weekly price-drop email"


def heading_text(inner):
    return " ".join(html.unescape(_TAG.sub(" ", inner)).split())


def slug_from_heading(text):
    """A stable, topic-based id. A month-year in the heading is not part of it."""
    text = _DATE_PHRASE.sub(" ", text)
    for ch in ("'", "’", "‘", "“", "”", '"'):
        text = text.replace(ch, "")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(text) > 80:
        text = text[:80].rsplit("-", 1)[0] or text[:80]
    return text or "section"


def _in_news(html_text, pos):
    pre = html_text[:pos]
    last = pre.rfind("<section")
    if last == -1 or pre.rfind("</section>") > last:
        return False
    tag_end = html_text.find(">", last)
    tag = html_text[last:tag_end + 1] if tag_end != -1 else ""
    return 'class="news' in tag or "class='news" in tag


def _block_end(html_text, start):
    """End offset of the element that starts at start, counting nested copies of the same tag."""
    m = re.match(r"<(\w+)\b", html_text[start:])
    if not m:
        return None
    tag = m.group(1)
    token = re.compile(rf"</?{tag}\b[^>]*>", re.I)
    depth = 0
    for t in token.finditer(html_text, start):
        piece = t.group(0)
        if piece.startswith("</"):
            depth -= 1
        elif piece.rstrip().endswith("/>"):
            if depth == 0:
                return t.end()
            continue
        else:
            depth += 1
        if depth == 0:
            return t.end()
    return None


def _unique(base, used):
    if base not in used:
        used.add(base)
        return base
    n = 2
    while f"{base}-{n}" in used:
        n += 1
    sid = f"{base}-{n}"
    used.add(sid)
    return sid


def _insert_at(html_text):
    """Before the key-takeaways card, or after the lead when the page has no such card."""
    take = re.search(r'<div\b[^>]*\bid="takeaways"[^>]*>', html_text)
    if take:
        return take.start()
    lead = re.search(r'<p class="lead">.*?</p>', html_text, re.S)
    if lead:
        end = lead.end()
        while True:
            small = re.match(r'\s*<p class="small">.*?</p>', html_text[end:], re.S)
            if not small:
                break
            end += small.end()
        return end
    h2 = html_text.find("<h2")
    return h2 if h2 != -1 else None


def _toc_html(items):
    rows = []
    for sid, text in items:
        rows.append(f'<li><a href="#{html.escape(sid, quote=True)}">{html.escape(text)}</a></li>')
    return (
        '<nav class="toc" aria-label="Contents">\n'
        '<p class="small">Contents</p>\n'
        "<ol>\n" + "\n".join(rows) + "\n</ol>\n"
        "</nav>"
    )


def _section_headings(html_text):
    """Main h2s, skipping the newsletter signup heading."""
    found = []
    for m in _H2.finditer(html_text):
        if _in_news(html_text, m.start()):
            continue
        text = heading_text(m.group(2))
        if not text or text == _NEWS_HEADING:
            continue
        found.append(m)
    return found


def add_heading_ids(html_text):
    """Stable ids on main h2s. An h2 that already has an id keeps it. No contents list."""
    used = set(_ID.findall(html_text))
    parts = []
    cursor = 0
    changed = False
    for m in _section_headings(html_text):
        if _ID.search(m.group(1)):
            used.add(_ID.search(m.group(1)).group(1))
            continue
        sid = _unique(slug_from_heading(heading_text(m.group(2))), used)
        parts.append(html_text[cursor:m.start()])
        parts.append(f"<h2 id=\"{sid}\"{m.group(1)}>{m.group(2)}</h2>")
        cursor = m.end()
        changed = True
    if not changed:
        return html_text
    parts.append(html_text[cursor:])
    return "".join(parts)


def apply(path, html_text):
    """Ids on every guide article. A contents list only on the long guides."""
    if path.startswith("/guides/") and path != "/guides/":
        html_text = add_heading_ids(html_text)
    if path not in TOC_GUIDES or 'class="toc"' in html_text:
        return html_text
    items = []
    for m in _section_headings(html_text):
        sid = _ID.search(m.group(1))
        if not sid:
            continue
        items.append((sid.group(1), heading_text(m.group(2))))
    if not items:
        return html_text
    at = _insert_at(html_text)
    if at is None:
        return html_text
    toc = _toc_html(items)
    return html_text[:at] + "\n" + toc + "\n" + html_text[at:]
