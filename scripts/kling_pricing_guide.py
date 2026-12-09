import guide_tables
"""Guide: Kling AI pricing and credits.

Imported by scripts/build_site.py. Official membership prices were read from
Kling's membership page on 2026-11-14. Official API rates were read from
Kling's API pricing document the same day and match data/prices.json.
"""
PATH = "/guides/kling-ai-pricing/"
LABEL = "Kling AI pricing"
PHRASE = "Kling AI pricing and credits"
QUESTION = "How much does Kling AI cost, and what do credits buy?"
KLING_PLANS = "https://kling.ai/app/membership/membership-plan"
KLING_API = "https://kling.ai/document-api/pricing/base/video.md"
KLING_MARKETING = "https://kling.ai/pricing"
PAID_TERMS = "https://kling.ai/docs/payment-policy"
TERMS_CHECKED = "2026-11-18"
MODEL_PATH = "/models/kling-3-0/"
CALC_PATH = "/calculator/?model=kling-3-0&seconds=10"
CHECKED = "2026-11-14"
# Official per-second credit rates for Kling VIDEO 3.0, from Kling's model
# user guide, and the 4K rate from Kling's credit cost guide (Jul 28, 2026).
# Both read 2026-11-30.
CREDITS_CHECKED = "2026-11-30"
KLING_V3_GUIDE = "https://kling.ai/quickstart/klingai-video-3-model-user-guide"
KLING_CREDIT_GUIDE = "https://kling.ai/blog/kling-video-3-0-credit-cost-guide"
CREDIT_RATES = [
    # mode, credits per second, source
    ("720p, no native audio", 6, KLING_V3_GUIDE),
    ("1080p, no native audio", 8, KLING_V3_GUIDE),
    ("720p, native audio", 9, KLING_V3_GUIDE),
    ("1080p, native audio", 12, KLING_V3_GUIDE),
    ("Native 4K", 30, KLING_CREDIT_GUIDE),
]

# Official membership prices from the membership-plan page and the
# memberships-by-duration payload that page loaded on 2026-11-14.
# Prices are USD. Credits are the amounts the page displays (660, 3000, …).
# Yearly plans grant that credit amount each month for 12 months.
# First-month "FIRST" prices are a one-time 30% off list, per the page.
MONTHLY_PLANS = [
    # name, credits/mo, first, then, list, first per-100, then per-100
    ("Standard", 660, 6.99, 8.80, 10.00, 1.06, 1.33),
    ("Pro", 3000, 25.99, 32.56, 37.00, 0.87, 1.09),
    ("Premier (8,000 credits)", 8000, 64.99, 80.96, 92.00, 0.81, 1.01),
    ("Premier (18,000 credits)", 18000, 144.99, 181.99, 207.00, 0.81, 1.01),
    ("Premier (28,000 credits)", 28000, 225.99, 283.99, 322.00, 0.81, 1.01),
    ("Premier (38,000 credits)", 38000, 299.99, 376.99, 428.00, 0.79, 0.99),
    ("Ultra+", 57000, 432.99, 544.99, 619.00, 0.76, 0.96),
]
YEARLY_PLANS = [
    # name, credits/mo, yearly, list yearly, per-100
    ("Standard", 660, 79.20, 120.00, 1.00),
    ("Pro", 3000, 293.04, 444.00, 0.81),
    ("Premier (8,000 credits)", 8000, 728.64, 1104.00, 0.76),
    ("Premier (18,000 credits)", 18000, 1639.99, 2484.00, 0.76),
    ("Premier (28,000 credits)", 28000, 2550.99, 3864.00, 0.76),
    ("Premier (38,000 credits)", 38000, 3389.99, 5136.00, 0.74),
    ("Ultra+", 57000, 4902.99, 7428.00, 0.72),
]
# Credit packs from the same page's points payload, checked 2026-11-14.
# Purchased credits: paid-service terms say validity is 2 years.
CREDIT_PACKS = [
    # bought, bonus, price, per-100
    (330, 0, 5.00, 1.52),
    (660, 0, 10.00, 1.52),
    (1320, 0, 20.00, 1.52),
    (3300, 200, 50.00, 1.43),
    (6600, 900, 100.00, 1.33),
    (13200, 2800, 200.00, 1.25),
    (39600, 8400, 600.00, 1.25),
    (79200, 16800, 1200.00, 1.25),
]

