"""Guide: Best AI short drama generators, cost per episode compared.

Imported by scripts/build_site.py. Prices AI short drama (micro drama) episodes:
Higgsfield's subscription first, then the number of tries an episode can take,
then the same episode on Higgsfield's pay-as-you-go API, then the other tools
that sell a dedicated drama workflow. Every figure below was read on the
seller's own page (or quoted by Higgsfield's own cost estimator) at CHECKED_AT
and is typed in with its quote. A tool that publishes no price is listed as
"not published", never guessed.

Unit: one 60-second finished vertical episode. A "pass" is generating all 60
seconds once. Tries are a range, not a measured rate. The page makes no claim
about output quality.
"""
from decimal import Decimal

import deal_copy
import plan_spend
import timefmt
import typed_sales

PATH = "/guides/ai-short-drama-generator-cost/"
LABEL = "AI short drama cost"
PHRASE = "Best AI short drama generators: cost per episode compared"
QUESTION = "What does a 1-minute AI short drama episode cost?"

CHECKED = "2026-12-13"
CHECKED_AT = "Dec 13, 2026, 3:30 PM ET (12:30 PM PT)"
EPISODE_S = 60

# ---------------------------------------------------------------- Higgsfield
HF_PRICING_MD = "https://higgsfield.ai/pricing.md"
HF_PRICING = "https://higgsfield.ai/pricing"
HF_SHORT_DRAMA = "https://higgsfield.ai/short-drama"
HF_SD_BLOG = "https://higgsfield.ai/blog/higgsfield-short-drama-studio"
HF_SD_HOWTO = "https://higgsfield.ai/blog/how-to-make-ai-short-drama-series"
HF_LAUNCH = "https://higgsfield.ai/blog/higgsfield-opens-14b-microdrama-market"
HF_API_SD25 = "https://open.higgsfield.ai/models/bytedance/seedance-2.5/text-to-video"
PELTON = "https://jamespelton.me/articles/ai-short-drama-higgsfield/"

# Plans come from our price catalog (data/prices.json "plans"), so a sale price
# switches back to the regular price when the daily check sees it end.
HF_PLAN_IDS = ["hf-plus-annual", "hf-plus-monthly", "hf-ultra-annual", "hf-ultra-monthly"]
HF_MAIN = "hf-ultra-annual"
# Starter ($19/mo, 270 credits) lists "Seedance 2.0 Fast & 2.0 Mini access" only, so it is left out.
HF_STARTER_QUOTE = "Seedance 2.0 Fast & 2.0 Mini access"

# Seedance 2.5 credits per second in the Higgsfield web app. Higgsfield's cost
# estimator quoted a 10-second 9:16 clip with audio at these totals; 30 s at
# 720p quoted 210 (linear), and audio off quoted the same 70 at 720p.
HF_CPS = {"480p": 3, "720p": 7, "1080p": 16}
HF_CPS_QUOTE = (
    "Seedance 2.5, 10 s, 9:16, audio on: 480p 30 credits · 720p 70 credits · 1080p 160 credits "
    "(30 s at 720p: 210 credits; audio off at 720p: 70 credits)"
)

# Kling 4.0 credits per second in the Higgsfield web app, as quoted by its estimator
# (same figures the music video guide uses).
def _k4():
    import music_video_guide as mv
    return ({"720p": mv.HF_CPS["k4-720p"], "1080p": mv.HF_CPS["k4-1080p"]}, mv.HF_CPS_QUOTE)


# Live re-reads for this page at CHECKED_AT, on top of the music video guide's re-checks earlier the same day.
RECHECKED = ("Atlas Cloud Seedance 2.5 720p ~$0.2817/s (matches the raised rate); fal, Replicate, Runway, WaveSpeed, Kie.ai, "
             "Krea, Magnific, Segmind and Kling's API as re-read for the music video guide on Dec 13, 2026")

# Higgsfield API (pay as you go), $ per output second.
HF_API = {"480p": 0.1177, "720p": 0.2647, "1080p": 0.6518}
HF_API_QUOTE = "Standard self-serve rates in USD per video second: 480p: $0.1177; 720p: $0.2647; 1080p: $0.6518, 4K: $1.1052."

# Higgsfield's own launch figure (Nov 23, 2026).
HF_LAUNCH_QUOTE = "$60–$100 per finished minute"
HF_LAUNCH_LOW, HF_LAUNCH_HIGH = 60, 100

# One creator's real Short Drama episode (James Pelton, Nov 23, 2026).
PELTON_STEPS = [
    ("Script analysis", 20),
    ("Cast", 24),
    ("Plan episode one", 76),
    ("One scene fix after the 480p draft", 93),
]
PELTON_TOTAL = 769
PELTON_QUOTE = "the whole episode used 769 credits, drafts included"
PELTON_720_CLIPS = 476
PELTON_720_QUOTE = "Making the clips was quoted at 476 credits"

# -------------------------------------------------------------- Competitors
# Cheapest annual tier that includes Seedance 2.5, $ per credit from the
# yearly bill. Credits per second from each seller's own pricing table.
TOPVIEW_PRICING = "https://www.topview.ai/pricing"
TOPVIEW_DRAMA = "https://www.topview.ai/drama-studio"
INVIDEO_PRICING = "https://invideo.io/make/ai-microdrama/"
OPENART_PRICING = "https://openart.ai/pricing"
OPENART_DRAMA = "https://openart.ai/features/ai-drama-generator/"
PICSART_DRAMA = "https://picsart.com/ai-microdrama-generator/"

