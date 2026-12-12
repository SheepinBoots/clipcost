"""Complete the homepage Organization node.

Ahrefs reported the homepage Organization as missing or incomplete: it had only
name, url, logo and founder. This fills in the properties Google and Ahrefs look
for on a site's Organization (description, slogan, email, contactPoint, a logo
ImageObject with its size, and sameAs once VidFare has official profiles), using
values the site already shows: the tagline, the contact page and email.

build_site.py runs this after page_dates.apply(). The homepage content hash is
taken before the change, so it does not move the homepage dateModified, the
sitemap lastmod, or the visible Last updated line.
"""
import json
import os
import re

import schema_ld

# Official VidFare profiles (X, Reddit, YouTube, ...). Empty until VidFare has
# them: never list a page VidFare does not own. The GitHub repo cannot go here,
# because the build's site audit bans the old /clipcost URL from every page.
SAME_AS = ()
LOGO_SIZE = 512  # dist/logo-512.png is 512 x 512.

_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def org_details(g):
    site = g["SITE_URL"]
    details = {
        "description": (
            f"{g['BRAND']} tracks what AI video generation costs per second "
            "across APIs and credit plans, with a source link and check date on every price."
        ),
        "slogan": g["TAGLINE"],
        "email": g["CONTACT_EMAIL"],
        "logo": {
            "@type": "ImageObject",
            "url": g["LOGO_URL"],
            "contentUrl": g["LOGO_URL"],
            "width": LOGO_SIZE,
            "height": LOGO_SIZE,
        },
        "image": g["OG_IMAGE"],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": g["CONTACT_EMAIL"],
            "url": site + "/contact/",
            "availableLanguage": "English",
        },
        "founder": {"@type": "Person", "name": g["EDITOR_NAME"], "url": site + "/about/"},
    }
    if SAME_AS:
        details["sameAs"] = list(SAME_AS)
    return details


def complete_home_org(g):
    """Fill in the Organization node on the built homepage. Returns True if the page changed."""
    fp = os.path.join(g["DIST"], "index.html")
    if not os.path.isfile(fp):
        return False
    with open(fp, encoding="utf-8") as f:
        src = f.read()
    org_id = g["ORG_ID"]
    details = org_details(g)
    found = False

    def fix(m):
        nonlocal found
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            return m.group(0)
        changed = False
        for node in schema_ld._walk(obj):
            if node.get("@id") != org_id:
                continue
            if node.get("@type") == "Organization" and "logo" in node and not found:
                # The full Organization node.
                node.update(details)
                found = changed = True
            elif node.get("@type") == "Organization":
                # A name/url copy (the WebPage publisher). Point it at the full node instead.
                for key in [k for k in node if k != "@id"]:
                    del node[key]
                changed = True
        return g["ld_script"](obj) if changed else m.group(0)

    out = _LD.sub(fix, src)
    if not found:
        raise SystemExit("homepage Organization node not found; org_schema.complete_home_org needs updating")
    if out != src:
        with open(fp, "w", encoding="utf-8") as f:
            f.write(out)
        return True
    return False
