"""Guide: The cheapest way to use HappyWan (Wan 4.0).

Imported by scripts/build_site.py. Built on the layout of the cheapest Seedance 2.5
guide. HappyWan (Alibaba's Wan 4.0) is not in the VidFare catalog yet, so every
HappyWan figure below is a vendor-page fact typed in from the page named next to
it, with the date it was checked. Higgsfield plan prices are read from
data/prices.json (the plans the daily check keeps current); only the HappyWan
credit counts per clip are typed in here. Credit-plan dollars per second are plan
price / credits x credits per second, and assume every paid credit is used.
"""
import contests_page
import deal_copy
import plan_spend
import timefmt
import typed_sales

PATH = "/guides/cheapest-happywan/"
LABEL = "Cheapest HappyWan (Wan 4.0)"
PHRASE = "The cheapest way to use HappyWan (Wan 4.0)"
QUESTION = "What is the cheapest way to use HappyWan (Wan 4.0)?"
RES_ORDER = {"480p": 0, "720p": 1, "1080p": 2}

# Every vendor page below was read on this date (US Eastern).
CHECKED = "2026-12-12"
CHECKED_AT = "Dec 12, 2026, 4:30 PM ET (1:30 PM PT)"

FAL = "https://fal.ai/models/alibaba/happy-wan/text-to-video"
FAL_HUB = "https://fal.ai/happy-wan"
HF_API = "https://open.higgsfield.ai/models/alibaba/happy-wan/text-to-video"
HF_API_PRIME = "https://open.higgsfield.ai/models/alibaba/happy-wan-prime/text-to-video"
HF_PLANS = "https://higgsfield.ai/pricing"
ATLAS = "https://www.atlascloud.ai/models/happywan"
WAVE = "https://wavespeed.ai/models/alibaba/happywan/text-to-video"
RUNWAY = "https://docs.dev.runwayml.com/guides/pricing/"
MAG = "https://www.magnific.com/pricing"
REP = "https://replicate.com/alibaba/happy-wan"
KREA = "https://www.krea.ai/pricing"

# Pay-as-you-go HappyWan (standard edition) rates, dollars per second of output.
# "list" is the price before a launch discount; "usd" is what the page says you pay now.
API_ROWS = [
    # fal: "Billing is calculated per second of video generated: $0.05 at 480p,
    # $0.10 at 720p, and $0.20 at 1080p." plus "Limited-time offer: Get 50% off this
    # endpoint until January 14, 2027 at 00:00 UTC." The page does not say whether the
    # listed rate already includes the 50%, so the listed rate is ranked.
    {"platform": "fal", "url": FAL, "variant": "Text to video (same rates on all 5 endpoints)",
     "rates": {"480p": 0.05, "720p": 0.10, "1080p": 0.20}, "list": None,
     "audio": "not stated", "status": "listed rate; 50% off offer, see note" if typed_sales.active("fal-happywan-50") else "listed rate",
     "quote": "Billing is calculated per second of video generated: $0.05 at 480p, $0.10 at 720p, and $0.20 at 1080p."},
    {"platform": "Higgsfield API", "url": HF_API, "variant": "All 5 modes (output plus input video seconds)",
     "rates": {"480p": 0.05, "720p": 0.10, "1080p": 0.20}, "list": None,
     "audio": "not stated", "status": "list price",
     "quote": "USD per second by resolution: 480p $0.05; 720p $0.10; 1080p $0.20. Price = (total measured input video seconds + output seconds) × rate."},
    # Atlas Cloud and WaveSpeed discounts are typed sales (data/typed_sales.json): list prices return when a recorded end passes.
    {"platform": "Atlas Cloud", "url": ATLAS, "variant": "All 5 endpoints",
     "rates": typed_sales.figures("atlas-happywan-10"),
     "list": (typed_sales.get("atlas-happywan-10")["list"] if typed_sales.active("atlas-happywan-10") else None),
     "audio": "native audio, no separate price", "status": typed_sales.status("atlas-happywan-10"),
     "quote": typed_sales.get("atlas-happywan-10")["quote"]},
    {"platform": "WaveSpeed", "url": WAVE, "variant": "Text to video",
     "rates": typed_sales.figures("wavespeed-happywan-5"),
     "list": (typed_sales.get("wavespeed-happywan-5")["list"] if typed_sales.active("wavespeed-happywan-5") else None),
     "audio": "same price on or off", "status": typed_sales.status("wavespeed-happywan-5"),
     "quote": "480p $0.05 $0.0475 · 720p $0.10 $0.095 · 1080p $0.20 $0.19. Enabling or disabling generate_audio does not change the price."},
    {"platform": "Runway API", "url": RUNWAY, "variant": "happywan, no input video",
     "rates": {"480p": 0.05, "720p": 0.10, "1080p": 0.20}, "list": None,
     "audio": "not stated", "status": "published rate (5 / 10 / 20 credits/s at $0.01)",
     "quote": "happywan (480p) 5 credits per second of output, plus 5 credits per second of input video. Credits can be purchased for $0.01 per credit."},
    {"platform": "KreatorFlow", "url": "https://kreatorflow.ai/happywan-api", "variant": "Text to video",
     "rates": {"480p": 0.0495, "720p": 0.062, "1080p": 0.099}, "list": None,
     "audio": "sound included", "status": "list price", "checked": "2026-12-28",
     "quote": "API price a second at 480p / 720p / 1080p: HappyWan $0.0495 / $0.062 / $0.099, Prime $0.085 / $0.12 / $0.139."},
    {"platform": "loopling", "url": "https://loopling.ai/developers/pricing", "variant": "Text, frames, references or edit",
     "rates": {"480p": 0.0385, "720p": 0.077, "1080p": 0.154}, "list": None,
     "audio": "audio included", "status": "list price", "checked": "2026-12-28",
     "quote": "HappyWan · Text · Frames · References · Edit 2–45 s $0.0385/s $0.0770/s $0.1540/s"},
    {"platform": "GenMagic", "url": "https://genmagic.co/api/v1/models?category=video", "variant": "Text to video",
     "rates": {"480p": 0.075, "720p": 0.15, "1080p": 0.3}, "list": None,
     "audio": "audio included", "status": "list price", "checked": "2026-12-29",
     "quote": "\"id\":\"alibaba/happywan\" … \"usd_per_second\":{\"480p\":0.075,\"720p\":0.15,\"1080p\":0.3}"},
]