# Resource-package units printed alongside the official API dollar rates (KLING_API, checked 2026-11-14).
API_UNITS = {
    "r059": "0.6 Units",
    "r060": "0.8 Units",
    "r061": "3.0 Units",
    "r062": "0.9 Units",
    "r063": "1.2 Units",
    "r064": "0.8 Units",
    "r065": "1.0 Unit",
}


def _src(g, url, text="source"):
    e = g["e"]
    href, rel = g["outbound"](url)
    return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'


def checked_pt(date):
    """Date-only check label, e.g. 'Nov 23, 2026'. A date carries no clock, so no zone."""
    from timefmt import day_label
    return day_label(date)


def usd(v, places=2):
    q = f"{float(v):.{places}f}"
    if places > 2:
        q = q.rstrip("0").rstrip(".")
        if "." in q:
            whole, frac = q.split(".", 1)
            if len(frac) < 2:
                q = whole + "." + frac.ljust(2, "0")
    return f"${q}"


def blurb(g):
    official = [r for r in g["rows"] if r.get("platform") == "Kling API" and r.get("id") == "r059"]
    rate = g["rate_money"](official[0]["usd_per_second"]) if official else "$0.084"
    return (
        f"Official Kling plans and credits, official API rates from {rate}/s "
        f"at 720p without audio, and cheaper catalog routes we track."
    )


def description(g):
    last = g["LAST"]
    official = [r for r in g["rows"] if r.get("platform") == "Kling API" and r.get("id") == "r059"]
    rate = g["rate_money"](official[0]["usd_per_second"]) if official else "$0.084"
    text = (
        "Kling Standard, Pro, Premier and Ultra+ plans, official API rates "
        f"from {rate}/s at 720p, and cheaper catalog routes. Last checked {last}."
    )
    if len(text) > 160:
        raise SystemExit(f"{PATH} meta description is over 160 characters: {len(text)}")
    return text


