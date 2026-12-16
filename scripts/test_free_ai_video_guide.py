#!/usr/bin/env python3
"""The free AI video generators guide agrees with prices.json and today's official figures.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_free_ai_video_guide.py
"""
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free_ai_video_guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = free_ai_video_guide.PATH
PAGE = os.path.join(ROOT, "dist", "guides", "free-ai-video-generators", "index.html")



def guides_count_ok(guides):
    """The /guides/ lead count equals the number of guides listed there, spelled out up to 27, digits after."""
    words = {4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten",
             11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen", 16: "Sixteen",
             17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty", 21: "Twenty-one",
             22: "Twenty-two", 23: "Twenty-three", 24: "Twenty-four", 25: "Twenty-five",
             26: "Twenty-six", 27: "Twenty-seven"}
    listed = guides.count(">Full guide</a>")
    want = words.get(listed, str(listed))
    m = re.search(r"(?:^|>)\s*(\S+) comparisons built from the same price rows as the homepage\.", guides)
    return listed > 0 and m is not None and m.group(1) == want

def rate_money(v):
    # Same half-up rounding as build_site.rate_money (4 places under $0.10, else 3).
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(str(v))
    places = 3 if abs(d) >= Decimal("0.1") else 4
    text = f"{abs(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)):.{places}f}"
    whole, frac = text.split(".")
    frac = frac.rstrip("0").ljust(2, "0")
    return f"{'-' if d < 0 else ''}${whole}.{frac}"