# HappyWan Prime, the faster edition. Output dollars per second; input video is extra where stated.
PRIME_ROWS = [
    {"platform": "Higgsfield API", "url": HF_API_PRIME, "variant": "Text to video",
     "rates": {"480p": 0.068, "720p": 0.14, "1080p": 0.28},
     "input": "input video $0.0408 / $0.084 / $0.168 per second",
     "quote": "input video $0.0408 / $0.084 / $0.168; output video $0.068 / $0.14 / $0.28."},
    {"platform": "Atlas Cloud", "url": ATLAS, "variant": "All 5 endpoints",
     "rates": typed_sales.figures("atlas-happywan-prime-5"),
     "input": "input video for reference-to-video and editing at 60% of the output rate",
     "status": typed_sales.status("atlas-happywan-prime-5"),
     "quote": typed_sales.get("atlas-happywan-prime-5")["quote"] + "; input video for reference-to-video and editing is billed at 60% of the output rate."},
    {"platform": "Runway API", "url": RUNWAY, "variant": "happywan_prime, no input video",
     "rates": {"480p": 0.068, "720p": 0.14, "1080p": 0.28},
     "input": "input video 4.08 / 8.4 / 16.8 credits per second",
     "quote": "happywan_prime (480p) 6.8 credits per second of output, plus 4.08 credits per second of input video; (720p) 14 plus 8.4; (1080p) 28 plus 16.8."},
    {"platform": "KreatorFlow", "url": "https://kreatorflow.ai/happywan-api", "variant": "Text to video",
     "rates": {"480p": 0.085, "720p": 0.12, "1080p": 0.139},
     "input": "sound included; page does not list a separate input-video rate",
     "checked": "2026-12-28",
     "quote": "API price a second at 480p / 720p / 1080p: HappyWan $0.0495 / $0.062 / $0.099, Prime $0.085 / $0.12 / $0.139."},
    {"platform": "GenMagic", "url": "https://genmagic.co/api/v1/models?category=video", "variant": "Text to video",
     "rates": {"480p": 0.102, "720p": 0.21, "1080p": 0.42},
     "input": "audio included; the list also offers 4K at $0.765/s, which this guide does not rank",
     "checked": "2026-12-29",
     "quote": "\"id\":\"alibaba/happywan-prime\" … \"usd_per_second\":{\"480p\":0.102,\"720p\":0.21,\"1080p\":0.42,\"4K\":0.765}"},
]