def render(g):
    e, root, LAST = g["e"], g["root"], g["LAST"]
    rate_money = g["rate_money"]
    cost_money = g["cost_money"]
    plat_link = g["plat_link"]
    outbound = g["outbound"]
    shown_resolution = g["shown_resolution"]
    tag = g["tag"]
    deal_badges = g["deal_badges"]
    assumption_html = g["assumption_html"]

    dates = [CHECKED, CREDITS_CHECKED]
    kling_rows = guide_tables.active_rows(g, model="kling-3-0")
    for r in kling_rows:
        if r.get("checked"):
            dates.append(r["checked"])
    g["SITEMAP_LASTMOD"][PATH] = max(dates)

    def src(url, text="source"):
        return _src(g, url, text)

    def row_source(r):
        href, rel = outbound(r["source_url"])
        link = f'<a href="{e(href)}" rel="{rel}" target="_blank">source</a>'
        return f'{link}, checked {e(checked_pt(r.get("checked")))}'

    official = [r for r in kling_rows if r.get("platform") == "Kling API"]
    by_id = {r["id"]: r for r in official}
    r059 = by_id["r059"]
    r060 = by_id["r060"]
    r061 = by_id["r061"]
    r062 = by_id["r062"]
    r063 = by_id["r063"]
    r064 = by_id["r064"]
    r065 = by_id["r065"]
    cheapest = kling_rows[0]
    verified = [r for r in kling_rows if r.get("status") == "verified"]
    cheapest_verified = verified[0]

    ten_no = cost_money(r059["usd_per_second"] * 10)
    ten_yes = cost_money(r062["usd_per_second"] * 10)

    # --- official plan tables ---
    def comma(n):
        return f"{int(n):,}"

    plan_src_cell = f'<td class="small">{src(KLING_PLANS, "source")}, checked {e(checked_pt(CHECKED))}</td>'
    monthly_body = []
    for name, credits, first, then, list_p, p100_first, p100_then in MONTHLY_PLANS:
        monthly_body.append(
            "<tr>"
            f"<td>{e(name)}</td>"
            f'<td class="num">{comma(credits)}</td>'
            f'<td class="num">{usd(list_p)}</td>'
            f'<td class="num">{usd(first)}</td>'
            f'<td class="num">{usd(then)}</td>'
            f'<td class="num">{usd(p100_then)}</td>'
            f"{plan_src_cell}"
            "</tr>"
        )
    monthly_table = (
        '<div class="tblwrap fit"><table><thead><tr>'
        "<th>Plan</th><th>Credits / month</th><th>List</th><th>First month</th>"
        "<th>Then / month</th><th>$ / 100 credits (ongoing)</th><th>Source and date checked</th>"
        "</tr></thead><tbody>" + "".join(monthly_body) + "</tbody></table></div>"
    )

    yearly_body = []
    for name, credits, yearly, list_y, p100 in YEARLY_PLANS:
        yearly_body.append(
            "<tr>"
            f"<td>{e(name)}</td>"
            f'<td class="num">{comma(credits)}</td>'
            f'<td class="num">{usd(list_y)}</td>'
            f'<td class="num">{usd(yearly)}</td>'
            f'<td class="num">{usd(yearly / 12, 2)}</td>'
            f'<td class="num">{usd(p100)}</td>'
            f"{plan_src_cell}"
            "</tr>"
        )
    yearly_table = (
        '<div class="tblwrap fit"><table><thead><tr>'
        "<th>Plan</th><th>Credits / month</th><th>List / year</th><th>Yearly price</th>"
        "<th>Equivalent / month</th><th>$ / 100 credits</th><th>Source and date checked</th>"
        "</tr></thead><tbody>" + "".join(yearly_body) + "</tbody></table></div>"
    )

    credits_body = []
    for mode, cps, url in CREDIT_RATES:
        credits_body.append(
            "<tr>"
            f"<td>{e(mode)}</td>"
            f'<td class="num">{cps}</td>'
            f'<td class="num">{cps * 5}</td>'
            f'<td class="num">{cps * 10}</td>'
            f'<td class="num">{cps * 15}</td>'
            f'<td class="small">{src(url, "source")}, checked {e(checked_pt(CREDITS_CHECKED))}</td>'
            "</tr>"
        )
    credits_table = (
        '<div class="tblwrap fit"><table><thead><tr>'
        "<th>Kling VIDEO 3.0 mode</th><th>Credits / second</th><th>5 s clip</th><th>10 s clip</th>"
        "<th>15 s clip</th><th>Source and date checked</th>"
        "</tr></thead><tbody>" + "".join(credits_body) + "</tbody></table></div>"
    )
    rate_body = []
    for name, credits, first, then, list_p, p100_first, p100_then in MONTHLY_PLANS:
        cells = "".join(
            f'<td class="num">{usd(then / credits * cps, 3)}</td>' for _, cps, _ in CREDIT_RATES
        )
        rate_body.append(f"<tr><td>{e(name)}</td>{cells}</tr>")
    plan_rate_table = (
        '<div class="tblwrap fit"><table><thead><tr><th>Plan (ongoing monthly)</th>'
        + "".join(f"<th>{e(m)} $/s</th>" for m, _, _ in CREDIT_RATES)
        + "</tr></thead><tbody>" + "".join(rate_body) + "</tbody></table></div>"
    )

    pack_body = []
    for bought, bonus, price, p100 in CREDIT_PACKS:
        total = bought + bonus
        bonus_txt = f"{comma(bought)} + {comma(bonus)} bonus" if bonus else comma(bought)
        pack_body.append(
            "<tr>"
            f'<td class="num">{bonus_txt}</td>'
            f'<td class="num">{comma(total)}</td>'
            f'<td class="num">{usd(price)}</td>'
            f'<td class="num">{usd(p100)}</td>'
            f"{plan_src_cell}"
            "</tr>"
        )
    pack_table = (
        '<div class="tblwrap fit"><table><thead><tr>'
        "<th>Credits in the pack</th><th>Total credits</th><th>Price</th><th>$ / 100 credits</th><th>Source and date checked</th>"
        "</tr></thead><tbody>" + "".join(pack_body) + "</tbody></table></div>"
    )

    api_rows = sorted(official, key=lambda r: (r["usd_per_second"], r["id"]))
    api_body = []
    for r in api_rows:
        res = shown_resolution(r)
        audio_txt = guide_tables.audio_label(g, r)
        if r["id"] == "r061":
            audio_txt = "with or without native audio"
        clip10 = cost_money(r["usd_per_second"] * 10)
        units = API_UNITS.get(r["id"], "not listed")
        api_body.append(
            "<tr>"
            f'<td>{plat_link(r["platform"], r["source_url"])}</td>'
            f'<td>{e(guide_tables.plan_label(r))}</td>'
            f'<td>{e(g["shown_tier"](r))}</td>'
            f'<td>{e(r.get("variant") or "")}</td>'
            f"<td>{e(res)}</td>"
            f"<td>{e(audio_txt)}</td>"
            f'<td class="num"><span class="amt">{rate_money(r["usd_per_second"])}/s</span></td>'
            f'<td class="num">{clip10}</td>'
            f"<td>{e(units)}</td>"
            f'<td class="small">{row_source(r)}</td>'
            "</tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table><thead><tr>'
        "<th>Seller</th><th>Plan</th><th>Tier</th><th>Official API variant</th><th>Resolution</th><th>Audio</th>"
        "<th>$ / sec</th><th>Per 10s</th><th>Units on the official table</th><th>Source and date checked</th>"
        "</tr></thead><tbody>" + "".join(api_body) + "</tbody></table></div>"
    )

    cmp_table = guide_tables.price_table(
        g, kling_rows, table_id="prices", include_model=False, include_10s=True, min_width=1180
    )

    hf = src(KLING_PLANS, "Kling membership plans")
    api_src = src(KLING_API, "official API pricing document")
    terms = src(PAID_TERMS, "Kling Terms of Paid Service")
    model_href = root(MODEL_PATH)
    calc_href = root(CALC_PATH)
    cheap_href = root("/guides/cheapest-ai-video-generator/")
    hf_href = root("/guides/higgsfield-pricing/")
    budget_href = root("/guides/ai-video-project-budget/")

    q_plans = "What do official Kling plans cost in " + __import__("timefmt").us_today().strftime("%B %Y") + "?"
    a_plans = (
        f"On {checked_pt(CHECKED)}, the official membership page listed Standard, Pro, "
        "Premier (with 8,000, 18,000, 28,000 or 38,000 credits a month), and Ultra+, "
        "plus a Business tab. Monthly plans show a one-time first-month price, then a "
        "lower-than-list ongoing monthly price. Yearly plans are billed once a year and "
        "grant the listed credits each month for 12 months. The figures are in the tables "
        f"on this page, from {KLING_PLANS}."
    )
    q_credits = "What do official Kling credits buy per second or per clip?"
    a_credits = (
        "Kling publishes Kling VIDEO 3.0 credits per second in its model user guide: "
        "6 credits a second at 720p and 8 at 1080p without native audio, 9 at 720p and 12 at "
        "1080p with native audio, and 2 more a second for voice control. Its credit cost guide "
        "lists native 4K at 30 credits a second. A 5-second silent 720p clip is 30 credits. "
        "The membership page's figure of 33 720p videos on Standard (150 on Pro, 400 on Premier "
        "8,000) works out to 20 credits a video, about 3.3 seconds at 6 credits a second; at "
        "30 credits, 5-second silent 720p clips come to 22, 100 and 266. Official API billing "
        "uses a separate resource-package unit priced in dollars on the API document, "
        "not the app credit packs."
    )
    q_api = "What does the official Kling API charge for Kling 3.0?"
    a_api = (
        f"The official API document, checked {checked_pt(r059.get('checked') or CHECKED)}, prices Kling 3.0 at "
        f"{rate_money(r059['usd_per_second'])}/s at 720p without native audio ({ten_no} per 10 seconds) "
        f"and {rate_money(r062['usd_per_second'])}/s at 720p with native audio ({ten_yes} per 10 seconds). "
        f"1080p is {rate_money(r060['usd_per_second'])}/s without audio and {rate_money(r063['usd_per_second'])}/s with audio. "
        f"4K is {rate_money(r061['usd_per_second'])}/s with or without native audio. Kling 3.0 Turbo with "
        f"native audio is {rate_money(r064['usd_per_second'])}/s at 720p and {rate_money(r065['usd_per_second'])}/s at 1080p. "
        "Those dollar figures match the Kling API rows in our catalog."
    )
    q_cheaper = "When is pay-as-you-go or a plan elsewhere cheaper?"
    a_cheaper = (
        f"The cheapest Kling 3.0 rate we track is {rate_money(cheapest['usd_per_second'])}/s "
        f"on {cheapest['platform']} ({guide_tables.plan_tier_phrase(guide_tables.plan_label(cheapest), g['shown_tier'](cheapest))}, {shown_resolution(cheapest)}, {guide_tables.prose_audio_label(g, cheapest)}), "
        f"{'a credit-plan estimate' if cheapest.get('status') == 'estimate' else 'a verified rate'}, "
        f"checked {checked_pt(cheapest.get('checked'))}. The cheapest verified rate is "
        f"{rate_money(cheapest_verified['usd_per_second'])}/s on {cheapest_verified['platform']} "
        f"({guide_tables.plan_tier_phrase(guide_tables.plan_label(cheapest_verified), g['shown_tier'](cheapest_verified))}, {shown_resolution(cheapest_verified)}, {guide_tables.prose_audio_label(g, cheapest_verified)}). "
        f"Both undercut the official API's {rate_money(r059['usd_per_second'])}/s at 720p without audio. "
        "A credit-plan rate only holds if you use the credits you pay for. Official API "
        "rates can still be cheaper than some other APIs, including fal Pro and several "
        "Runway API variants. Affiliate links never change this price order."
    )
    q_unknown = "What is confirmed, and what is not?"
    a_unknown = (
        f"Confirmed {checked_pt(CHECKED)} on official Kling pages: the membership plan "
        "prices, monthly credit allotments, first-month and ongoing monthly prices, yearly "
        "prices, credit packs, and the official API dollar rates for Kling 3.0 (and the "
        "other official API rows on the same document, which are not in this catalog). "
        "Confirmed in our catalog the same day: the third-party $/s rows in the comparison "
        "table, each with its vendor URL. Confirmed {cc} on Kling's model user guide and credit "
        "cost guide: Kling VIDEO 3.0 credits per second, shown in the credits-per-clip table. "
        "Unknown: whether the "
        f"marketing page at {KLING_MARKETING} lists a different regional price (that URL "
        "rendered as a product page, not a plan table); and a Replicate Kling 3.0 rate, "
        "because we do not have one in the catalog."
    )

    # Avoid the substring "subscribe" in FAQ JSON-LD (it also matches "subscription").
    seedance_rows = [r for r in g["rows"] if r.get("model") == "seedance-2-5"]
    cheapest_seedance = min(seedance_rows, key=lambda r: (r["usd_per_second"], r["id"])) if seedance_rows else None

    q_cancel = "How do I cancel a Kling paid plan?"
    a_cancel = (
        f"Kling's Terms of Paid Service, effective Oct 10, 2026, and re-read {checked_pt(TERMS_CHECKED)}, "
        "tell you to cancel a Stripe-billed plan in Stripe, an iOS plan in the iPhone or iPad Settings app or the App Store purchase history, "
        "and a Google Play plan in Google Play. After a paid plan is activated, fees are not refundable unless those terms specifically allow it. "
        "Turning off credit auto-recharge is a separate step inside Kling (Profile, then Credits, then Auto-Recharge Management) and does not cancel a paid plan."
    )
    q_credits_how = "How do official Kling credits work?"
    a_credits_how = (
        f"The same terms, re-read {checked_pt(TERMS_CHECKED)}, distinguish plan credits from purchased credit packs. "
        "Credits that come with a paid plan are distributed each month and, as of those terms, are valid for 1 month from the date they are added to your account. "
        "Credits you buy (including auto-recharge purchases) are valid for 2 years from the date they are added. "
        "Credits with the shorter remaining validity period are used first. "
        "Kling VIDEO 3.0 uses 6 to 12 credits a second depending on resolution and audio (30 for native 4K); see the credits-per-clip table on this page."
    )
    q_vs_seedance = "How does Kling 3.0 compare with Seedance 2.5 on price?"
    if cheapest_seedance:
        a_vs_seedance = (
            f"In our catalog, the cheapest Kling 3.0 rate we track is {rate_money(cheapest['usd_per_second'])}/s "
            f"on {cheapest['platform']} ({cheapest['variant']}, {shown_resolution(cheapest)}), "
            f"checked {checked_pt(cheapest.get('checked'))}. The cheapest Seedance 2.5 rate we track is "
            f"{rate_money(cheapest_seedance['usd_per_second'])}/s on {cheapest_seedance['platform']} "
            f"({cheapest_seedance['variant']}, {shown_resolution(cheapest_seedance)}), "
            f"checked {checked_pt(cheapest_seedance.get('checked'))}. "
            "Those figures are not a quality ranking. A credit-plan rate only holds if you use the credits you pay for. "
            "Affiliate links never change this price order."
        )
    else:
        a_vs_seedance = (
            f"The cheapest Kling 3.0 rate we track is {rate_money(cheapest['usd_per_second'])}/s "
            f"on {cheapest['platform']}. A Seedance 2.5 comparison row was not available in the catalog when this page was built."
        )
    q_free = "Is Kling free?"
    a_free = (
        "Kling sells paid Standard, Pro, Premier, and Ultra+ plans, which are listed on this page from the official membership page. "
        f"The Terms of Paid Service, re-read {checked_pt(TERMS_CHECKED)}, describe those paid plans and do not describe a free plan. "
        "Kling publishes credits per second for paid clips, but not how many credits a free account gets, so this guide does not invent a free-clip count. "
        "The Is Kling AI free guide covers the free Basic tier and what the official pages do and do not state."
    )

    faqs = [
        (QUESTION, a_plans),
        (q_plans, a_plans),
        (q_credits, a_credits),
        (q_credits_how, a_credits_how),
        (q_api, a_api),
        (q_cheaper, a_cheaper),
        (q_cancel, a_cancel),
        (q_vs_seedance, a_vs_seedance),
        (q_free, a_free),
        (q_unknown, a_unknown),
    ]
    for q, a in faqs:
        raw = (q + " " + a).lower()
        for bad in ("subscribe", "newsletter", "buttondown"):
            if bad in raw:
                raise SystemExit(f"{PATH} FAQ text contains {bad}")

    lead = (
        f"Official Kling membership plans, read {e(checked_pt(CHECKED))} from "
        f"{hf}, start at {usd(6.99)} for the first month of Standard (then {usd(8.80)}/month; "
        f"list {usd(10)}/month) with 660 credits a month. The official API, from {api_src}, "
        f"charges {rate_money(r059['usd_per_second'])}/s at 720p without native audio ({ten_no} per 10 seconds) "
        f"and {rate_money(r062['usd_per_second'])}/s with native audio ({ten_yes} per 10 seconds). "
        f"Those API figures match our catalog. The cheapest Kling 3.0 rate we track is "
        f"{rate_money(cheapest['usd_per_second'])}/s on {e(cheapest['platform'])} "
        f"({e(guide_tables.plan_label(cheapest))}, {e(shown_resolution(cheapest))}, {e(guide_tables.prose_audio_label(g, cheapest))}). "
        f"Kling's own guide prices app clips at 6 credits a second (720p, no audio), about {usd(8.80 / 660 * 6, 3)}/s on Standard at the ongoing price if you use every credit."
    )

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>Cheapest catalog route.</b> {e(rate_money(cheapest['usd_per_second']))}/s on {e(cheapest['platform'])} ({e(guide_tables.plan_tier_phrase(guide_tables.plan_label(cheapest), g['shown_tier'](cheapest)))}, {e(shown_resolution(cheapest))}, {e(guide_tables.prose_audio_label(g, cheapest))}), checked {e(checked_pt(cheapest.get('checked')))}.</li>
<li><b>Cheapest verified pay-as-you-go rate.</b> {e(rate_money(cheapest_verified['usd_per_second']))}/s on {e(cheapest_verified['platform'])} ({e(shown_resolution(cheapest_verified))}, {e(guide_tables.prose_audio_label(g, cheapest_verified))}), checked {e(checked_pt(cheapest_verified.get('checked')))}.</li>
<li><b>Official Kling API.</b> {e(rate_money(r059['usd_per_second']))}/s at 720p without audio ({e(ten_no)} per 10s) and {e(rate_money(r062['usd_per_second']))}/s with audio ({e(ten_yes)} per 10s), checked {e(checked_pt(r059.get('checked') or CHECKED))}.</li>
<li><b>Official app plans.</b> From {usd(6.99)} first month ({usd(8.80)}/mo ongoing) for Standard (660 credits/mo), checked {e(checked_pt(CHECKED))}. At Kling's published 6 credits a second (720p, no audio), that is {usd(8.80 / 660 * 6, 3)}/s if you use every credit; see <a href="#credits-per-clip">credits per clip</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › Kling AI pricing</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{lead}</p>
<p class="small">Last checked {e(LAST)}. Official membership and API figures were read {e(checked_pt(CHECKED))}. Catalog rows below use the date on each row. See the <a href="{e(model_href)}">Kling 3.0 model page</a> and the <a href="{e(calc_href)}">credit calculator for a 10-second Kling 3.0 clip</a>.</p>
{takeaways}