def main():
    if not os.path.isfile(PAGE):
        raise SystemExit(f"{PAGE} is missing; build the site first")
    raw = open(PAGE, encoding="utf-8").read()
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = re.sub(r"\s+", " ", text)
    db = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    errors = []

    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if len(desc) > 160:
        errors.append(f"description is {len(desc)} characters: {desc}")
    if f'<link rel="canonical" href="https://vidfare.com{PATH}">' not in raw:
        errors.append("canonical")
    if "sora" in text.lower() or "sora" in raw.lower():
        errors.append("names Sora")

    # The paid table quotes the cheapest current catalog row for each model.
    # Those rows move when prices.json does, so check the rows the page renders.
    paid_m = re.search(r'<div class="tblwrap" id="prices">(.*?)</table>', raw, re.S)
    if not paid_m:
        errors.append("paid price table missing")
        paid_ids = []
    else:
        paid_ids = re.findall(r'data-price-id="(r\d+)"', paid_m.group(1))
    if len(paid_ids) < 8:
        errors.append(f"paid table has {len(paid_ids)} rows, expected at least 8")
    for rid in paid_ids:
        match = [r for r in db["rows"] if r.get("id") == rid]
        if not match:
            errors.append(f"paid table row {rid} is not in the catalog")
            continue
        money = rate_money(match[0]["usd_per_second"])
        if money + "/s" not in text and money not in text:
            errors.append(f"{rid} rate {money} missing")

    main_m = re.search(r"<main[\s\S]*?</main>", raw)
    main = main_m.group(0) if main_m else raw.split("<footer>", 1)[0]
    free_at = main.find('id="free-tier-table"')
    # The contents list repeats this heading. The section itself is the h2.
    best_m = re.search(r"<h2\b[^>]*>Which free option is best for each use\?</h2>", main)
    best_at = best_m.start() if best_m else -1
    paid_at = main.find('id="prices"')
    if not (free_at >= 0 and best_at > free_at and paid_at > best_at):
        errors.append(
            f"free table and best-for answers are not above the paid table "
            f"(free={free_at}, best={best_at}, paid={paid_at})"
        )
    take_m = re.search(r'id="takeaways"(.*?)</div>', main, re.S)
    labels = re.findall(r"<b>(.*?)</b>", take_m.group(1) if take_m else "")
    if labels[:3] != ["Google Flow.", "Krea.", "Dreamina."]:
        errors.append(f"takeaways do not lead with Flow, Krea, Dreamina: {labels[:4]}")
    if "No account at all." in labels[:3]:
        errors.append("takeaways still lead with no account")
    if 'href="/guides/free-text-to-video-ai/"' not in main:
        errors.append("body related list is missing /guides/free-text-to-video-ai/")

    haystack = (text + " " + raw).lower()
    for needle in (
        "Google Flow",
        "50",
        "Veo 3.1 Lite",
        "Krea",
        "100",
        "Runway",
        "125",
        "Dreamina",
        "Kling",
        "Basic",
        "Higgsfield",
        "Pika",
        "no watermark",
        "Hailuo",
        "Grok Imagine",
        "Wan",
        "check-in",
        "Luma",
        "Meta AI",
        "unknown",
        "Affiliate links never change this price order",
        "Confirmed",
        "Unknown",
        " ET (",
        free_ai_video_guide.FLOW_CREDITS,
        free_ai_video_guide.KREA_PLANS,
        free_ai_video_guide.RUNWAY_PLANS,
        free_ai_video_guide.DREAMINA_PLANS,
        free_ai_video_guide.KLING_PLANS,
        free_ai_video_guide.HF_PLANS,
        free_ai_video_guide.PIKA_PLANS,
        free_ai_video_guide.HAILUO_TERMS,
        free_ai_video_guide.WAN_PLANS,
        free_ai_video_guide.XAI_GROK,
        free_ai_video_guide.LUMA_PLANS,
        "PixVerse",
        "60 initial credits",
        "30 daily credits",
        "7:00 PM ET (4:00 PM PT)",
        free_ai_video_guide.PIXVERSE_INFO,
        free_ai_video_guide.PIXVERSE_HELP_CREDITS,
        free_ai_video_guide.PIXVERSE_HELP_FEATURES,
        free_ai_video_guide.PIXVERSE_TOS,
        free_ai_video_guide.PIXVERSE_CHECKED_DAY,
        free_ai_video_guide.FLOW_GET_STARTED,
        free_ai_video_guide.KREA_VIDEO,
        free_ai_video_guide.FIX3_CHECKED_DAY,
        "include invisible SynthID watermarks",
        "Visible watermarking",
        "India, South Korea, and Vietnam",
        "Google One AI Ultra 20x Plan",
        "Krea doesn’t add a watermark",
        "Videos made on the free plan are for personal use.",
        "id=\"free-tier-table\"",
        "id=\"no-signup\"",
        "Which free AI video generator works with no sign-up?",
        "No credit card required",
        "None of the official free video tiers",
        free_ai_video_guide.SIGNUP_CHECKED_WHEN,
    ):
        if needle.lower() not in haystack:
            errors.append(f"guide needle missing: {needle}")

    for question in (
        free_ai_video_guide.QUESTION,
        free_ai_video_guide.PHRASE,
        "What does each major free tier actually include?",
        "Which free AI video generator works with no sign-up?",
        "Which free option is best for each use?",
        "What are the usual catches on a “free” plan?",
        "When does paying become cheaper per second?",
        "What is confirmed, and what is not?",
    ):
        if question not in text:
            errors.append(f"visible text missing: {question}")

    faq_raw = ""
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
        faq_raw += m.group(1).lower()
    for bad in ("subscribe", "newsletter", "buttondown"):
        if bad in faq_raw:
            errors.append(f"FAQ JSON-LD contains {bad}")
    # visible FAQ answers must appear
    for q, a in (
        (free_ai_video_guide.QUESTION, None),
    ):
        if q not in text:
            errors.append(f"visible question missing: {q}")

    # PixVerse row: fix 2 adds one table row, and the page never prints UTC.
    free_tbl = re.search(r'id="free-tier-table".*?</table>', raw, re.S)
    if not free_tbl or free_tbl.group(0).count("<td>PixVerse</td>") != 1:
        errors.append("free-tier table should have exactly one PixVerse row")
    if "UTC" in text:
        errors.append("guide prints UTC; site times are ET first with PT in brackets")

    # Fix 3: Flow and Krea watermark cells, and Krea commercial-use cell.
    def cell(tool_prefix, header):
        tbl = re.search(r'id="free-tier-table".*?</table>', raw, re.S)
        if not tbl:
            return None
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th>(.*?)</th>", tbl.group(0), re.S)]
        if header not in heads:
            return None
        for tr_html in re.findall(r"<tr>(.*?)</tr>", tbl.group(0), re.S):
            tds = re.findall(r"<td>(.*?)</td>", tr_html, re.S)
            if tds and html.unescape(re.sub(r"<[^>]+>", "", tds[0])).strip().startswith(tool_prefix):
                return tds[heads.index(header)]
        return None

    for tool, header, must, must_not in (
        ("Google Flow", "Watermark", ("SynthID", "India, South Korea, and Vietnam", "Ultra 20x", free_ai_video_guide.FLOW_GET_STARTED), "Unknown"),
        ("Krea", "Watermark", ("Krea doesn’t add a watermark", free_ai_video_guide.KREA_VIDEO), "Unknown"),
        ("Krea", "Commercial use", ("personal use", free_ai_video_guide.KREA_VIDEO, free_ai_video_guide.KREA_PLANS), "Unknown"),
    ):
        c = cell(tool, header)
        if c is None:
            errors.append(f"{tool} {header} cell not found")
            continue
        plain = html.unescape(re.sub(r"<[^>]+>", "", c))
        for m in must:
            if m not in c and m not in plain:
                errors.append(f"{tool} {header} cell missing: {m}")
        if plain.strip().startswith(must_not):
            errors.append(f"{tool} {header} cell is still unknown")

    # Fix 4: per-row freshness, prices-vs-free-plans wording, Omni label.
    tbl = re.search(r'id="free-tier-table".*?</table>', raw, re.S)
    rows_by_tool = {}
    if tbl:
        for tr_html in re.findall(r"<tr>(.*?)</tr>", tbl.group(0), re.S):
            tds = re.findall(r"<td>(.*?)</td>", tr_html, re.S)
            if tds:
                rows_by_tool[html.unescape(re.sub(r"<[^>]+>", "", tds[0])).strip()] = html.unescape(re.sub(r"<[^>]+>", " ", tds[1]))
    for tool, needle in (
        ("Google Flow (Veo 3.1 Lite, Omni Flash 1.2)", "Verified Dec 8, 2026"),
        ("Krea", "Verified Dec 8, 2026"),
        ("Dreamina (Seedance)", "Verified Dec 8, 2026"),
        ("PixVerse", "Read Dec 8, 2026"),
        ("Runway", "Verified Dec 8, 2026"),
        ("Pika", "Verified Dec 8, 2026"),
        ("Hailuo (MiniMax)", "Verified Dec 8, 2026"),
        ("Grok Imagine", "Verified Dec 8, 2026"),
        ("Luma", "Verified Dec 8, 2026"),
        ("Wan (create.wan.video)", "not re-verified"),
        ("Kling AI", "not re-verified"),
        ("Higgsfield", "not re-verified"),
        ("Meta AI", "not re-verified"),
    ):
        cell = re.sub(r"\s+", " ", rows_by_tool.get(tool, ""))
        if needle not in cell:
            errors.append(f"{tool} free-allowance cell is missing freshness note: {needle}")
        if tool in ("Wan (create.wan.video)", "Kling AI", "Higgsfield", "Meta AI") and "Verified Dec 8" in cell:
            errors.append(f"{tool} says verified Dec 8 but was not re-read")
    catalog_checked = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))["last_full_check"]
    if f"Last checked {catalog_checked} for catalog prices. Free plans verified {free_ai_video_guide.FREE_VERIFIED_DAY}" not in text:
        errors.append("top line does not separate prices checked from free plans verified")
    if "Prices checked" not in desc:
        errors.append("meta description does not say prices checked")
    paid = re.search(r'id="prices".*?</table>', raw, re.S)
    if paid:
        omni_labels = re.findall(r'/models/gemini-omni-flash/">([^<]*)</a>', paid.group(0))
        if omni_labels != ["Gemini Omni Flash 1.2"]:
            errors.append(f"paid table Omni label is {omni_labels}, expected ['Gemini Omni Flash 1.2']")
    omni_row = next((r for r in db["rows"] if r.get("id") == free_ai_video_guide.ROW_OMNI), None)
    if not omni_row or not str(omni_row.get("variant") or "").startswith("gemini-omni-1.2-flash"):
        errors.append("catalog row r199 variant is not gemini-omni-1.2-flash")

    if 'id="newsletter"' not in raw:
        errors.append("newsletter signup box missing from end of guide")

    # Fix 5: the "No account at all" takeaway points to the no-signup guide's
    # Hugging Face ZeroGPU route, with the allowance quoted from HF's docs.
    take = re.search(r'id="takeaways".*?</div>', raw, re.S)
    if not take:
        errors.append("takeaways card missing")
    else:
        item = re.search(r"<li><b>No account at all\.</b>.*?</li>", take.group(0), re.S)
        if not item:
            errors.append("takeaways: 'No account at all' item missing")
        else:
            it = item.group(0)
            for needle in (
                "None of the official free video tiers checked Nov 16, 2026 published a no-account path.",
                'href="https://huggingface.co/docs/hub/spaces-zerogpu"',
                "lists 2 minutes of GPU time a day for unauthenticated use, low queue priority",
                'href="/guides/free-ai-video-generator-no-sign-up/"',
            ):
                if needle not in it:
                    errors.append(f"fix 5 takeaway is missing: {needle}")
    if free_ai_video_guide.HF_ZEROGPU_DOCS != "https://huggingface.co/docs/hub/spaces-zerogpu":
        errors.append("HF ZeroGPU docs URL constant changed")

    sitemap = open(os.path.join(ROOT, "dist", "sitemap.xml"), encoding="utf-8").read()
    if f"<loc>https://vidfare.com{PATH}</loc>" not in sitemap:
        errors.append("sitemap")
    llms = open(os.path.join(ROOT, "dist", "llms.txt"), encoding="utf-8").read()
    if "https://vidfare.com/guides/free-ai-video-generators/" not in llms:
        errors.append("llms.txt is missing the guide")
    indexnow = open(os.path.join(ROOT, "scripts", "notify_indexnow.py"), encoding="utf-8").read()
    if "https://vidfare.com/guides/free-ai-video-generators/" not in indexnow:
        errors.append("IndexNow GUIDE_URLS is missing the guide")
    for rel in (
        "guides/index.html",
        "index.html",
        "models/runway-gen-4/index.html",
        "models/kling-3-0/index.html",
        "models/veo-3-1/index.html",
        "models/gemini-omni-flash/index.html",
        "models/grok-imagine/index.html",
        "models/wan-3-0/index.html",
        "models/seedance-2-5/index.html",
        "models/minimax-hailuo/index.html",
        "guides/cheapest-ai-video-generator/index.html",
    ):
        page = open(os.path.join(ROOT, "dist", rel), encoding="utf-8").read()
        if f'href="{PATH}"' not in page:
            errors.append(f"{rel} does not link the guide")
    guides = open(os.path.join(ROOT, "dist", "guides", "index.html"), encoding="utf-8").read()
    if "comparisons built from the same price rows" not in guides:
        errors.append("guides index is missing the comparisons lead")
    if not guides_count_ok(guides):
        errors.append("guides index count text is missing")

    # footer Guides line
    footer_sample = open(os.path.join(ROOT, "dist", "index.html"), encoding="utf-8").read()
    if "/guides/free-ai-video-generators/" not in footer_sample:
        errors.append("home page is missing the footer or guides list link")

    if errors:
        raise SystemExit("free AI video guide:\n- " + "\n- ".join(errors))
    print("ok free AI video guide")


if __name__ == "__main__":
    main()
