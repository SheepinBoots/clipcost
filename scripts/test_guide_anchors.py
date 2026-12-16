#!/usr/bin/env python3
"""Section ids on guide headings that do not get a contents list.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_guide_anchors.py
The unit checks also pass before a build.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guide_toc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

SAMPLE = """<p class="lead">Intro.</p>
<div class="card" id="takeaways"><h2>Key takeaways</h2><ul><li>One.</li></ul></div>
<h2>What is the cheapest AI video generator in December 2026?</h2>
<p>Answer.</p>
<h2>What changes in Flow on 2026-12-05?</h2>
<p>A date.</p>
<div class="tblwrap" id="prices"></div>
<h2 id="next-steps">What to do next</h2>
<p>Next.</p>
<section class="news" id="newsletter"><h2 style="margin-top:0">Get the weekly price-drop email</h2></section>
"""


def check(cond, msg, errors):
    if not cond:
        errors.append(msg)


def test_unit():
    errors = []
    out = guide_toc.add_heading_ids(SAMPLE)
    check('class="toc"' not in out, "heading ids added a contents list", errors)
    check('id="key-takeaways"' in out, "key takeaways has no id", errors)
    check('id="what-is-the-cheapest-ai-video-generator"' in out, "month stayed in the generator id", errors)
    check("december" not in re.findall(r'\bid="([^"]+)"', out)[-1] if False else
          all("december" not in i and not re.search(r"20\d\d", i) for i in re.findall(r'\bid="([^"]+)"', out)),
          "a heading id contains a date", errors)
    check('id="what-changes-in-flow"' in out, "the Flow date heading did not drop the day", errors)
    check('id="next-steps"' in out and out.count('id="next-steps"') == 1, "existing id was replaced", errors)
    check(out.count('id="prices"') == 1, "table id changed", errors)
    news = out.split('id="newsletter"', 1)[-1]
    check("<h2 style=" in news and 'id="' not in news.split("</h2>", 1)[0], "newsletter heading got an id", errors)
    again = guide_toc.add_heading_ids(out)
    check(again == out, "adding ids twice changed the page", errors)
    # A long guide still gets one contents list, and a second pass does not add another.
    long = guide_toc.apply("/guides/higgsfield-pricing/", SAMPLE)
    check(long.count('class="toc"') == 1, "long guide did not get exactly one contents list", errors)
    check(guide_toc.apply("/guides/higgsfield-pricing/", long) == long, "contents list was rebuilt", errors)
    # The guides index is a directory, not an article.
    index = guide_toc.apply("/guides/", SAMPLE)
    check(index == SAMPLE, "the guides index was given heading ids", errors)
    return errors


def test_built_pages():
    errors = []
    guides = os.path.join(DIST, "guides")
    if not os.path.isdir(guides):
        return errors
    for name in sorted(os.listdir(guides)):
        page = os.path.join(guides, name, "index.html")
        if not os.path.isfile(page):
            continue
        path = f"/guides/{name}/"
        raw = open(page, encoding="utf-8").read()
        main = raw.split("<main", 1)[-1].split("</main>", 1)[0]
        missing = []
        for m in guide_toc._section_headings(main):
            if not re.search(r'\bid="[^"]+"', m.group(1)):
                missing.append(guide_toc.heading_text(m.group(2))[:60])
        check(not missing, f"{path} headings without an id: {missing}", errors)
        if path not in guide_toc.TOC_GUIDES:
            check('class="toc"' not in raw, f"{path} gained a contents list", errors)
        else:
            check(raw.count('class="toc"') == 1, f"{path} contents list count changed", errors)
        ids = re.findall(r'\bid="([^"]+)"', main)
        dups = sorted({i for i in ids if ids.count(i) > 1 and not i.startswith("r")})
        # Pre-existing row-id duplicates are ignored. New section ids must be unique.
        section_ids = []
        for m in guide_toc._section_headings(main):
            found = re.search(r'\bid="([^"]+)"', m.group(1))
            if found:
                section_ids.append(found.group(1))
        dup_sections = sorted({i for i in section_ids if section_ids.count(i) > 1})
        check(not dup_sections, f"{path} duplicate section ids {dup_sections}", errors)
    return errors


def main():
    errors = test_unit() + test_built_pages()
    if errors:
        raise SystemExit("guide anchor errors:\n- " + "\n- ".join(errors))
    print("test_guide_anchors: ok")


if __name__ == "__main__":
    main()