<h2>Kling 3.0 per-second prices across sellers</h2>
<p>Every Kling 3.0 row in data/prices.json is sorted cheapest first, split by resolution and audio, with seller, plan, tier, usage assumption, and source. Affiliate links never change this price order.</p>
{cmp_table}

<h2>{e(QUESTION)}</h2>
<p>{e(a_plans)}</p>
<h2>{e(q_plans)}</h2>
<p>The official membership page, opened {e(checked_pt(CHECKED))} without signing in, lists Standard, Pro, Premier, and Ultra+, with Yearly (34% off the listed yearly price), Monthly (12% off list after the first month), and Business tabs. Monthly plans show a one-time first-month offer (the page says it is available once) and then a lower ongoing monthly price. Premier lets you pick 8,000, 18,000, 28,000, or 38,000 credits a month; the page's default Premier tile was 18,000. Yearly plans are billed once a year and grant the listed credits each month for 12 months. A free Basic tier appears in the comparison grid at {usd(0)}. {hf}.</p>
{monthly_table}
<p class="small">Monthly first-month prices are 30% off list, except Premier 8,000 credits, which the payload lists at 29% off ({usd(64.99)} vs {usd(92)} list). Ongoing monthly prices are 12% off list. $ / 100 credits in this table is the ongoing monthly rate, not the first-month rate.</p>
<h3>Yearly official plans</h3>
{yearly_table}
<p class="small">Yearly prices are 34% off the listed yearly total (12× the monthly list). Equivalent / month is the yearly price divided by 12, rounded to the cent. Credits / month are granted each month of the year, not once a year.</p>
<p>The Business tab, from the same page load, listed a Pro-level team plan at {usd(98)} per seat per month (ongoing), or {usd(876)} per seat per year, with 10,000 credits a month per seat and a default of 3 seats. Seat totals were listed from 3 to 15 seats. {hf}.</p>