# Higgsfield web-app credits per 5-second clip (higgsfield.ai/pricing, Compare features table).
HF_CREDITS_5S = {"720p": 10, "1080p": 20}
HF_PRIME_CREDITS_5S = {"720p": 15, "1080p": 32.5}
# Plan ids in data/prices.json, and the names the pricing page uses.
HF_PLAN_IDS = [
    ("hf-starter", "Starter"),
    ("hf-plus-monthly", "Plus monthly"),
    ("hf-plus-annual", "Plus annual"),
    ("hf-ultra-monthly", "Ultra 3K monthly"),
    ("hf-ultra-annual", "Ultra 3K annual"),
]
# Plan id -> logical sale tier. deal_copy picks the tier's record in whichever Higgsfield sale is current.
HF_SALE_DEALS = {
    "hf-plus-annual": "hf-plus-annual",
    "hf-ultra-annual": "hf-ultra-annual",
    "hf-plus-monthly": "hf-plus-monthly-first",
    "hf-ultra-monthly": "hf-ultra-monthly-first",
}

# Magnific annual plans come from the price catalog (data/prices.json "plans"): (catalog id, name).
# Credits are granted per year (12 × the catalog's monthly average) and valid for 1 year.
MAG_PLAN_IDS = [("mag-premium", "Premium"), ("mag-premium-plus", "Plus"), ("mag-pro", "Pro")]


def mag_plans(g):
    """(name, $/month billed yearly, credits per year) for each Magnific annual plan in the catalog."""
    out = []
    for pid, name in MAG_PLAN_IDS:
        p = g["plans"].get(pid)
        if p and p.get("usd_month") and p.get("credits_month"):
            out.append((name, p["usd_month"], p["credits_month"] * 12))
    return out
MAG_HAPPYWAN_720 = (280, 2)          # "HappyWan 720p 280 credits/2s"
MAG_PRIME_1080 = (880, 2)            # "HappyWan Prime 1080p 880 credits/2s"


def checked_label(date=CHECKED):
    return timefmt.day_label(date)


def _hf_plans(g):
    """Higgsfield plan records from data/prices.json, with $/credit."""
    out = []
    plans = g["plans"]
    for pid, name in HF_PLAN_IDS:
        p = plans.get(pid)
        if not p or p.get("usd_month") is None or not p.get("credits_month"):
            continue
        sale = None
        did = HF_SALE_DEALS.get(pid)
        d = deal_copy.deal(g, did) if did else None
        if d and g["dealmod"].is_current(d, g["TODAY"]):
            sale = d
        out.append({
            "id": pid, "name": name, "usd_month": p["usd_month"], "credits": p["credits_month"],
            "per_credit": p["usd_month"] / p["credits_month"], "checked": p.get("checked") or CHECKED,
            "billing": p.get("billing") or "", "sale": sale,
            "bill": plan_spend.bill_phrase(p, g.get("cost_money")),
        })
    return out


def plan_rows(g):
    """Credit-plan rows: dict(platform, plan, res, usd, edition, note, url, checked)."""
    rows = []
    for p in _hf_plans(g):
        for res, credits in HF_CREDITS_5S.items():
            per_s = credits / 5
            note = (f"${p['usd_month']:g}/mo ÷ {p['credits']:,} credits × {credits:g} credits per 5 s "
                    f"÷ 5 s.")
            if p["id"] in ("hf-plus-monthly", "hf-ultra-monthly") and p["sale"] and p["sale"].get("price_after") is not None:
                first = p["sale"]["price_after"]
                note += (f" First month on sale at ${first:g} until about {timefmt.day_label(p['sale'].get('end'))}: "
                         f"{g['rate_money'](first / p['credits'] * per_s)}/s that month.")
            elif p["sale"]:
                note += f" Sale price until about {timefmt.day_label(p['sale'].get('end'))} (estimated from the page countdown)."
            rows.append({"platform": "Higgsfield", "plan": p["name"], "res": res, "edition": "HappyWan",
                         "usd": p["per_credit"] * per_s, "note": note, "url": HF_PLANS, "bill": p["bill"],
                         "checked": max(p["checked"], CHECKED)})
    for name, month, credits in mag_plans(g):
        c, secs = MAG_HAPPYWAN_720
        usd = month * 12 / credits * c / secs
        rows.append({"platform": "Magnific", "plan": f"{name} (annual)", "res": "720p", "edition": "HappyWan",
                     "usd": usd,
                     "note": f"${month:.2f}/mo × 12 ÷ {credits:,} credits × {c} credits per {secs} s ÷ {secs} s. Credits valid for 1 year.",
                     "bill": f"billed {(g.get('cost_money') or plan_spend.money)(month * 12)} a year", "url": MAG, "checked": CHECKED})
    return rows


