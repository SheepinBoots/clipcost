#!/usr/bin/env python3
"""Cookie-free GoatCounter event markup for the built pages.

build_site.py calls annotate() on every page it writes. It adds data-vf-*
attributes to outbound, affiliate, sponsor and /advertise/ links and to the
newsletter form. src/vf-events.js reads those attributes on click/submit and
sends one GoatCounter event (goatcounter.count with event:true). Nothing is
stored in the browser: no cookies, no localStorage, no sessionStorage.

Event paths (see docs/analytics.md):
  newsletter-signup/<page>
  outbound/<vendor>/<page>
  outbound-affiliate/<vendor>/<page>
  sponsor-click/<slot>/<page>          only when the link has no data-goatcounter-click
  advertise-cta/<cta>/<page>           only when the link has no data-goatcounter-click
  campaign/<source>/<medium>/<campaign>

The sponsors box and other /advertise/ links also get GoatCounter's built-in
click attributes (data-goatcounter-click / data-goatcounter-title). count.js
records those. vf-events.js skips the same element so the click is not sent twice.
  sponsor-box-click                     house sponsors-box CTA
  sponsor-out-<slug>                    paid sponsor outbound link
  advertise-link-<location>             other /advertise/ links (footer, header, inline, sponsor-slot)
"""
import json
import re
from urllib.parse import urlsplit, parse_qsl

SCRIPT_PATH = "/vf-events.js"
SITE_HOSTS = {"vidfare.com", "www.vidfare.com"}
# Shared hosts that a deal can cite but that are not the vendor itself.
SHARED_HOSTS = {"x.com", "twitter.com", "openrouter.ai", "github.com", "youtube.com", "reddit.com", "discord.gg", "discord.com", "linkedin.com"}
HOSTS_PLACEHOLDER = "/*VF_HOSTS*/{}"


def slug(text, limit=60):
    """Lowercase a-z0-9 words joined by '-'. Matches vfSlug() in vf-events.js."""
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")
    return s[:limit].strip("-")


def page_slug(path):
    """'/' -> home, '/models/kling-3-0/' -> models-kling-3-0, '/404.html' -> 404."""
    p = (path or "/").split("?")[0].split("#")[0]
    p = re.sub(r"(index)?\.html$", "", p).strip("/")
    return slug(p.replace("/", "-"), 80) or "home"