<h2>Official credit packs</h2>
<p>The same membership page also sells credit packs. Larger packs include bonus credits. Kling's {terms} (effective Oct 10, 2026) say purchased credits are valid for 2 years. These packs are not the official API resource packages.</p>
{pack_table}

<h2 id="credits-per-clip">{e(q_credits)}</h2>
<p>{e(a_credits)} Sources: {src(KLING_V3_GUIDE, "Kling VIDEO 3.0 model user guide")} and {src(KLING_CREDIT_GUIDE, "Kling credit cost guide")}, checked {e(checked_pt(CREDITS_CHECKED))}.</p>
{credits_table}
<p class="small">Voice control adds 2 credits a second (10 per 5-second clip). Kling's guide lists durations from 3 to 15 seconds.</p>
{plan_rate_table}
<p class="small">$/s is the ongoing monthly price ÷ monthly credits × credits per second, from the plan table above. It assumes you use every credit you pay for; unused credits make the real cost higher. First-month and yearly prices are lower.</p>
<h2>{e(q_credits_how)}</h2>
<p>{e(a_credits_how)} Source: {terms}, re-read {e(checked_pt(TERMS_CHECKED))}.</p>

<h2>{e(q_api)}</h2>
<p>{e(a_api)}</p>
<p>The official API document bills Kling 3.0 per second of output. A 10-second 720p clip is {ten_no} without native audio and {ten_yes} with native audio. The document also lists other official models, including Kling 4.0, Kling 4.0 Flash, Kling 3.0 Omni, Kling O1, and Kling 2.6. Those models are not in this catalog, so they are not turned into ranked $/s rows here. The dollar figures below are the ones printed on the official table, checked {e(checked_pt(CHECKED))}. {api_src}.</p>
{api_table}