# Topview Ultra's $50/mo (list $150) and its 20%-off Seedance 2.5 credits show no end date, so they are
# kept in data/typed_sales.json (topview-ultra-annual); the list figures return on their own once an end
# is recorded and passes.
_TOPVIEW = typed_sales.figures("topview-ultra-annual")

COMPETITORS = [
    {
        "seller": "Topview Ultra (annual)",
        "tool": "Drama Studio",
        "drama_url": TOPVIEW_DRAMA,
        "url": TOPVIEW_PRICING,
        "year_usd": _TOPVIEW["year_usd"],
        "credits_month": 500,
        "cps": {res: c / 4 for res, c in _TOPVIEW["credits_4s"].items()},
        "approx": False,
        "quote": typed_sales.get("topview-ultra-annual")["quote"],
    },
    {
        "seller": "invideo Max or Plus (annual)",
        "tool": "AI Microdrama agent",
        "drama_url": INVIDEO_PRICING,
        "url": INVIDEO_PRICING,
        "year_usd": 288.0,
        "credits_month": 2000,
        "cps": {"480p": 24.5 / 5, "720p": 56 / 5, "1080p": 96 / 5},
        "approx": True,
        "quote": ("Plus: 2,000 credits/mo · $24 per seat/mo, billed annually · $288 billed annually; "
                  "Max: 5,000 credits/mo · $60 per seat/mo · $720 billed annually; "
                  "Seedance 2.5 720p ~56 credits/5s · Seedance 2.5 1080p ~96 credits/5s · Seedance 2.5 Draft ~24.5 credits/5s"),
        "note": "invideo's 480p figure is its Seedance 2.5 Draft rate. Plus and Max both work out to $0.012 a credit.",
    },
]

OPENART = {
    "seller": "OpenArt Director",
    "url": OPENART_PRICING,
    "drama_url": OPENART_DRAMA,
    # (plan, $/mo annual, $/mo monthly, minutes of Director per month)
    "plans": [("Starter", 13, 14, 2), ("Plus", 27, 34, 6), ("Pro", 44, 56, 12), ("Wonder", 175, 240, 50)],
    "quote": ("Director ~2 minutes per month · ~6 minutes per month · ~12 minutes per month · ~50 minutes per month; "
              "Starter $13/mo · Plus $27/mo · Pro $44/mo · Wonder $175/mo billed annually"),
}

RES = ["480p", "720p", "1080p"]
TRIES = [1, 2, 3, 5]


def checked_label():
    return timefmt.day_label(CHECKED)


def plan(g, pid):
    return g["plans"][pid]


def per_credit(p):
    return p["usd_month"] / p["credits_month"]


def plan_label(p):
    import music_video_guide
    return music_video_guide.plan_label(p)


def hf_credits(res, seconds=EPISODE_S):
    return HF_CPS[res] * seconds


def credits_usd(g, credits, pid=HF_MAIN):
    """Exact dollars for a credit count on a catalog plan (Decimal math, so half-cents round as written)."""
    p = plan(g, pid)
    return float(Decimal(str(credits)) * Decimal(str(p["usd_month"])) / Decimal(str(p["credits_month"])))


def hf_pass(g, res, pid=HF_MAIN, n=1):
    return credits_usd(g, hf_credits(res) * n, pid)


def api_pass(res, n=1):
    return float(Decimal(str(HF_API[res])) * EPISODE_S * n)


def usd_ep(rate, n=1):
    return float(Decimal(str(rate)) * EPISODE_S * n)


def sd25_sellers(g):
    """Every other Seedance 2.5 seller (fal, Replicate, Runway, Atlas Cloud, Magnific, Krea...), $/s per resolution.

    Shared with the music video guide: catalog rows plus its live overrides, so both pages list the same rates.
    """
    import music_video_guide
    return music_video_guide.sd25_sellers(g)


def kling4_sellers():
    import music_video_guide
    return music_video_guide.kling4_sellers()


def sale_note(g, pid=HF_MAIN):
    import music_video_guide
    return music_video_guide.sale_note(plan(g, pid))


def page_date(g):
    return max([CHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS])


def comp_per_credit(c):
    return c["year_usd"] / (c["credits_month"] * 12)


def comp_pass(c, res):
    return c["cps"][res] * EPISODE_S * comp_per_credit(c)


def openart_per_min(plan_row, annual=True):
    _, a, m, minutes = plan_row
    return (a if annual else m) / minutes


def launch_passes(g):
    """Higgsfield's own $/finished-minute figure, as full 1080p passes on the main plan."""
    cost = hf_pass(g, "1080p")
    return HF_LAUNCH_LOW / cost, HF_LAUNCH_HIGH / cost


def ranked_passes(g, res):
    """[(seller, $)] for one 60 s Seedance 2.5 pass at res, cheapest first: Higgsfield plan and API, drama tools, every API seller."""
    rows = [(f"Higgsfield {plan_label(plan(g, HF_MAIN))}", hf_pass(g, res)), ("Higgsfield API", api_pass(res))]
    rows += [(c["seller"], comp_pass(c, res)) for c in COMPETITORS]
    rows += [(s["seller"], usd_ep(s["rates"][res])) for s in sd25_sellers(g) if s["rates"].get(res)]
    return sorted(rows, key=lambda r: r[1])


def cheapest_pass(g, res):
    """(seller, $) cheapest 60 s Seedance 2.5 pass at res: Higgsfield plan and API, drama tools, and every API seller."""
    return ranked_passes(g, res)[0]