def prime_plan_rows(g):
    rows = []
    for p in _hf_plans(g):
        for res, credits in HF_PRIME_CREDITS_5S.items():
            rows.append({"platform": "Higgsfield", "plan": p["name"], "res": res, "edition": "HappyWan Prime",
                         "usd": p["per_credit"] * credits / 5,
                         "note": f"${p['usd_month']:g}/mo ÷ {p['credits']:,} credits × {credits:g} credits per 5 s ÷ 5 s.",
                         "bill": p["bill"], "url": HF_PLANS, "checked": max(p["checked"], CHECKED)})
    for name, month, credits in mag_plans(g):
        c, secs = MAG_PRIME_1080
        rows.append({"platform": "Magnific", "plan": f"{name} (annual)", "res": "1080p", "edition": "HappyWan Prime",
                     "usd": month * 12 / credits * c / secs,
                     "note": f"${month:.2f}/mo × 12 ÷ {credits:,} credits × {c} credits per {secs} s ÷ {secs} s.",
                     "bill": f"billed {(g.get('cost_money') or plan_spend.money)(month * 12)} a year", "url": MAG, "checked": CHECKED})
    return rows


def api_at(res, rows=API_ROWS):
    out = [dict(r, usd=r["rates"][res], res=res) for r in rows if res in r["rates"]]
    return sorted(out, key=lambda r: (r["usd"], r["platform"]))


def cheapest_api():
    allr = [r for res in RES_ORDER for r in api_at(res)]
    return min(allr, key=lambda r: (r["usd"], RES_ORDER[r["res"]], r["platform"]))


def blurb(g):
    best = cheapest_api()
    plans = plan_rows(g)
    plan = min(plans, key=lambda r: (r["usd"], RES_ORDER[r["res"]])) if plans else None
    if plan and plan["usd"] < best["usd"]:
        return (
            f"HappyWan (Wan 4.0) costs from {g['rate_money'](plan['usd'])}/s on {plan['platform']} {plan['plan']} "
            f"at {plan['res']} if every credit is used. Pay as you go from {g['rate_money'](best['usd'])}/s on {best['platform']}. "
            "No seller offers unlimited HappyWan."
        )
    return (
        f"The lowest pay-as-you-go HappyWan rate we found is {g['rate_money'](best['usd'])}/s on "
        f"{best['platform']} ({best['res']}{', launch discount' if best.get('list') else ''}). Credit plans can go lower if every credit is used. "
        "No seller offers unlimited HappyWan."
    )