<h2>Cheaper routes we track</h2>
<p>See the <a href="#prices">dated Kling 3.0 price table at the top of this guide</a> for all {len(kling_rows)} catalog rows sorted lowest $/s first. A credit-plan figure is plan price ÷ credits × credits per clip, and it assumes every credit you pay for is used. Unused credits make the real cost higher. Higgsfield links can be affiliate links; they never change this price order. Official API rows are included so you can see which third-party rates beat them. Krea also offers Kling, but does not publish a per-second or per-model video price, so it is not in this ranking; see <a href="{e(root("/platforms/krea/"))}">Krea AI video plan prices</a>.</p>
<p>fal also publishes Standard rates of {rate_money(r059['usd_per_second'])}/s without audio and {rate_money(r062['usd_per_second'])}/s with audio, matching the official 720p API, plus {rate_money(0.154)}/s with voice control, on {src("https://fal.ai/models/fal-ai/kling-video/v3/standard/text-to-video", "fal's Kling 3.0 Standard text-to-video page")}, checked {e(checked_pt(CHECKED))}. Our catalog stores fal's Pro rows in the opening table ({', '.join(rate_money(r['usd_per_second']) + '/s ' + guide_tables.audio_label(g, r) for r in kling_rows if r.get('platform') == 'fal')}), plus a {rate_money(0.196)}/s voice-control modifier noted on the Pro page. Replicate is not in our Kling 3.0 catalog, so no Replicate rate is shown.</p>
<p>Related: <a href="{e(cheap_href)}">cheapest rate we track for each model</a> · <a href="{e(hf_href)}">Higgsfield pricing explained</a> · <a href="{root("/guides/runway-pricing/")}">Runway pricing per second</a> · <a href="{e(budget_href)}">project budget calculator</a> · <a href="{e(model_href)}">every Kling 3.0 row on the model page</a>.</p>