def hf_plan_cheapest(g, res="720p"):
    """True when the Higgsfield plan pass (HF_MAIN) is the cheapest pass at res, for example during a sale."""
    return cheapest_pass(g, res)[0] == f"Higgsfield {plan_label(plan(g, HF_MAIN))}"


def hf_spend(g, res, pid=HF_MAIN, n=1):
    """The least you actually pay a Higgsfield plan for n passes (whole credit cycles, annual plans a year at a time)."""
    return plan_spend.min_spend(plan(g, pid), hf_credits(res) * n)


def hf_cheapest_spend(g, res, n=1):
    """(plan, least you pay) for the Higgsfield plan that costs least for n passes."""
    return plan_spend.cheapest([plan(g, pid) for pid in HF_PLAN_IDS], hf_credits(res) * n)


def comp_spend(c, res, n=1):
    """Least you pay a drama tool's annual plan for n passes: its plans bill a year at a time."""
    return plan_spend.spend(c["cps"][res] * EPISODE_S * n, Decimal(str(c["year_usd"])) / 12, c["credits_month"], annual=True)


def ranked_spend(g, res, n=1):
    """[(seller, least you pay)] for n 60 s Seedance 2.5 passes at res, cheapest first.

    Unlike ranked_passes (credit value), a plan counts as whole billing periods: Higgsfield's cheapest plan for
    the job, the drama tools' annual plans, and the plan sellers' (Krea, Magnific) plan bills.
    """
    hp, hs = hf_cheapest_spend(g, res, n)
    rows = [(f"Higgsfield {plan_label(hp)}", hs), ("Higgsfield API", api_pass(res, n))]
    rows += [(c["seller"], comp_spend(c, res, n)) for c in COMPETITORS]
    for sl in sd25_sellers(g):
        rate = sl["rates"].get(res)
        if not rate:
            continue
        p = g["plans"].get(sl.get("pid")) if sl.get("pid") else None
        if p:
            credits = Decimal(str(usd_ep(rate, n))) * Decimal(str(p["credits_month"])) / Decimal(str(p["usd_month"]))
            rows.append((sl["seller"], plan_spend.min_spend(p, float(credits))))
        else:
            rows.append((sl["seller"].replace(" (pay as you go)", ""), usd_ep(rate, n)))
    return sorted(rows, key=lambda r: r[1])


def blurb(g):
    cm = g["cost_money"]
    return (
        f"One 720p Seedance 2.5 pass of a 60-second episode uses {cm(hf_pass(g, '720p'))} of Higgsfield "
        f"{plan_label(plan(g, HF_MAIN))} credits, but plans bill whole months or years: the least you pay is "
        f"{cm(hf_cheapest_spend(g, '720p')[1])}, on {plan_label(hf_cheapest_spend(g, '720p')[0])}. "
        f"Higgsfield's API charges {cm(api_pass('720p'))} with no plan."
    )