def _host(url):
    host = (urlsplit(url or "").hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def host_map(rows, deals):
    """hostname -> vendor slug, from prices.json rows and deals.json deals."""
    out = {}
    for r in rows or []:
        h = _host(r.get("source_url"))
        if h and h not in SHARED_HOSTS and r.get("platform"):
            out.setdefault(h, slug(r["platform"]))
    for d in deals or []:
        for key in ("link_url", "source_url"):
            h = _host(d.get(key))
            if h and h not in SHARED_HOSTS and d.get("vendor"):
                out.setdefault(h, slug(d["vendor"]))
    return dict(sorted(out.items()))


def vendor_for(url, hosts):
    """Vendor slug for a URL: exact host, then a parent domain, then the host itself."""
    h = _host(url)
    if not h:
        return ""
    if h in hosts:
        return hosts[h]
    parts = h.split(".")
    for i in range(1, len(parts) - 1):
        parent = ".".join(parts[i:])
        if parent in hosts:
            return hosts[parent]
    return slug(h)


def vendor_known(url, hosts):
    h = _host(url)
    return bool(h) and (h in hosts or any(h.endswith("." + k) for k in hosts))


def is_affiliate(href, rel, in_sponsor_slot):
    """Affiliate = the build's existing marker (rel=sponsored) or a referral
    parameter (fpr=). Paid sponsor slots also use rel=sponsored, so links inside
    aside[data-sponsor] are sponsor clicks, not affiliate clicks."""
    if in_sponsor_slot:
        return False
    if "sponsored" in (rel or "").split():
        return True
    q = dict(parse_qsl(urlsplit(href or "").query))
    return "fpr" in q


# FirstPromoter sub-ID on Higgsfield affiliate links. FirstPromoter reads the
# sub-ID from the referral link's fp_sid query parameter (see
# https://docs.firstpromoter.com/guides/tracking-without-fprjs and
# https://help.firstpromoter.com/en/articles/9625829-how-to-set-up-postbacks-on-firstpromoter).
# The value is the page slug that /vf-events.js sends (data-vf-page / page_slug()).
HF_FPR = "emmanuel-bbfe0e"
SUB_ID_PARAM = "fp_sid"
# href="..." in markup, or href=\"..." inside a JSON data block in a <script>.
_HREF_VALUE = re.compile(r'href=(\\?")(https://(?:[a-z0-9-]+\.)*higgsfield\.ai[^"\\]*)\1', re.I)


def is_higgsfield_host(url):
    host = (urlsplit(url or "").hostname or "").lower()
    return host == "higgsfield.ai" or host.endswith(".higgsfield.ai")


def add_sub_id(href, sid):
    """Append &amp;fp_sid=<sid> to a Higgsfield affiliate href, before any #fragment.

    href is the raw attribute text as written in the HTML (a second query
    parameter is separated with &amp;, as elsewhere on the site). Links that are
    not on higgsfield.ai, links without fpr=emmanuel-bbfe0e, and links that
    already carry fp_sid are returned unchanged.
    """
    if not is_higgsfield_host(href):
        return href
    base, hash_mark, frag = href.partition("#")
    path_part, q_mark, query = base.partition("?")
    if not q_mark:
        return href
    pairs = [p.split("=", 1) for p in re.split(r"&(?:amp;)?", query) if p]
    keys = [p[0] for p in pairs]
    if SUB_ID_PARAM in keys:
        return href
    if not any(len(p) == 2 and p[0] == "fpr" and p[1] == HF_FPR for p in pairs):
        return href
    return f"{path_part}?{query}&amp;{SUB_ID_PARAM}={sid}{hash_mark}{frag}"


def add_affiliate_sub_ids(doc, path):
    """Add the page's FirstPromoter sub-ID to every Higgsfield affiliate href in a built page.

    Covers static <a> tags and affiliate anchors stored as HTML strings in JSON
    data blocks inside <script>. Only href query strings change.
    """
    sid = page_slug(path)

    def fix(m):
        quote, href = m.group(1), m.group(2)
        return f"href={quote}{add_sub_id(href, sid)}{quote}"

    return _HREF_VALUE.sub(fix, doc)


def js_source(src_text, hosts):
    """The deployed script: src/vf-events.js with the vendor host map filled in."""
    if HOSTS_PLACEHOLDER not in src_text:
        raise SystemExit("src/vf-events.js is missing the " + HOSTS_PLACEHOLDER + " placeholder")
    return src_text.replace(HOSTS_PLACEHOLDER, json.dumps(hosts, separators=(",", ":"), sort_keys=True))


def script_tag(path, root=lambda p: p):
    return f'<script defer src="{root(SCRIPT_PATH)}" data-vf-page="{page_slug(path)}"></script>'


_SKIP = re.compile(r"<script\b.*?</script>|<!--.*?-->", re.S | re.I)
_ASIDE = re.compile(r'<aside\b[^>]*\bdata-sponsor="([^"]*)"[^>]*>.*?</aside>', re.S | re.I)
_A = re.compile(r"<a\b[^>]*>", re.I)
_ATTR = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*"([^"]*)"')
_FORM = re.compile(r"<form\b[^>]*>", re.I)


def _spans(rx, text):
    return [(m.start(), m.end(), m) for m in rx.finditer(text)]


def _inside(pos, spans):
    for a, b, m in spans:
        if a <= pos < b:
            return m
    return None


def _unescape(v):
    return v.replace("&amp;", "&").replace("&quot;", '"').replace("&#x27;", "'").replace("&#39;", "'")