<h2>{e(q_cheaper)}</h2>
<p>{e(a_cheaper)}</p>

<h2>{e(q_cancel)}</h2>
<p>{e(a_cancel)}</p>
<p>The official unsubscription steps in those terms are: for Stripe payments, use “Manage my subscription,” then “Cancel subscription,” then go to Stripe to manage the plan; for iOS 12 and above, open Settings, tap your name, open Subscriptions, choose the KLING AI plan, and tap Cancel Subscription (or cancel it from the App Store account purchase history); for older iOS, use Settings → iTunes Store &amp; App Store → Apple ID → Subscriptions; for Google Play, open subscriptions, select the plan, and tap Cancel subscription. Source: {terms}, re-read {e(checked_pt(TERMS_CHECKED))}.</p>

<h2>{e(q_vs_seedance)}</h2>
<p>{e(a_vs_seedance)} Related: <a href="{root("/models/seedance-2-5/")}">Seedance 2.5 model page</a> · <a href="{root("/guides/cheapest-seedance-2-5/")}">cheapest Seedance 2.5 rates we track</a> · <a href="{root("/guides/seedance-2-5-unlimited/")}">Unlimited Seedance 2.5 plans</a> · <a href="{e(model_href)}">Kling 3.0 model page</a>.</p>

<h2>{e(q_free)}</h2>
<p>{e(a_free)} <a href="{root("/guides/is-kling-ai-free/")}">Is Kling AI free?</a></p>