def description(g):
    cm = g["cost_money"]
    options = [
        f"A 1-minute AI short drama episode costs at least {cm(hf_cheapest_spend(g, '720p')[1])} on a Higgsfield plan or "
        f"{cm(api_pass('720p'))} on its API at 720p. Drama tools compared, checked {checked_label()}.",
        f"A 1-minute AI short drama episode costs at least {cm(hf_cheapest_spend(g, '720p')[1])} on a Higgsfield plan or "
        f"{cm(api_pass('720p'))} on its API at 720p. Topview, invideo, fal and more compared.",
        "What an AI short drama episode costs per try on Higgsfield, its API, Topview, invideo, fal and others, and how many tries to expect.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root, rate_money, cost_money, outbound = g["e"], g["root"], g["rate_money"], g["cost_money"], g["outbound"]
    g["SITEMAP_LASTMOD"][PATH] = page_date(g)

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def usd4(v):
        return f"${v:.4f}"

    def details(text, url, label, when=CHECKED, prefix="Page lists"):
        return (f'<details class="src"><summary>source</summary><div class="math">'
                f'{e(prefix)}: {e(text)} {src(url, label)} · {e(when)}</div></details>')

    main = plan(g, HF_MAIN)
    main_pc = per_credit(main)
    main_name = plan_label(main)
    sale = sale_note(g)
    hf_cta = src(HF_SHORT_DRAMA, "Open Higgsfield Short Drama")
    hf_plans_link = src(HF_PRICING, "Higgsfield pricing")
    lo, hi = launch_passes(g)
    cheap720 = cheapest_pass(g, "720p")
    cheap1080 = cheapest_pass(g, "1080p")
    hf_first = hf_plan_cheapest(g, "720p")
    next720 = ranked_passes(g, "720p")[1]
    hf_first_bullet = (f"<b>Higgsfield {e(main_name)} has the lowest credit value per 720p pass{' at its current sale price' if plan(g, HF_MAIN).get('sale') else ''}.</b> "
                       f"The next is {e(next720[0])} at {cost_money(next720[1])}"
                       if hf_first else
                       f"<b>Higgsfield does not have the lowest credit value per pass.</b> {e(cheap720[0])} is {cost_money(cheap720[1])} at 720p")

    # 1. Subscription first: credits and dollars per 60 s pass, every plan.
    plan_rows = ""
    for pid in HF_PLAN_IDS:
        p = plan(g, pid)
        pc = per_credit(p)
        cells = "".join(f'<td class="num">{cost_money(hf_pass(g, res, pid))}</td>' for res in RES)
        passes = p["credits_month"] / hf_credits("720p")
        quote = f"{p['plan']} ${p['usd_month']:,}/mo · {p['credits_month']:,} credits/mo ({p.get('billing', '')})"
        plan_rows += (
            f"<tr><td>{e(plan_label(p))}</td><td>{e(p.get('billing', ''))}</td><td class=\"num\">{cost_money(p['usd_month'])}/mo</td>"
            f"<td class=\"num\">{p['credits_month']:,}</td><td class=\"num\">{rate_money(pc)}</td>{cells}"
            f"<td class=\"num\">{passes:.1f}</td>"
            f"<td class=\"num\">{cost_money(hf_spend(g, '720p', pid))}<br><span class=\"small\">{e(plan_spend.bill_phrase(p, cost_money))}</span></td>"
            f"<td>{details(quote, p.get('source_url') or HF_PRICING, 'Higgsfield pricing', p.get('checked') or CHECKED, 'Price catalog row')}</td></tr>"
        )
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Plan</th><th>Billing</th><th>Price</th>'
        "<th>Credits / month</th><th>$ / credit</th><th>Credit value, 60 s at 480p</th><th>Credit value, 60 s at 720p</th><th>Credit value, 60 s at 1080p</th>"
        f"<th>720p episodes / month (1 try)</th><th>Least you pay, one 720p episode</th><th>Source</th></tr></thead><tbody>{plan_rows}</tbody></table></div>"
    )

    credit_rows = "".join(
        f"<tr><td>{e(r)}</td><td class=\"num\">{HF_CPS[r]}</td><td class=\"num\">{hf_credits(r):,}</td></tr>" for r in RES
    )
    credit_table = (
        '<div class="tblwrap fit"><table id="hf-credit-table"><thead><tr><th>Resolution</th><th>Credits / second</th>'
        f"<th>Credits for 60 s</th></tr></thead><tbody>{credit_rows}</tbody></table></div>"
        f'<p class="small">Higgsfield\'s cost estimator quoted: {e(HF_CPS_QUOTE)}. Read {e(CHECKED_AT)}.</p>'
    )

    # 2. Tries.
    try_rows = ""
    for n in TRIES:
        try_rows += (
            f"<tr><td class=\"num\">{n}</td>"
            f"<td class=\"num\">{hf_credits('720p') * n:,}</td><td class=\"num\">{cost_money(hf_pass(g, '720p', n=n))}</td>"
            f"<td class=\"num\">{hf_credits('1080p') * n:,}</td><td class=\"num\">{cost_money(hf_pass(g, '1080p', n=n))}</td>"
            f"<td class=\"num\">{cost_money(hf_cheapest_spend(g, '720p', n)[1])}<br><span class=\"small\">{e(plan_label(hf_cheapest_spend(g, '720p', n)[0]))}</span></td></tr>"
        )
    try_table = (
        '<div class="tblwrap fit"><table id="tries-table"><thead><tr><th>Full passes</th><th>Credits at 720p</th>'
        "<th>Credit value at 720p</th><th>Credits at 1080p</th><th>Credit value at 1080p</th><th>Least you pay, 720p</th></tr></thead>"
        f"<tbody>{try_rows}</tbody></table></div>"
    )
    draft_credits = {n: hf_credits("480p") * n for n in (2, 3, 4)}

    # 3. API.
    api_rows = ""
    for r in RES:
        api_rows += (
            f"<tr><td>{e(r)}</td><td class=\"num\">{usd4(HF_API[r])}</td><td class=\"num\">{cost_money(api_pass(r))}</td>"
            f"<td class=\"num\">{cost_money(hf_pass(g, r))}</td><td class=\"num\">{api_pass(r) / hf_pass(g, r):.1f}×</td>"
            f"<td class=\"num\">{cost_money(hf_cheapest_spend(g, r)[1])}<br><span class=\"small\">{e(plan_label(hf_cheapest_spend(g, r)[0]))}</span></td></tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table id="api-table"><thead><tr><th>Resolution</th><th>Higgsfield API $/s</th>'
        f"<th>API, 60 s</th><th>{e(main_name)}, credit value, 60 s</th><th>API vs credit value</th><th>Least you pay a plan, 60 s</th></tr></thead>"
        f"<tbody>{api_rows}</tbody></table></div>"
        f'<p class="small">API page lists: {e(HF_API_QUOTE)} ({src(HF_API_SD25, "Higgsfield API, Seedance 2.5")}, read {e(CHECKED_AT)}).</p>'
    )
    api_3 = api_pass("720p", n=3)
    api_draft = float(Decimal(str(api_pass("480p", n=3))) + Decimal(str(api_pass("1080p"))))

    # 4. Competitors.
    comp_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_SHORT_DRAMA)} {e(main_name)}</td><td>Short Drama Studio</td>"
        f'<td class="num">{rate_money(main_pc)}</td>'
        + "".join(f'<td class="num">{cost_money(hf_pass(g, r))}</td>' for r in RES)
        + f'<td class="num">{cost_money(hf_spend(g, "720p"))}<br><span class="small">{e(plan_spend.bill_phrase(main, cost_money))}</span></td>'
        + f"<td>{details(HF_CPS_QUOTE, HF_PRICING, 'Higgsfield pricing', prefix='Higgsfield estimator')}</td></tr>"
    )
    for c in COMPETITORS:
        pre = "~" if c["approx"] else ""
        comp_rows += (
            f"<tr><td>{src(c['url'], c['seller'])}</td><td>{src(c['drama_url'], c['tool'])}</td>"
            f'<td class="num">{rate_money(comp_per_credit(c))}</td>'
            + "".join(f'<td class="num">{pre}{cost_money(comp_pass(c, r))}</td>' for r in RES)
            + f'<td class="num">{pre}{cost_money(comp_spend(c, "720p"))}<br><span class="small">billed {cost_money(c["year_usd"])} a year</span></td>'
            + f"<td>{details(c['quote'] + (' ' + c['note'] if c.get('note') else ''), c['url'], c['seller'] + ' pricing')}</td></tr>"
        )
    oa_lo = min(openart_per_min(p) for p in OPENART["plans"])
    oa_hi = max(openart_per_min(p) for p in OPENART["plans"])
    # Least you pay OpenArt for one minute of Director: its smallest plan, a month on monthly billing.
    oa_small = min(OPENART["plans"], key=lambda p: p[2])
    oa_least, oa_least_plan = oa_small[2], f"{oa_small[0]}, monthly"
    comp_rows += (
        f"<tr><td>{src(OPENART['url'], OPENART['seller'])}</td><td>{src(OPENART['drama_url'], 'AI Drama Generator')}</td>"
        f'<td class="num">not stated</td><td colspan="3">~{cost_money(oa_lo)} to ~{cost_money(oa_hi)} per Director minute; resolution and model not stated</td>'
        f'<td class="num">{cost_money(oa_least)}<br><span class="small">{e(oa_least_plan)}</span></td>'
        f"<td>{details(OPENART['quote'], OPENART['url'], 'OpenArt pricing')}</td></tr>"
        f"<tr><td>{src(PICSART_DRAMA, 'Picsart')}</td><td>AI Microdrama agent</td>"
        '<td class="num">not stated</td><td colspan="3">not published per episode (not verified)</td><td class="num">not published</td><td></td></tr>'
    )
    comp_table = (
        '<div class="tblwrap fit"><table id="drama-tools-table"><thead><tr><th>Seller and plan</th><th>Drama tool</th>'
        "<th>$ / credit</th><th>Credit value, 60 s at 480p</th><th>Credit value, 60 s at 720p</th><th>Credit value, 60 s at 1080p</th>"
        "<th>Least you pay, one 720p episode</th><th>Source</th></tr></thead>"
        f"<tbody>{comp_rows}</tbody></table></div>"
    )

    # 5. Every other seller of the same footage: one 60 s pass.
    K4_CPS, K4_CPS_QUOTE = _k4()
    def ep_cell(rate, approx=False):
        if rate is None:
            return '<td class="num">not listed</td>'
        return f'<td class="num">{"~" if approx else ""}{cost_money(usd_ep(rate))}<br><span class="small">{rate_money(rate)}/s</span></td>'

    def plan_bill(p):
        return f'<br><span class="small">credit value; plan {e(plan_spend.bill_phrase(p, cost_money))}</span>'

    sd_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        + "".join(f'<td class="num">{cost_money(hf_pass(g, res))}</td>' for res in RES)
        + f"<td>{e(CHECKED)}</td></tr>"
        f"<tr><td>{g['plat_link']('Higgsfield API', HF_API_SD25)} (pay as you go)</td>"
        + "".join(ep_cell(HF_API[res]) for res in RES)
        + f"<td>{e(CHECKED)}</td></tr>"
    )
    sellers = sd25_sellers(g)
    for sl in sellers:
        quote = sl.get("quote")
        srcbit = details(quote, sl["url"], "source") if quote else src(sl["url"], "source")
        bill = plan_bill(g["plans"][sl["pid"]]) if sl.get("pid") in g["plans"] else ""
        sd_rows += (f"<tr><td>{e(sl['seller'])} {srcbit}{bill}</td>" + "".join(ep_cell(sl["rates"].get(res), sl["approx"]) for res in RES)
                    + f"<td>{e(sl['checked'])}</td></tr>")
    sd_table = (
        '<div class="tblwrap fit"><table id="seedance-sellers-table"><thead><tr><th>Seller and plan</th>'
        "<th>480p, 60 s</th><th>720p, 60 s</th><th>1080p, 60 s</th><th>Checked</th></tr></thead>"
        f"<tbody>{sd_rows}</tbody></table></div>"
    )
    k4_data, k4_checked_at = kling4_sellers()
    k4_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        + "".join(f'<td class="num">{cost_money(credits_usd(g, K4_CPS[res] * EPISODE_S))}</td>' for res in ("720p", "1080p"))
        + f"<td>{details(K4_CPS_QUOTE, HF_PRICING, 'Higgsfield pricing', prefix='Higgsfield estimator')}</td></tr>"
    )
    for sl in k4_data:
        k4_rows += (f"<tr><td>{src(sl['url'], sl['seller'])}</td>" + ep_cell(sl["rates"]["720p"]) + ep_cell(sl["rates"]["1080p"])
                    + f"<td>{details(sl['quote'], sl['url'], sl['seller'], k4_checked_at)}</td></tr>")
    k4_table = (
        '<div class="tblwrap fit"><table id="kling4-sellers-table"><thead><tr><th>Seller</th>'
        "<th>720p, 60 s</th><th>1080p, 60 s</th><th>Source</th></tr></thead>"
        f"<tbody>{k4_rows}</tbody></table></div>"
    )
    k4_1080 = [sl for sl in k4_data if sl["rates"]["1080p"] is not None]
    k4_cheap = min(k4_1080, key=lambda sl: sl["rates"]["1080p"])
    api_only = [(sl["seller"].replace(" (pay as you go)", ""), usd_ep(sl["rates"]["720p"])) for sl in sellers
                if sl["rates"].get("720p") and not sl.get("pid")]
    api_cheap = min(api_only + [("Higgsfield API", api_pass("720p"))], key=lambda x: x[1])
    fal_sd = next((sl for sl in sellers if sl["seller"].startswith("fal")), None)
    a_sellers = (
        "Yes. Seedance 2.5 is also sold by fal, Replicate, Runway and Atlas Cloud, which bill per second, and by the subscription "
        "apps Magnific and Krea. Kling 4.0 is sold by Kling's own API, fal, Runway, WaveSpeed, Kie.ai, Krea, Segmind and Runware. "
        "None of them is a drama studio: you write the shots, keep faces consistent and cut the "
        f"episode yourself. For a 60-second Seedance 2.5 pass at 720p, the cheapest seller that needs no plan is {api_cheap[0]} at "
        f"{cost_money(api_cheap[1])}"
        + (f", and fal is about {cost_money(usd_ep(fal_sd['rates']['720p']))}" if fal_sd and fal_sd["rates"].get("720p") else "")
        + f", against {cost_money(hf_pass(g, '720p'))} of Higgsfield {main_name} credits (the plan bills "
        f"{cost_money(plan_spend.first_bill(main))} up front). For Kling 4.0 at 1080p, the cheapest "
        f"pay-as-you-go seller is {k4_cheap['seller']} at {cost_money(usd_ep(k4_cheap['rates']['1080p']))} a pass, and Higgsfield "
        f"{main_name} is {cost_money(credits_usd(g, K4_CPS['1080p'] * EPISODE_S))} of credits. "
        "Plan figures are credit values that assume you use every credit; pay-as-you-go figures are what you pay."
    )
    drama_rows = [(f"Higgsfield {main_name}", hf_pass(g, "1080p"))] + [(c["seller"], comp_pass(c, "1080p")) for c in COMPETITORS]
    drama1080 = min(drama_rows, key=lambda x: x[1])

    cheap1, cheap1_usd = hf_cheapest_spend(g, "720p")
    cheap5, cheap5_usd = hf_cheapest_spend(g, "720p", n=5)
    real720 = ranked_spend(g, "720p")
    lead = (
        f"On a Higgsfield subscription, one pass of a 60-second episode with Seedance 2.5 uses {hf_credits('480p')} credits at 480p, "
        f"{hf_credits('720p')} at 720p and {hf_credits('1080p')} at 1080p. Subscription credits do not roll over and annual plans bill "
        f"the year up front, so the least you pay for one 720p pass is {cost_money(cheap1_usd)}, a month of {plan_label(cheap1)}"
        + ("" if plan_spend.cycles(hf_credits('720p'), cheap1['credits_month']) == 1 else
           f" ({plan_spend.cycles(hf_credits('720p'), cheap1['credits_month'])} months)")
        + f". On {main_name} you pay {cost_money(hf_spend(g, '720p'))}{' up front' if plan_spend.is_annual(main) else ''}, which covers up to "
        f"{plan_spend.covered(main, hf_credits('720p'))} such passes; used in full, a pass is {cost_money(hf_pass(g, '720p'))} of its credits "
        f"({cost_money(hf_pass(g, '480p'))} at 480p, {cost_money(hf_pass(g, '1080p'))} at 1080p). "
        f"Few episodes come out right on the first pass. Expect 2 to 5 passes: at least {cost_money(cheap5_usd)} for 5 at 720p, on "
        f"{plan_label(cheap5)}. Higgsfield's pay-as-you-go API charges {cost_money(api_pass('720p'))} for the same 720p pass, with no plan. "
        f"Counting what you pay rather than credit value, the cheapest single 720p pass we found is {real720[0][0]} at {cost_money(real720[0][1])}."
    )

    a1 = (
        f"At least {cost_money(cheap1_usd)} on a Higgsfield plan for one 720p pass, on {plan_label(cheap1)}, or {cost_money(api_pass('720p'))} "
        f"on Higgsfield's pay-as-you-go API ({cost_money(api_pass('1080p'))} at 1080p). Plan credits do not roll over and annual plans bill the "
        f"year up front, so on {main_name} you pay {cost_money(hf_spend(g, '720p'))} for up to {plan_spend.covered(main, hf_credits('720p'))} passes. "
        f"Used in full, a pass is {cost_money(hf_pass(g, '720p'))} of {main_name} credits at 720p and {cost_money(hf_pass(g, '1080p'))} at 1080p; "
        f"2 to 5 passes at 720p are {cost_money(hf_pass(g, '720p', n=2))} to {cost_money(hf_pass(g, '720p', n=5))} of credits, and the least "
        f"you pay for 5 is {cost_money(cheap5_usd)}, on {plan_label(cheap5)}."
    )
    a_tries = (
        "There is no published average, so treat this as a range. One pass is the best case and rarely the real one. "
        "Plan on at least two for a 1-minute episode, and a scene that fights you can push it to five. "
        f"Higgsfield's own launch post gives a cost of {HF_LAUNCH_QUOTE}. On {main_name}, "
        f"that money buys about {lo:.1f} to {hi:.1f} full passes at 1080p. One creator's 1-minute Short Drama episode "
        f"(script analysis {PELTON_STEPS[0][1]} credits, cast {PELTON_STEPS[1][1]}, planning {PELTON_STEPS[2][1]}, a 480p draft, "
        f"one scene fix at {PELTON_STEPS[3][1]} and a final upscale) used {PELTON_TOTAL} credits in all."
    )
    a_studio = (
        "Higgsfield Short Drama Studio turns a script into a series: it analyses the script, builds a cast with the same faces in every "
        "episode, plans each episode into clips and generates them. Face options are free, every other step shows its credit cost on the "
        "button before you spend, and a Usage counter shows what the project has used. Quality is 480p draft, 720p or 1080p, and an episode "
        "made through Higgsfield MCP runs up to 180 seconds. Higgsfield does not publish a fixed price per episode."
    )
    a_api = (
        f"Per credit used, yes. Higgsfield's API bills Seedance 2.5 per second with no plan: {usd4(HF_API['480p'])} at 480p, "
        f"{usd4(HF_API['720p'])} at 720p and {usd4(HF_API['1080p'])} at 1080p. A 60-second 720p pass is "
        f"{cost_money(api_pass('720p'))}, {api_pass('720p') / hf_pass(g, '720p'):.1f}× the {main_name} credit value. "
        + (f"For a single pass that is less than the least you pay for a plan, {cost_money(cheap1_usd)} on {plan_label(cheap1)}; "
           "the plan wins once you use most of its credits. " if api_pass('720p') < cheap1_usd else
           f"The least you pay for a plan is {cost_money(cheap1_usd)}, on {plan_label(cheap1)}, and its credits cover more than one pass. ")
        + 
        "The API makes sense for automation, not for one person making a series by hand."
    )
    a_comp = (
        f"Yes. Topview has Drama Studio, invideo has an AI Microdrama agent, OpenArt has an AI Drama Generator built on Director, "
        f"and Picsart has an AI Microdrama agent. Per 60-second pass with Seedance 2.5, Topview Ultra (annual) is "
        f"{cost_money(comp_pass(COMPETITORS[0], '720p'))} of credits at 720p and invideo (annual) about {cost_money(comp_pass(COMPETITORS[1], '720p'))}, "
        f"against {cost_money(hf_pass(g, '720p'))} of Higgsfield {main_name} credits. At 1080p the lowest credit value is {drama1080[0]} at about "
        f"{cost_money(drama1080[1])}. Those are credit values: Topview Ultra bills {cost_money(COMPETITORS[0]['year_usd'])} a year and invideo "
        f"{cost_money(COMPETITORS[1]['year_usd'])} a year up front, so the least you pay for one episode is that bill, against "
        f"{cost_money(cheap1_usd)} on Higgsfield {plan_label(cheap1)}. "
        "OpenArt sells Director by the minute without stating the model or resolution, and Picsart publishes no per-episode price."
    )
    a_unlim = deal_copy.hf_draft_unlimited_ended_sentence("the regular video generator and Short Drama Studio") if not deal_copy.hf_draft_unlimited_live(g) else (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield website, "
        "one generation at a time. That makes extra 480p tries free in Higgsfield's regular video generator. Higgsfield does not say whether "
        "Short Drama Studio's 480p drafts count as unlimited, so this page does not price them at $0 (not verified)."
    )
    a_how = (
        f"An episode is {EPISODE_S} seconds of finished vertical video, and a pass is generating all of it once with Seedance 2.5. "
        "A plan's cost per credit is its monthly price ÷ its monthly credits, so a credit value assumes you use every credit you pay for. "
        "What you actually pay is whole credit cycles: subscription credits do not roll over, and annual plans bill 12 months at a time, "
        "so the least you pay is the plan price × the months of credits a job needs, rounded up to a year on annual billing. "
        "Extra credit packs are not counted: Higgsfield's pricing page lists none with a price. "
        "Higgsfield plan prices come from our price catalog, checked against Higgsfield's pricing page. "
        "Script analysis, casting and planning cost extra on Higgsfield and are not in the per-pass figures. Competitor figures use each "
        "seller's own credits per second for Seedance 2.5 on its pricing page; their drama tools publish no separate episode price. "
        "API seller rates are each seller's per-second price × 60, from our daily price check. "
        f"Pages were read {CHECKED_AT}. The full method is on the about page."
    )

    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI short drama episode take?", a_tries),
        ("What is Higgsfield Short Drama Studio?", a_studio),
        ("Does the Higgsfield API cost more than a subscription?", a_api),
        ("Do other tools have a short drama studio?", a_comp),
        ("Where else can I generate the same footage?", a_sellers),
        ("Does unlimited Seedance 2.5 Draft make tries free?", a_unlim),
        ("How do we calculate this?", a_how),
    ]

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>One 720p pass of a 1-minute episode costs at least {cost_money(cheap1_usd)} on a Higgsfield plan</b> ({e(plan_label(cheap1))}) or {cost_money(api_pass('720p'))} on its API. It uses {hf_credits('720p')} credits, worth {cost_money(hf_pass(g, '720p'))} on {e(main_name)}, but credits do not roll over and {e(main_name)} is {e(plan_spend.bill_phrase(main, cost_money))}.</li>
<li><b>Expect 2 to 5 passes.</b> Five 720p passes cost at least {cost_money(cheap5_usd)} on {e(plan_label(cheap5))}; their credits are worth {cost_money(hf_pass(g, '720p', n=5))} on {e(main_name)}. Draft at 480p ({hf_credits('480p')} credits a pass) and go to 1080p once.</li>
<li><b>The API costs more per pass but needs no plan.</b> {cost_money(api_pass('720p'))} for the same 720p pass, {api_pass('720p') / hf_pass(g, '720p'):.1f}× the {e(main_name)} credit value.</li>
<li>{hf_first_bullet}; fal, Replicate, Runway, Atlas Cloud, Magnific and Krea (Seedance 2.5), and Kling's API, WaveSpeed, Kie.ai and Segmind (Kling 4.0) are compared below. Higgsfield's case is the Short Drama Studio workflow{' and unlimited 480p Seedance 2.5 Draft on annual plans' if deal_copy.hf_draft_unlimited_live(g) else ''}.</li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Try it.</b> {hf_cta}, upload a script and check the cost on each button before you spend.</li>
<li><b>Pick a plan.</b> Current plans are on {hf_plans_link}. Ultra on annual billing has the lowest cost per credit, but it bills a year up front; for one episode, a month of a monthly plan or the API costs less.</li>
<li><b>Skip Starter for this.</b> Higgsfield's Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>Compare Seedance 2.5 sellers.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> lists every per-second price we track.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seller pages checked {e(CHECKED_AT)}. Higgsfield plan prices follow our price catalog. {e(sale)} Check {hf_plans_link} before you buy. Affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/cheapest-seedance-2-5/")}">cheapest Seedance 2.5</a> · <a href="{root("/guides/seedance-2-5-unlimited/")}">unlimited Seedance 2.5</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Higgsfield subscription: cost per 60-second pass</h2>
<p>Seedance 2.5 bills the same credits per second whether audio is on or off, and the price grows in a straight line with length.</p>
{credit_table}
<p>Each plan's cost per credit, the credit value of one 60-second pass, how many 720p passes the monthly credits cover, and the least you pay for one 720p episode. Credits do not roll over, and annual plans are billed 12 months at a time.</p>
{plan_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)} <span class="small">Sources: {src(HF_LAUNCH, "Higgsfield launch post")}, quote “{e(HF_LAUNCH_QUOTE)}”; {src(PELTON, "James Pelton")}, quote “{e(PELTON_QUOTE)}”.</span></p>
<p>Full passes valued at Higgsfield {e(main_name)}'s {rate_money(main_pc)} a credit, and the least you pay on the Higgsfield plan that costs least for them:</p>
{try_table}
<p>A cheaper way to spend the tries: draft at 480p and finish once. Three 480p drafts are {draft_credits[3]:,} credits, so three drafts plus one 1080p pass is {draft_credits[3] + hf_credits('1080p'):,} credits ({cost_money(credits_usd(g, draft_credits[3] + hf_credits('1080p')))} of credits), against {hf_credits('1080p') * 3:,} credits for three 1080p passes. Fix one scene at a time when you can: regenerating a 10-second clip at 720p is {HF_CPS['720p'] * 10} credits, not {hf_credits('720p')}.</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_studio)} {hf_cta}.</p>
<p class="small">Sources: {src(HF_SD_BLOG, "Short Drama Studio walkthrough")} (Nov 15, 2026), {src(HF_SD_HOWTO, "how to make an AI short drama series")} (Nov 17, 2026). One creator's 720p episode had its clips “quoted at {PELTON_720_CLIPS} credits” before anything was charged ({src(PELTON, "James Pelton")}); at {HF_CPS['720p']} credits a second that is {PELTON_720_CLIPS // HF_CPS['720p']} seconds of clips, our arithmetic.</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_api)}</p>
{api_table}
<p>With 3 passes at 720p, the API is {cost_money(api_3)} an episode. Three 480p drafts plus one 1080p pass on the API is {cost_money(api_draft)}.</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_comp)}</p>
<p>One 60-second pass with Seedance 2.5, on each seller's cheapest annual tier that includes it, as credit value and as the least you pay for one episode. “~” marks figures the seller labels approximate.</p>
{comp_table}
<p class="small">Topview and invideo publish credits per second for Seedance 2.5, but not which model their drama tools use for each clip. OpenArt figures are its own “~” minutes of Director per month.</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_sellers)}</p>
<h3>Seedance 2.5: one 60-second pass on every seller we track</h3>
<p>Each cell is the per-second rate × 60. “~” marks rates the seller labels approximate or that we convert from credits. Plan rows are credit values that assume you use every credit; the plan's bill is under its name. Rows that need an input video are left out. The Checked column is that seller's last check.</p>
{sd_table}
<h3>Kling 4.0: one 60-second pass, no input video</h3>
{k4_table}
<p class="small">Kling 4.0 rates are from our <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> seller list, read {e(k4_checked_at)}. Re-read live for this page: {e(RECHECKED)}.</p>

<h2>{e(faqs[6][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>What this page does not cover</h2>
<p>Picture quality, voice and music. Script analysis, casting and planning add credits on Higgsfield (one creator's came to {sum(v for _, v in PELTON_STEPS[:3])} credits for one episode). Monthly billing costs more per credit: Higgsfield {e(plan_label(plan(g, 'hf-ultra-monthly')))} is {rate_money(per_credit(plan(g, 'hf-ultra-monthly')))} a credit, so a 720p pass is {cost_money(hf_pass(g, '720p', 'hf-ultra-monthly'))} of credits, but you can stop after one month: {cost_money(hf_spend(g, '720p', 'hf-ultra-monthly'))}.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