def description(g):
    best = cheapest_api()
    plans = plan_rows(g)
    plan = min(plans, key=lambda r: (r["usd"], RES_ORDER[r["res"]])) if plans else None
    if plan and plan["usd"] < best["usd"]:
        options = [
            f"HappyWan (Wan 4.0) from {g['rate_money'](plan['usd'])}/s on {plan['platform']} {plan['plan']} if every credit is used. "
            f"Pay as you go from {g['rate_money'](best['usd'])}/s. Checked {checked_label(plan.get('checked') or CHECKED)}.",
            f"HappyWan (Wan 4.0) from {g['rate_money'](plan['usd'])}/s on a credit plan if every credit is used. APIs and free videos compared.",
        ]
    else:
        options = [
            f"HappyWan (Wan 4.0) from {g['rate_money'](best['usd'])}/s on {best['platform']} ({best['res']}). "
            f"fal, Higgsfield, Atlas, WaveSpeed, Runway, KreatorFlow, loopling, GenMagic and Magnific compared. Checked {checked_label(best.get('checked') or CHECKED)}.",
            f"HappyWan (Wan 4.0) from {g['rate_money'](best['usd'])}/s on {best['platform']} ({best['res']}). APIs, credit plans and free videos compared.",
        ]
    for text in options:
        if len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is over 160 characters")


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def source_cell(quote, url):
        return (f'<details class="src"><summary>source</summary><div class="math">“{e(quote)}” '
                f'{src(url, "pricing page")} · {e(CHECKED)}</div></details>')

    def source_cell_for(r):
        day = r.get("checked") or CHECKED
        return (f'<details class="src"><summary>source</summary><div class="math">“{e(r["quote"])}” '
                f'{src(r["url"], "pricing page")} · {e(day)}</div></details>')

    head = ("<thead><tr><th>Where</th><th>Variant</th><th>Type</th><th>Res</th><th>Audio</th>"
            "<th>$/s</th><th>Status</th><th>Source</th></tr></thead>")

    plans = plan_rows(g)
    prime_plans = prime_plan_rows(g)

    def api_tr(r):
        was = ""
        if r.get("list"):
            was = f' <span class="small">was {rate_money(r["list"][r["res"]])}</span>'
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}</td>"
            f"<td>{e(r['variant'])}</td>"
            "<td>pay-as-you-go API</td>"
            f"<td>{e(r['res'])}</td>"
            f"<td>{e(r['audio'])}</td>"
            f'<td class="num">{rate_money(r["usd"])}{was}</td>'
            f"<td>{e(r['status'])}</td>"
            f"<td>{source_cell_for(r)}</td>"
            "</tr>"
        )

    def plan_tr(r):
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])} · {e(r['plan'])}<div class=\"small\">{e(r['bill'])}</div></td>"
            f"<td>{e(r['edition'])}, plan credits</td>"
            "<td>credit plan</td>"
            f"<td>{e(r['res'])}</td>"
            "<td>not stated</td>"
            f'<td class="num">{rate_money(r["usd"])}<div class="small">every credit used</div></td>'
            "<td>plan rate</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(r["note"])} '
            f'{src(r["url"], "pricing page")} · {e(r["checked"])}</div></details></td>'
            "</tr>"
        )

    def table(res):
        items = [("a", r) for r in api_at(res)] + [("p", r) for r in plans if r["res"] == res]
        items.sort(key=lambda x: (x[1]["usd"], x[0], x[1]["platform"]))
        if not items:
            return "<p>No price found at this resolution.</p>"
        body = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
        return f'<div class="tblwrap fit"><table>{head}<tbody>{body}</tbody></table></div>'

    def prime_table():
        items = []
        for r in PRIME_ROWS:
            for res, usd in r["rates"].items():
                items.append(("a", dict(r, res=res, usd=usd, audio="not stated", list=None,
                                        status=r.get("status", "list price") + "; " + r["input"])))
        items += [("p", r) for r in prime_plans]
        items.sort(key=lambda x: (RES_ORDER[x[1]["res"]], x[1]["usd"], x[0], x[1]["platform"]))
        body = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
        return f'<div class="tblwrap fit"><table>{head}<tbody>{body}</tbody></table></div>'

    # ----- the figures the text quotes, all computed from the rows above -----
    best = cheapest_api()
    best_plan = min(plans, key=lambda r: (r["usd"], RES_ORDER[r["res"]]))
    by_res = {}
    for res in RES_ORDER:
        a = api_at(res)
        p = sorted([r for r in plans if r["res"] == res], key=lambda r: r["usd"])
        by_res[res] = (a[0] if a else None, p[0] if p else None)

    def api_clause(r):
        return f"{rate_money(r['usd'])}/s on {r['platform']} ({r['status']})"

    def plan_clause(r):
        return (f"{rate_money(r['usd'])}/s on {r['platform']} {r['plan']} if every credit is used "
                f"(the plan is {r['bill']}, and unused credits do not roll over)")

    plan_wins = best_plan["usd"] < best["usd"]
    payg_bit = (
        f"{rate_money(best['usd'])}/s on {best['platform']} at {best['res']}"
        + (f", a launch discount on a list price of {rate_money(best['list'][best['res']])}/s. " if best.get('list') else ". ")
    )
    if plan_wins:
        lead_open = (
            f"The cheapest HappyWan rate we found is {plan_clause(best_plan)}, at {best_plan['res']}. "
            f"The lowest pay-as-you-go rate is {payg_bit}"
        )
    else:
        lead_open = (
            f"The lowest pay-as-you-go HappyWan rate we found on {checked_label(best.get('checked') or CHECKED)} is {payg_bit}"
            f"Credit plans go lower only if you use every credit: at {best_plan['res']}, {plan_clause(best_plan)}. "
        )
    lead = (
        lead_open
        + "fal, Higgsfield, Atlas, WaveSpeed and Runway still list about $0.05 / $0.10 / $0.20 per second; KreatorFlow and loopling list lower rates. GenMagic lists $0.075 / $0.15 / $0.30. "
        + "No seller we checked offers unlimited HappyWan, but fal and Higgsfield give a few free videos. "
        + "Affiliate links never change this price order."
    )

    if plan_wins:
        a1_open = (
            f"The cheapest rate is {plan_clause(best_plan)}, at {best_plan['res']}. That rate needs the subscription. "
            f"Pay as you go: {rate_money(best['usd'])}/s on {best['platform']} at {best['res']} ({best['status']}). "
        )
    else:
        a1_open = (
            f"Pay as you go: {rate_money(best['usd'])}/s on {best['platform']} at {best['res']} "
            f"({best['status']}). On a credit plan: {plan_clause(best_plan)}, at {best_plan['res']}. "
        )
    a1 = (
        a1_open
        + "Credit-plan figures assume every paid credit is used; unused credits, failed generations and input video "
        + "all raise the real rate. HappyWan is also called Wan 4.0, and fal, Higgsfield, Atlas Cloud, WaveSpeed, Runway, "
        + "KreatorFlow, loopling, GenMagic and Magnific all sell it."
    )
    a2_parts = []
    for res in RES_ORDER:
        a, p = by_res[res]
        bits = []
        if a:
            bits.append(f"the lowest pay-as-you-go rate is {api_clause(a)}")
        if p:
            bits.append(f"the lowest credit-plan rate is {plan_clause(p)}")
        else:
            bits.append("no credit plan we checked lists HappyWan at this resolution")
        a2_parts.append(f"At {res}, " + "; ".join(bits) + ".")
    a2 = " ".join(a2_parts)

    hf_rows_720 = sorted([r for r in plans if r["platform"] == "Higgsfield" and r["res"] == "720p"], key=lambda r: r["usd"])
    mag_rows = sorted([r for r in plans if r["platform"] == "Magnific"], key=lambda r: r["usd"])
    a720 = by_res["720p"][0]
    a3 = (
        f"Sometimes. At 720p the cheapest pay-as-you-go rate is {rate_money(a720['usd'])}/s ({a720['platform']}). "
        f"Higgsfield plans work out from {rate_money(hf_rows_720[0]['usd'])}/s ({hf_rows_720[0]['plan']}) to "
        f"{rate_money(hf_rows_720[-1]['usd'])}/s ({hf_rows_720[-1]['plan']}), and Magnific annual plans from "
        f"{rate_money(mag_rows[0]['usd'])}/s ({mag_rows[0]['plan'].split(' (')[0]}) to {rate_money(mag_rows[-1]['usd'])}/s ({mag_rows[-1]['plan'].split(' (')[0]}). "
        "A plan only wins if you use its credits on HappyWan or other models before they expire. "
        "Plan credits also cover other models, so this counts the whole plan price against HappyWan."
    )
    a4 = (
        "No. None of the pages we checked (fal, Higgsfield, Atlas Cloud, WaveSpeed, Runway, KreatorFlow, loopling, GenMagic, Magnific) lists an unlimited "
        "HappyWan window. The free options are small: fal gives 2 free HappyWan videos at 480p to signed-in users in launch "
        "week (from December 7) and up to 250 at 720p to anyone on a fal plan by December 21, to use by January 31, in fal "
        "Agent only. Higgsfield plans list Happy Wan 1080p free generations: 4 on annual plans and 2 on monthly plans, on "
        "higgsfield.ai only."
    )
    faqs = [
        (QUESTION, a1),
        ("What is the cheapest HappyWan option at 480p, 720p, and 1080p?", a2),
        ("Do credit plans beat the APIs if every credit is used?", a3),
        ("Is there unlimited or free HappyWan?", a4),
        ("How do we calculate this?", (
            "Pay-as-you-go rates are the dollars per second each seller's own page states for HappyWan output, "
            "or a credit count per second times the credit price the page states (Runway). A credit-plan figure is plan "
            "price ÷ credits × credits per clip ÷ seconds, and it assumes every credit you pay for is used. "
            f"HappyWan is not in the VidFare price catalog yet, so these figures were read from each seller's page. Earlier sellers were read on {checked_label()}; KreatorFlow and loopling were read on Dec 28, 2026; GenMagic was read on Dec 29, 2026. "
            "Higgsfield plan prices come from the catalog's plan data. The full method is on the about page."
        )),
    ]

    free_rows = [
        ("fal, signed in (free account)", "2 videos", "480p", "Launch week, from December 7", "fal Agent", FAL_HUB),
        ("fal, on any fal plan by December 21", "Starter 5, Standard 15, Pro 100, Max 250", "720p", "Use by January 31", "fal Agent", FAL_HUB),
        ("Higgsfield annual plans (Starter, Plus, Ultra)", "4 free gens", "1080p", "Not stated", "higgsfield.ai only", HF_PLANS),
        ("Higgsfield monthly plans (Starter, Plus, Ultra)", "2 free gens", "1080p", "Not stated", "higgsfield.ai only", HF_PLANS),
    ]
    free_head = "<thead><tr><th>Where</th><th>Free HappyWan videos</th><th>Res</th><th>When</th><th>Where you use them</th><th>Source</th></tr></thead>"
    free_body = "".join(
        f"<tr><td>{e(w)}</td><td>{e(n)}</td><td>{e(r)}</td><td>{e(t)}</td><td>{e(u)}</td><td>{src(url)} · {e(CHECKED)}</td></tr>"
        for w, n, r, t, u, url in free_rows
    )
    free_table = f'<div class="tblwrap fit"><table>{free_head}<tbody>{free_body}</tbody></table></div>'

    hidden = ([
        ("fal's 50% launch offer",
         f"Every fal HappyWan endpoint page lists $0.05 / $0.10 / $0.20 per second at 480p / 720p / 1080p and says "
         f"“Get 50% off this endpoint until January 14, 2027 at 00:00 UTC” (Jan 13, 2027, 7:00 PM ET (4:00 PM PT)). "
         "The page does not say whether the listed rate already includes the 50%, so the tables rank fal at its listed rate "
         f"and do not halve it ({src(FAL, 'fal HappyWan')}, checked {checked_label()}). fal's HappyWan page says it is "
         "pay-per-use, with no minimums and no subscription."),
    ] if typed_sales.active("fal-happywan-50") else []) + [
        ("Input video is billed too",
         f"Editing, extending and reference-to-video with a source clip cost more than the output-only rates above. "
         f"Higgsfield API: price = (input video seconds + output seconds) × rate ({src(HF_API, 'Higgsfield API')}). "
         f"Runway: 5 / 10 / 20 credits per second of input video on top of output ({src(RUNWAY, 'Runway API pricing')}). "
         f"Atlas Cloud: reference video seconds at the same rate as output, and reference images and audio are free "
         f"({src(ATLAS, 'Atlas Cloud HappyWan')}). fal's image-to-video page says audio and input frames incur no additional "
         "charge. All checked " + checked_label() + "."),
        ("Discounts with no end date",
         f"Atlas Cloud's 10% launch discount (5% on HappyWan Prime) and WaveSpeed's 5% off (10% off on its video-extension endpoint) show no end "
         "date on the pages checked. They can end without notice; the list price is $0.05 / $0.10 / $0.20 per second "
         f"({src(ATLAS, 'Atlas Cloud')}, {src(WAVE, 'WaveSpeed')}). We re-read them at least weekly."),
        ("Credit plans",
         "Credit-plan rates assume every credit is used on HappyWan. Higgsfield's annual Plus and Ultra prices are sale "
         "prices from the current Higgsfield sale; when it ends, the rates rise with the plan price. Higgsfield free "
         "generations and unlimited models work on higgsfield.ai only, not on MCP/CLI, Canvas or Supercomputer. Magnific "
         "annual credits are granted per year and valid for one year. Both pages say prices exclude VAT and local taxes "
         f"({src(HF_PLANS, 'Higgsfield pricing')}, {src(MAG, 'Magnific pricing')})."),
        ("Failed generations",
         "None of the pages checked states a refund rule for failed HappyWan generations. Treat that cost as unknown."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{b}</p>" for t, b in hidden)

    not_listed = [
        f"Replicate: no HappyWan model; replicate.com/alibaba/happy-wan returns page not found and a search for “happy wan” shows Wan 3.0 and older only ({src('https://replicate.com/search?query=happy%20wan', 'Replicate search')}).",
        f"Krea: the pricing page does not mention HappyWan ({src(KREA, 'Krea pricing')}).",
        f"fal HappyWan Prime: fal's HappyWan page lists five standard endpoints and no Prime edition ({src(FAL_HUB, 'fal HappyWan')}).",
    ]

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">HappyWan seller pages checked {e(CHECKED_AT)}. KreatorFlow and loopling checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
{contests_page.for_model(g, "happywan")}
<p>Related: <a href="{root("/guides/happywan-vs-wan-3-0/")}">HappyWan vs Wan 3.0</a> · <a href="{root("/guides/cheapest-wan-3-0/")}">cheapest Wan 3.0</a> · <a href="{root("/guides/cheapest-seedance-2-5/")}">cheapest Seedance 2.5</a> · <a href="{root("/guides/fal-ai-pricing/")}">fal AI pricing</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>
<h2>{e(faqs[1][0])}</h2>
<p>{e(a2)}</p>

<h2>480p</h2>
<p>Lowest dollars per second first. No credit plan we checked lists HappyWan at 480p.</p>
{table("480p")}
<p>Who this resolution suits: drafts and prompt tests. Pay as you go and stop when the work is done; the cheapest rate here is a launch discount.</p>

<h2>720p</h2>
<p>Lowest dollars per second first. Plan rates assume every paid credit is used.</p>
{table("720p")}
<p>Who this resolution suits: most finished social clips. A Higgsfield or Magnific plan beats the APIs here only if you will use the credits; otherwise pay as you go.</p>

<h2>1080p</h2>
<p>Lowest dollars per second first.</p>
{table("1080p")}
<p>Who this resolution suits: final renders. Standard HappyWan at 1080p costs twice the 720p rate per second on every seller we checked.</p>

<h2>HappyWan Prime</h2>
<p>Prime is the faster edition with the same inputs and limits. It costs more per second on every seller that lists it.</p>
{prime_table()}

<h2>Free HappyWan videos</h2>
<p>No seller we checked offers unlimited HappyWan. These are the free videos on offer, from each seller's own page.</p>
{free_table}

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> fal $0.05 / $0.10 / $0.20 per second at 480p / 720p / 1080p, with a 50% off offer until January 14, 2027 at 00:00 UTC; Higgsfield API $0.05 / $0.10 / $0.20 for HappyWan and $0.068 / $0.14 / $0.28 output for HappyWan Prime; Atlas Cloud $0.045 / $0.09 / $0.18 (10% launch discount on $0.05 / $0.10 / $0.20) and Prime $0.068 / $0.14 / $0.28 (re-read Dec 13, 2026, 3:30 PM ET (12:30 PM PT): now $0.0646 / $0.133 / $0.266, 5% off); WaveSpeed text to video $0.0475 / $0.095 / $0.19 (5% off $0.05 / $0.10 / $0.20); Runway 5 / 10 / 20 credits per second for happywan and 6.8 / 14 / 28 for happywan_prime at $0.01 per credit; Higgsfield web app Happy Wan 10 credits per 5 s at 720p and 20 at 1080p, Happy Wan Prime 15 and 32.5; Magnific HappyWan 720p 280 credits per 2 s and HappyWan Prime 1080p 880 credits per 2 s, with annual plans of $14.50 / $33.75 / $82.50 a month for 240K / 600K / 1.5M credits a year. KreatorFlow and loopling were read Dec 28, 2026, 10:15 PM ET (7:15 PM PT): KreatorFlow HappyWan $0.0495 / $0.062 / $0.099 and HappyWan Prime $0.085 / $0.12 / $0.139 at 480p / 720p / 1080p; loopling HappyWan $0.0385 / $0.077 / $0.154. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): HappyWan $0.075 / $0.15 / $0.30 and HappyWan Prime $0.102 / $0.21 / $0.42 at 480p / 720p / 1080p, audio included. Prime also lists 4K at $0.765/s, which this guide does not rank.</p>
<p><b>Unknown:</b> whether fal's listed rate already includes its 50% offer; end dates for the Atlas Cloud and WaveSpeed discounts; a refund rule for failed generations; Higgsfield and Magnific HappyWan at 480p, and Magnific standard HappyWan at 1080p. Invented figures are not shown for those gaps.</p>
<p><b>Checked, but HappyWan not listed:</b></p>
<ul class="small">{"".join(f"<li>{x}</li>" for x in not_listed)}</ul>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a3)}</p>
<h2>{e(faqs[3][0])}</h2>
<p>{e(a4)}</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