<h2>{e(q_unknown)}</h2>
<p>{e(a_unknown)}</p>
<p><b>Confirmed {e(checked_pt(CHECKED))} on official Kling pages:</b> Standard, Pro, Premier (four credit tiers), and Ultra+ monthly and yearly prices, first-month and ongoing monthly prices, credits per month, credit packs, the Business seat prices above, and the official API dollar rates for Kling 3.0. The membership page loaded without a login. Purchased-credit validity of 2 years is in the paid-service terms dated Oct 10, 2026.</p>
<p><b>Confirmed in the catalog the same day:</b> every third-party and official API $/s row in the comparison table, each with its vendor URL and checked date.</p>
<p><b>Confirmed {e(checked_pt(CREDITS_CHECKED))}:</b> Kling VIDEO 3.0 credits per second, from {src(KLING_V3_GUIDE, "Kling's VIDEO 3.0 model user guide")} and {src(KLING_CREDIT_GUIDE, "Kling's credit cost guide")} (native 4K).</p>
<p><b>Unknown:</b> a regional price, if any, that appears only after sign-in; a Replicate Kling 3.0 rate; and whether official API resource-package units can be mixed with app credits (the two price lists are presented as separate products).</p>
<p class="small">Affiliate links never change this price order.</p>
{g["how_block"]()}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