def annotate(doc, path, hosts, advertise_path="/advertise/", model=None):
    """Add data-vf-* attributes to links and newsletter forms in a built page.

    Only attributes are added, so the rendered layout does not change.
    Markup inside <script> blocks (JSON-LD, client templates) is left alone;
    vf-events.js classifies client-rendered links at click time instead.
    """
    start = doc.find("<body")
    if start == -1:
        return doc
    skip = _spans(_SKIP, doc)
    asides = _spans(_ASIDE, doc)
    footer_at = doc.find("<footer")
    header_at = doc.find("<header")
    header_end = doc.find("</header>")
    on_advertise = page_slug(path) == page_slug(advertise_path)
    out = []
    last = 0

    def add(tag, attrs):
        extra = "".join(f' {k}="{v}"' for k, v in attrs.items() if v)
        return tag[:-1].rstrip("/").rstrip() + extra + (" />" if tag.endswith("/>") else ">") if extra else tag

    def _gc(new, event, title):
        new["data-goatcounter-click"] = event
        new["data-goatcounter-title"] = title

    for m in sorted(list(_A.finditer(doc, start)) + list(_FORM.finditer(doc, start)), key=lambda x: x.start()):
        if _inside(m.start(), skip):
            continue
        tag = m.group(0)
        has_gc = "data-goatcounter-click" in tag
        # render_sponsor already writes both. Adding either again would duplicate the attribute.
        if "data-vf-" in tag or has_gc:
            continue
        attrs = {k.lower(): _unescape(v) for k, v in _ATTR.findall(tag)}
        new = {}
        if tag.lower().startswith("<form"):
            action = attrs.get("action", "")
            if "data-sv-form" in tag or "formkit" in attrs.get("class", "") or "kit.com/forms" in action:
                new["data-vf-event"] = "newsletter-signup"
        else:
            href = attrs.get("href", "").strip()
            rel = attrs.get("rel", "")
            aside = _inside(m.start(), asides)
            in_footer = footer_at != -1 and m.start() > footer_at
            in_header = header_at != -1 and header_end != -1 and header_at <= m.start() < header_end
            adv = advertise_path.rstrip("/")
            to_advertise = bool(href) and (
                href.rstrip("/").endswith(adv) or urlsplit(href).path.rstrip("/") == adv
            ) and not urlsplit(href).hostname
            if aside is not None:
                slot = slug(aside.group(1)) or "unknown"
                classes = (attrs.get("class") or "").split()
                if "sponsor-hit" in classes and href.rstrip("/").endswith(adv):
                    new["data-vf-sponsor"] = slot if slot.startswith("house-") else "house-" + slot
                    _gc(new, "sponsor-box-click", "Sponsors box: Advertise here")
                elif to_advertise or href.rstrip("/").endswith(adv):
                    new["data-vf-cta"] = "sponsor-slot-" + slot
                    _gc(new, "advertise-link-sponsor-slot", "Advertise link: sponsor slot")
                else:
                    new["data-vf-sponsor"] = slot
                    _gc(new, "sponsor-out-" + slot, "Sponsor outbound: " + slot)
            elif to_advertise:
                if in_footer:
                    cta, loc = "footer-link", "footer"
                elif in_header:
                    cta, loc = "header-link", "header"
                else:
                    cta, loc = "inline-link", "inline"
                new["data-vf-cta"] = cta
                _gc(new, "advertise-link-" + loc, "Advertise link: " + loc)
            elif href.lower().startswith("mailto:") and (on_advertise or "sponsorship" in href.lower()):
                new["data-vf-cta"] = "email" if on_advertise else "sponsorship-email"
            elif (href.lower().startswith(("http://", "https://")) and _host(href) not in SITE_HOSTS
                  and (vendor_known(href, hosts) or is_affiliate(href, rel, False))):
                # Known vendor/deal hosts only. Other external links (directory
                # badges, docs) are still counted by vf-events.js by hostname.
                new["data-vf-vendor"] = vendor_for(href, hosts) or "unknown"
                if model:
                    new["data-vf-model"] = slug(model)
                if is_affiliate(href, rel, False):
                    new["data-vf-affiliate"] = "1"
        if new:
            out.append(doc[last:m.start()])
            out.append(add(tag, new))
            last = m.end()
    out.append(doc[last:])
    return "".join(out)
