#!/usr/bin/env python3
"""Impact site-verification meta tag (PixVerse affiliate program): homepage only.

Checks the built dist/ (run scripts/build_site.py first):
- dist/index.html has the exact tag inside <head>
- no other built file contains an impact-site-verification tag
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
TAG = "<meta name='impact-site-verification' value='9477140a-b29e-49c8-a0f1-1f6aea9d0c2d'>"
ANY = re.compile(r"impact-site-verification", re.I)
errors = []


def main():
    home = os.path.join(DIST, "index.html")
    doc = open(home, encoding="utf-8").read()
    head_end = doc.lower().find("</head>")
    if doc.count(TAG) != 1:
        errors.append(f"homepage has {doc.count(TAG)} exact Impact tags, expected 1")
    elif not (0 <= doc.find(TAG) < head_end):
        errors.append("Impact tag on the homepage is not inside <head>")
    for dirpath, _, files in os.walk(DIST):
        for name in files:
            fp = os.path.join(dirpath, name)
            if os.path.abspath(fp) == os.path.abspath(home):
                continue
            try:
                text = open(fp, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            if ANY.search(text):
                errors.append(f"Impact tag found outside the homepage: {os.path.relpath(fp, ROOT)}")
    if errors:
        raise SystemExit("impact verification check failed:\n- " + "\n- ".join(errors))
    print("ok impact verification: exact tag on the homepage <head> only")


if __name__ == "__main__":
    main()
