"""The homepage Organization is complete and uses only values the site shows.

Checks dist/index.html: one full Organization node (@id /#organization) with
name, url, description, logo ImageObject with size, email, contactPoint
and founder; any other node with that @id is a bare reference; the email is the
one on /contact/; every sameAs URL is one of org_schema.SAME_AS.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import org_schema  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ORG_ID = "https://vidfare.com/#organization"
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


src = (DIST / "index.html").read_text(encoding="utf-8")
nodes = []
for m in LD.finditer(src):
    try:
        nodes.extend(walk(json.loads(m.group(1))))
    except json.JSONDecodeError as exc:
        errors.append(f"homepage JSON-LD does not parse ({exc})")

orgs = [n for n in nodes if n.get("@type") == "Organization" and n.get("@id") == ORG_ID]
if len(orgs) != 1:
    errors.append(f"{len(orgs)} full Organization nodes with @id {ORG_ID}, want 1")
else:
    org = orgs[0]
    for key in ("name", "url", "description", "logo", "email", "contactPoint", "founder", "slogan"):
        if not org.get(key):
            errors.append(f"Organization.{key} missing")
    logo = org.get("logo") or {}
    if not (isinstance(logo, dict) and logo.get("@type") == "ImageObject" and logo.get("width") and logo.get("height")):
        errors.append(f"Organization.logo is not an ImageObject with a size: {logo}")
    cp = org.get("contactPoint") or {}
    if cp.get("@type") != "ContactPoint" or not cp.get("contactType") or not cp.get("email"):
        errors.append(f"Organization.contactPoint incomplete: {cp}")
    contact = (DIST / "contact" / "index.html").read_text(encoding="utf-8")
    for addr in {org.get("email"), cp.get("email")}:
        if addr and addr not in contact:
            errors.append("Organization email is not the one shown on /contact/")
    if "clipcost" in json.dumps(org):
        errors.append("Organization mentions the old /clipcost URL")
    for url in org.get("sameAs") or []:
        if url not in org_schema.SAME_AS or not url.startswith("https://"):
            errors.append(f"sameAs {url} is not one of the profiles listed in org_schema.SAME_AS")
    if org.get("slogan") and org["slogan"] not in re.sub(r"<script.*?</script>", "", src, flags=re.S):
        errors.append("Organization.slogan is not shown on the homepage")

for n in nodes:
    if n.get("@id") == ORG_ID and n not in orgs and set(n) != {"@id"}:
        errors.append(f"partial Organization copy left on the homepage: {n}")

if list(org_schema.SAME_AS) != sorted(set(org_schema.SAME_AS), key=list(org_schema.SAME_AS).index):
    errors.append("duplicate sameAs entries")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print("ok homepage Organization schema is complete")
