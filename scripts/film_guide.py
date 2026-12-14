"""Guide: AI movie generator cost, short films and features priced.

Imported by scripts/build_site.py. Prices film-length runtimes, not clips: a
5-minute short, a 20-minute short and a 90-minute feature. Higgsfield's
subscription first, then how many months of plan credits a feature takes, then
the number of passes a film can take, then the same footage on Higgsfield's
pay-as-you-go API and on every other seller we track.

Nothing here is typed in twice. Higgsfield plan prices and credits come from
data/prices.json (plans hf-*), so a sale price switches back to the regular
price when the daily check sees it end. Credits per second, Higgsfield API
rates and the Seedance 2.5 / Kling 4.0 seller lists come from the music video
guide (music_video_guide), which quotes Higgsfield's own cost estimator and
the catalog rows. Unlike the short drama guide (one 60-second vertical
episode), the unit here is a finished film, priced per finished minute.

A "pass" is generating every second of the film once. Passes are a planning
range, not a measured rate. The page makes no claim about output quality.
"""
import math
from decimal import Decimal

import deal_copy
import plan_spend
import music_video_guide as mv
import timefmt

PATH = "/guides/ai-movie-generator-cost/"
LABEL = "AI film cost"
PHRASE = "AI movie generator cost: short films and features priced"
QUESTION = "What does an AI short film or movie cost?"

# Credit rates, API rates and seller lists are the music video guide's, read at its CHECKED_AT.
CHECKED = mv.CHECKED
CHECKED_AT = mv.CHECKED_AT

# (key, label, seconds of finished film)
RUNTIMES = [("short5", "5-minute short", 300), ("short20", "20-minute short", 1200), ("feature", "90-minute feature", 5400)]
RUNTIME_S = {k: s for k, _, s in RUNTIMES}
RUNTIME_LABEL = {k: label for k, label, _ in RUNTIMES}
# Re-quoted live for this page through Higgsfield's cost estimator (16:9, no input media). They match HF_CPS.
RECHECKED = "2026-12-14"
RECHECKED_AT = "Dec 14, 2026, 1:25 PM ET (10:25 AM PT)"
RECHECK_QUOTE = "Kling 4.0, 1080p: 10 s 37.5 credits · 30 s 112.5 credits; Seedance 2.5, 720p: 10 s 70 credits"
SHOT_S = 10  # a 10-second clip, the length Higgsfield's estimator was quoted at

HF_PRICING = mv.HF_PRICING
HF_API_SD25 = mv.HF_API_SD25
HF_API_KLING4 = mv.HF_API_KLING4
HF_PLAN_IDS = mv.HF_PLAN_IDS
HF_MAIN = mv.HF_MAIN
HF_STARTER_QUOTE = mv.HF_STARTER_QUOTE
HF_FOOTAGE = mv.HF_FOOTAGE
HF_CPS = mv.HF_CPS
HF_LABEL = mv.HF_LABEL
HF_CPS_QUOTE = mv.HF_CPS_QUOTE
HF_API = mv.HF_API

TRIES = [1, 2, 3, 5]
SD25_RES = mv.SD25_RES


def checked_label():
    return timefmt.day_label(CHECKED)


def plan(g, pid):
    return g["plans"][pid]


def per_credit(p):
    return p["usd_month"] / p["credits_month"]


def plan_label(p):
    return mv.plan_label(p)


def sale_note(g, pid=HF_MAIN):
    return mv.sale_note(plan(g, pid))


def hf_credits(key, runtime):
    """Higgsfield credits for one pass of a runtime (key into HF_CPS, runtime key or seconds)."""
    seconds = RUNTIME_S[runtime] if isinstance(runtime, str) else runtime
    return float(Decimal(str(HF_CPS[key])) * seconds)


def credits_usd(g, credits, pid=HF_MAIN):
    """Exact dollars for a credit count on a catalog plan (Decimal math, so half-cents round as written)."""
    p = plan(g, pid)
    return float(Decimal(str(credits)) * Decimal(str(p["usd_month"])) / Decimal(str(p["credits_month"])))


def hf_pass(g, key, runtime, pid=HF_MAIN, n=1):
    return credits_usd(g, hf_credits(key, runtime) * n, pid)


def api_pass(key, runtime, n=1):
    return float(Decimal(str(HF_API[key])) * RUNTIME_S[runtime] * n)


def usd(rate, seconds):
    return float(Decimal(str(rate)) * seconds)


def minutes_per_month(p, key):
    """Finished minutes one month of a plan's credits covers, one pass, at a footage key."""
    return p["credits_month"] / (HF_CPS[key] * 60)


def months_for(p, key, runtime="feature", n=1):
    """Months of a plan's credits one runtime takes, n passes."""
    return hf_credits(key, runtime) * n / p["credits_month"]


def cycles(p, key, runtime, n=1):
    """Whole credit cycles of a plan that n passes need. Subscription credits do not roll over."""
    return math.ceil(hf_credits(key, runtime) * n / p["credits_month"])


def min_spend(g, pid, key, runtime, n=1):
    """The least you actually pay a plan for n passes: whole credit cycles, and annual plans bill 12 at a time."""
    return plan_spend.min_spend(plan(g, pid), hf_credits(key, runtime) * n)


def sd25_sellers(g):
    return mv.sd25_sellers(g)


def kling4_sellers():
    return mv.kling4_sellers()


def page_date(g):
    return max([CHECKED, RECHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS])


def seller_spend(g, s, rate, seconds):
    """Least you pay a seller for `seconds` of footage: the per-second total, or whole billing periods of its plan."""
    total = usd(rate, seconds)
    p = g["plans"].get(s.get("pid")) if s.get("pid") else None
    if not p:
        return total
    credits = Decimal(str(total)) * Decimal(str(p["credits_month"])) / Decimal(str(p["usd_month"]))
    return plan_spend.min_spend(p, float(credits))


def ranked_feature(g, res="720p"):
    """[(seller, least you pay)] for one 90-minute Seedance 2.5 pass at res, cheapest first: Higgsfield plan and API, every other seller.

    Plans count as whole billing periods (credits do not roll over; annual plans bill a year at a time), not credit value.
    """
    secs = RUNTIME_S["feature"]
    rows = [(f"Higgsfield {plan_label(plan(g, HF_MAIN))}", min_spend(g, HF_MAIN, f"sd25-{res}", "feature")),
            ("Higgsfield API", api_pass(f"sd25-{res}", "feature"))]
    rows += [(s["seller"].replace(" (pay as you go)", ""), seller_spend(g, s, s["rates"][res], secs))
             for s in sd25_sellers(g) if s["rates"].get(res)]
    return sorted(rows, key=lambda r: r[1])


def cheapest_kling4_feature(g):
    """(seller, least you pay) for one 90-minute Kling 4.0 1080p pass: Higgsfield plan (whole billing periods) and every Kling 4.0 seller."""
    secs = RUNTIME_S["feature"]
    rows = [(f"Higgsfield {plan_label(plan(g, HF_MAIN))}", min_spend(g, HF_MAIN, "k4-1080p", "feature"))]
    data, _ = kling4_sellers()
    rows += [(s["seller"], usd(s["rates"]["1080p"], secs)) for s in data if s["rates"].get("1080p")]
    return min(rows, key=lambda r: r[1])


def blurb(g):
    cm = g["cost_money"]
    main = plan(g, HF_MAIN)
    return (
        f"One pass of a 90-minute AI feature with Kling 4.0 at 1080p uses {cm(hf_pass(g, 'k4-1080p', 'feature'))} of Higgsfield "
        f"{plan_label(main)} credits, but that is {cycles(main, 'k4-1080p', 'feature')} months of credits, so the least you pay is "
        f"{cm(min_spend(g, HF_MAIN, 'k4-1080p', 'feature'))}. A 5-minute short fits in one month."
    )


def description(g):
    cm = g["cost_money"]
    options = [
        f"A 90-minute AI movie takes {cycles(plan(g, HF_MAIN), 'k4-1080p', 'feature')} months of Higgsfield credits a pass: at least "
        f"{cm(min_spend(g, HF_MAIN, 'k4-1080p', 'feature'))}. Shorts, tries, the API and other sellers, checked {checked_label()}.",
        f"A 90-minute AI movie takes {cycles(plan(g, HF_MAIN), 'k4-1080p', 'feature')} months of Higgsfield credits a pass: at least "
        f"{cm(min_spend(g, HF_MAIN, 'k4-1080p', 'feature'))}. Shorts, tries, the API and other sellers compared.",
        "What an AI short film or 90-minute movie costs per pass on Higgsfield, its API, fal and other sellers, and how many tries to expect.",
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

    def num(v):
        return f"{int(v):,}" if v == int(v) else f"{v:,}"

    main = plan(g, HF_MAIN)
    main_pc = per_credit(main)
    main_name = plan_label(main)
    sale = sale_note(g)
    hf_cta = src(HF_PRICING, "See Higgsfield plans")
    feat = RUNTIME_S["feature"]

    # 1. Subscription first: credits and dollars per runtime, every model and resolution.
    credit_rows = ""
    for k, label, cps in HF_FOOTAGE:
        credit_rows += (
            f"<tr><td>{e(label)}</td><td class=\"num\">{num(cps * 60)}</td>"
            + "".join(f'<td class="num">{num(hf_credits(k, r))}<br><span class="small">{cost_money(hf_pass(g, k, r))}</span></td>'
                      for r, _, _ in RUNTIMES)
            + "</tr>"
        )
    credit_table = (
        '<div class="tblwrap fit"><table id="hf-runtime-table"><thead><tr><th>Model and resolution</th><th>Credits / finished minute</th>'
        + "".join(f"<th>{e(label)}: credits and $ on {e(main_name)}</th>" for _, label, _ in RUNTIMES)
        + f"</tr></thead><tbody>{credit_rows}</tbody></table></div>"
        f'<p class="small">Higgsfield\'s cost estimator quoted: {e(HF_CPS_QUOTE)}. Read {e(CHECKED_AT)}. Re-quoted for this page {e(RECHECKED_AT)}: {e(RECHECK_QUOTE)}. Credits grow in a straight line with length.</p>'
    )

    # 2. Months of credits: what each plan's monthly credits cover.
    plan_rows = ""
    for pid in HF_PLAN_IDS:
        p = plan(g, pid)
        quote = f"{p['plan']} ${p['usd_month']:,}/mo · {p['credits_month']:,} credits/mo ({p.get('billing', '')})"
        plan_rows += (
            f"<tr><td>{e(plan_label(p))}</td><td class=\"num\">{cost_money(p['usd_month'])}/mo</td>"
            f"<td class=\"num\">{p['credits_month']:,}</td><td class=\"num\">{rate_money(per_credit(p))}</td>"
            f"<td class=\"num\">{minutes_per_month(p, 'sd25-720p'):.1f}</td><td class=\"num\">{minutes_per_month(p, 'k4-1080p'):.1f}</td>"
            f"<td class=\"num\">{cycles(p, 'sd25-720p', 'feature')}</td><td class=\"num\">{cycles(p, 'k4-1080p', 'feature')}</td>"
            f"<td class=\"num\">{cost_money(min_spend(g, pid, 'k4-1080p', 'feature'))}</td><td class=\"num\">{cost_money(min_spend(g, pid, 'k4-1080p', 'feature', 3))}</td>"
            f"<td>{details(quote, p.get('source_url') or HF_PRICING, 'Higgsfield pricing', p.get('checked') or CHECKED, 'Price catalog row')}</td></tr>"
        )
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Plan</th><th>Price</th><th>Credits / month</th>'
        "<th>$ / credit</th><th>Finished minutes / month, Seedance 2.5 720p</th><th>Finished minutes / month, Kling 4.0 1080p</th>"
        "<th>Months of credits, one 90-min pass, Seedance 2.5 720p</th><th>Months of credits, one 90-min pass, Kling 4.0 1080p</th>"
        "<th>Least you pay, 1 Kling 4.0 feature pass</th><th>Least you pay, 3 passes</th>"
        f"<th>Source</th></tr></thead><tbody>{plan_rows}</tbody></table></div>"
    )

    # 3. Passes.
    try_keys = ("sd25-720p", "k4-1080p")
    try_rows = ""
    for n in TRIES:
        try_rows += f'<tr><td class="num">{n}</td>' + "".join(
            f'<td class="num">{cost_money(hf_pass(g, k, r, n=n))}</td>' for k in try_keys for r, _, _ in RUNTIMES
        ) + "</tr>"
    try_table = (
        '<div class="tblwrap fit"><table id="tries-table"><thead><tr><th>Full passes</th>'
        + "".join(f"<th>{e(HF_LABEL[k])}, {e(label)}</th>" for k in try_keys for _, label, _ in RUNTIMES)
        + f"</tr></thead><tbody>{try_rows}</tbody></table></div>"
    )
    drafts3 = hf_credits("sd25-480p", "short20") * 3
    draft_plan = drafts3 + hf_credits("sd25-1080p", "short20")
    shot10 = HF_CPS["sd25-720p"] * SHOT_S
    shots = {r: s // SHOT_S for r, _, s in RUNTIMES}

    # 4. API.
    api_rows = ""
    for k, label, _ in HF_FOOTAGE:
        api_rows += (
            f"<tr><td>{e(label)}</td><td class=\"num\">{usd4(HF_API[k])}</td><td class=\"num\">{cost_money(usd(HF_API[k], 60))}</td>"
            f"<td class=\"num\">{cost_money(api_pass(k, 'short20'))}</td><td class=\"num\">{cost_money(api_pass(k, 'feature'))}</td>"
            f"<td class=\"num\">{cost_money(hf_pass(g, k, 'feature'))}</td><td class=\"num\">{api_pass(k, 'feature') / hf_pass(g, k, 'feature'):.1f}×</td></tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table id="api-table"><thead><tr><th>Model and resolution</th><th>Higgsfield API $/s</th>'
        f"<th>API, per finished minute</th><th>API, 20-minute short</th><th>API, 90-minute feature</th><th>{e(main_name)}, 90-minute feature</th>"
        f"<th>API costs</th></tr></thead><tbody>{api_rows}</tbody></table></div>"
        f'<p class="small">API pages list: {e(mv.HF_API_SD25_QUOTE)} ({src(HF_API_SD25, "Higgsfield API, Seedance 2.5")}); '
        f'{e(mv.HF_API_KLING4_QUOTE)} ({src(HF_API_KLING4, "Higgsfield API, Kling 4.0")}). Read {e(CHECKED_AT)}.</p>'
    )

    # 5. Every other seller: per finished minute and per 90-minute feature.
    def min_cell(rate, approx=False):
        if rate is None:
            return '<td class="num">not listed</td>'
        return f'<td class="num">{"~" if approx else ""}{cost_money(usd(rate, 60))}<br><span class="small">{rate_money(rate)}/s</span></td>'

    def feat_cell(rate, approx=False):
        if rate is None:
            return '<td class="num">not listed</td>'
        return f'<td class="num">{"~" if approx else ""}{cost_money(usd(rate, feat))}</td>'

    def plan_bill(p):
        return f'<br><span class="small">credit value; plan {e(plan_spend.bill_phrase(p, cost_money))}</span>'

    def least_cell(amount):
        return f'<br><span class="small">least you pay {cost_money(amount)}</span>'

    sd_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        + "".join(f'<td class="num">{cost_money(hf_pass(g, "sd25-" + r, 60))}</td>' for r in SD25_RES)
        + f'<td class="num">{cost_money(hf_pass(g, "sd25-720p", "feature"))}{least_cell(min_spend(g, HF_MAIN, "sd25-720p", "feature"))}</td><td>{e(CHECKED)}</td></tr>'
        f"<tr><td>{g['plat_link']('Higgsfield API', HF_API_SD25)} (pay as you go)</td>"
        + "".join(min_cell(HF_API["sd25-" + r]) for r in SD25_RES)
        + feat_cell(HF_API["sd25-720p"]) + f"<td>{e(CHECKED)}</td></tr>"
    )
    sellers = sd25_sellers(g)
    for s in sellers:
        quote = s.get("quote")
        srcbit = details(quote, s["url"], "source") if quote else src(s["url"], "source")
        sp = g["plans"].get(s.get("pid")) if s.get("pid") else None
        fcell = feat_cell(s["rates"].get("720p"), s["approx"])
        if sp and s["rates"].get("720p"):
            fcell = fcell[:-5] + least_cell(seller_spend(g, s, s["rates"]["720p"], RUNTIME_S["feature"])) + "</td>"
        sd_rows += (f"<tr><td>{e(s['seller'])} {srcbit}{plan_bill(sp) if sp else ''}</td>"
                    + "".join(min_cell(s["rates"].get(r), s["approx"]) for r in SD25_RES)
                    + fcell + f"<td>{e(s['checked'])}</td></tr>")
    sd_table = (
        '<div class="tblwrap fit"><table id="seedance-sellers-table"><thead><tr><th>Seller and plan</th>'
        "<th>480p, per minute</th><th>720p, per minute</th><th>1080p, per minute</th><th>90-minute feature, 720p</th>"
        f"<th>Checked</th></tr></thead><tbody>{sd_rows}</tbody></table></div>"
    )
    k4_data, k4_checked_at = kling4_sellers()
    k4_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        f'<td class="num">{cost_money(hf_pass(g, "k4-720p", 60))}</td><td class="num">{cost_money(hf_pass(g, "k4-1080p", 60))}</td>'
        f'<td class="num">{cost_money(hf_pass(g, "k4-1080p", "feature"))}{least_cell(min_spend(g, HF_MAIN, "k4-1080p", "feature"))}</td>'
        f"<td>{details(HF_CPS_QUOTE, HF_PRICING, 'Higgsfield pricing', prefix='Higgsfield estimator')}</td></tr>"
    )  # Higgsfield API is already a row of the Kling 4.0 seller list.
    for s in k4_data:
        k4_rows += (f"<tr><td>{src(s['url'], s['seller'])}</td>" + min_cell(s["rates"]["720p"]) + min_cell(s["rates"]["1080p"])
                    + feat_cell(s["rates"]["1080p"]) + f"<td>{details(s['quote'], s['url'], s['seller'], k4_checked_at)}</td></tr>")
    k4_table = (
        '<div class="tblwrap fit"><table id="kling4-sellers-table"><thead><tr><th>Seller</th>'
        "<th>720p, per minute</th><th>1080p, per minute</th><th>90-minute feature, 1080p</th><th>Source</th></tr></thead>"
        f"<tbody>{k4_rows}</tbody></table></div>"
    )

    ranked720 = ranked_feature(g, "720p")
    cheap720 = ranked720[0]
    hf_name = f"Higgsfield {main_name}"
    hf_first = cheap720[0] == hf_name
    next720 = ranked720[1]
    k4_cheap = cheapest_kling4_feature(g)
    k4_api = [s for s in k4_data if s["rates"].get("1080p")]
    k4_api_cheap = min(k4_api, key=lambda s: s["rates"]["1080p"])
    fal_sd = next((s for s in sellers if s["seller"].startswith("fal")), None)
    months_k4 = months_for(main, "k4-1080p")
    months_sd = months_for(main, "sd25-720p")

    def spend(key, runtime, pid=HF_MAIN, n=1):
        return cost_money(min_spend(g, pid, key, runtime, n))

    def fits(key, runtime, p=main):
        c = cycles(p, key, runtime)
        return "fits in one month of credits" if c == 1 else f"needs {c} months of credits"

    annual_note = (f"{main_name} is billed a year at a time ({cost_money(main['usd_month'] * 12)})"
                   if main.get("billing") == "annual" else f"{main_name} is billed monthly")
    lead = (
        f"There are two numbers for an AI film on Higgsfield: the credits it uses and what you actually pay. One pass of a 90-minute "
        f"feature with Kling 4.0 at 1080p uses {num(hf_credits('k4-1080p', 'feature'))} credits, worth "
        f"{cost_money(hf_pass(g, 'k4-1080p', 'feature'))} on {main_name}. But {main_name} gives {main['credits_month']:,} credits a month and "
        f"unused credits do not roll over, so that pass takes {cycles(main, 'k4-1080p', 'feature')} months of credits, and {annual_note}: "
        f"the least you pay is {spend('k4-1080p', 'feature')}. With Seedance 2.5 at 720p a pass takes {cycles(main, 'sd25-720p', 'feature')} "
        f"months and at least {spend('sd25-720p', 'feature')}. A 5-minute Kling 4.0 short uses {num(hf_credits('k4-1080p', 'short5'))} credits "
        f"({cost_money(hf_pass(g, 'k4-1080p', 'short5'))}) and {fits('k4-1080p', 'short5')}. Few films come out right in one pass, so plan on 2 to 3."
    )

    a1 = (
        f"On Higgsfield {main_name}, one pass with Kling 4.0 at 1080p uses {cost_money(hf_pass(g, 'k4-1080p', 'short5'))} of credits for a "
        f"5-minute short, {cost_money(hf_pass(g, 'k4-1080p', 'short20'))} for a 20-minute short and "
        f"{cost_money(hf_pass(g, 'k4-1080p', 'feature'))} for a 90-minute feature. Those figures assume you use every credit. What you "
        f"actually pay is whole months of the plan: at least {spend('k4-1080p', 'short5')} for the short and {spend('k4-1080p', 'feature')} "
        f"for one feature pass ({cycles(main, 'k4-1080p', 'feature')} months of credits). Three feature passes need "
        f"{cycles(main, 'k4-1080p', 'feature', 3)} months of credits, at least {spend('k4-1080p', 'feature', n=3)}. "
        f"With Seedance 2.5 at 720p, one feature pass is {cost_money(hf_pass(g, 'sd25-720p', 'feature'))} of credits and at least "
        f"{spend('sd25-720p', 'feature')} to pay. On Higgsfield's pay-as-you-go API, one Kling 4.0 1080p feature pass is "
        f"{cost_money(api_pass('k4-1080p', 'feature'))}, paid as you go."
    )
    a_months = (
        f"Higgsfield subscription credits do not roll over: they expire at the end of each credit cycle. {main_name} has "
        f"{main['credits_month']:,} credits a month, which covers {minutes_per_month(main, 'k4-1080p'):.1f} finished minutes of Kling 4.0 "
        f"at 1080p or {minutes_per_month(main, 'sd25-720p'):.1f} minutes of Seedance 2.5 at 720p, one pass. A 5-minute Kling 4.0 short "
        f"{fits('k4-1080p', 'short5')}; a 20-minute short {fits('k4-1080p', 'short20')}; a 90-minute feature "
        f"{fits('k4-1080p', 'feature')} ({fits('sd25-720p', 'feature').replace('needs ', '')} with Seedance 2.5 at 720p). "
        "Higgsfield also sells extra credit packs, but its pricing page does not list their price, so they are not priced here (not verified). "
        "Pay-as-you-go sellers have no monthly cap: you pay per second for as much footage as you generate."
    )
    a_tries = (
        "No seller publishes an average, so treat this as a range, not a measured rate. At 10-second clips, a 5-minute short is "
        f"{shots['short5']} shots, a 20-minute short {shots['short20']} and a 90-minute feature {shots['feature']}. "
        "Wide shots and landscapes can land on the first try. Recurring characters are the hidden cost: every shot has to keep the same "
        "face, costume and set, and shots that drift get redone. Dialogue close-ups, hands and action are the other shots most likely "
        "to need another try. Our planning range is 2 to 3 full passes' worth of credits for a film, and up to 5 if it is mostly "
        "close-up dialogue between the same characters."
    )
    a_api = (
        f"More per second, but with no monthly cap. Higgsfield's API bills Kling 4.0 at {usd4(HF_API['k4-1080p'])} a second at 1080p and "
        f"Seedance 2.5 at {usd4(HF_API['sd25-720p'])} at 720p, with no plan. One 90-minute Kling 4.0 1080p pass is "
        f"{cost_money(api_pass('k4-1080p', 'feature'))}, {api_pass('k4-1080p', 'feature') / hf_pass(g, 'k4-1080p', 'feature'):.1f}× the "
        f"{main_name} credit value and {api_pass('k4-1080p', 'feature') / min_spend(g, HF_MAIN, 'k4-1080p', 'feature'):.1f}× the least you pay the plan "
        f"({spend('k4-1080p', 'feature')}), but it does not wait {months_k4:.1f} months for credits. The API suits a scripted pipeline that "
        "generates hundreds of shots, not one person making a short by hand."
    )
    a_sellers = (
        "Yes. Seedance 2.5 is also sold by fal, Replicate, Runway and Atlas Cloud, which bill per second, and by the subscription apps "
        "Magnific and Krea. Kling 4.0 is sold by Kling's own API, fal, Runway, WaveSpeed, Kie.ai, Krea, Segmind and Runware. "
        f"For a 90-minute feature with Seedance 2.5 at 720p, the least you pay for one pass is {cost_money(cheap720[1])} on {cheap720[0]}"
        + (f"; fal is about {cost_money(usd(fal_sd['rates']['720p'], feat))}" if fal_sd and fal_sd["rates"].get("720p") else "")
        + f". With Kling 4.0 at 1080p, the least you pay is {cost_money(k4_cheap[1])} on {k4_cheap[0]}, and the cheapest pay-as-you-go "
        f"seller is {k4_api_cheap['seller']} at {cost_money(usd(k4_api_cheap['rates']['1080p'], feat))}. "
        "Plan totals here are whole billing periods, because plan credits do not roll over; pay-as-you-go figures need no plan and have no monthly cap. "
        "None of these sellers edits the film for you: you write the shots, keep characters consistent and cut it yourself."
    )
    a_unlim = deal_copy.hf_draft_unlimited_ended_sentence("Higgsfield's video generator") if not deal_copy.hf_draft_unlimited_live(g) else (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield website, "
        "one generation at a time. That makes 480p test shots free in Higgsfield's regular video generator, which matters most on a "
        "feature with hundreds of shots. Higgsfield says unlimited and free generations do not work in MCP, Canvas or Supercomputer, so "
        "this page still prices drafts in credits (not verified for every Higgsfield tool)."
    )
    a_how = (
        "A film here is its finished runtime: 300 seconds for a 5-minute short, 1,200 for a 20-minute short and 5,400 for a 90-minute "
        "feature. A pass is generating every second of it once. "
        "A plan's cost per credit is its monthly price ÷ its monthly credits, so it assumes you use every credit you pay for. "
        "Higgsfield plan prices come from our price catalog, checked against Higgsfield's pricing page; credits per second were quoted "
        "by Higgsfield's cost estimator. Other sellers' rates are their per-second price × the runtime, from our daily price check and "
        "our cheapest Kling 4.0 seller list. Script, storyboard images, voice, music, editing and upscaling are not included. "
        f"Credit and API rates were read {CHECKED_AT}. The full method is on the about page."
    )

    faqs = [
        (QUESTION, a1),
        ("How many months of Higgsfield credits does a feature film take?", a_months),
        ("How many tries does an AI film take?", a_tries),
        ("Does the Higgsfield API cost more than a subscription?", a_api),
        ("Where else can I generate the footage for a film?", a_sellers),
        ("Does unlimited Seedance 2.5 Draft make test shots free?", a_unlim),
        ("How do we calculate this?", a_how),
    ]

    hf_bullet = (
        f"<b>{e(hf_name)} costs least for a 720p Seedance 2.5 feature pass, counting whole billing periods{' at its current sale price' if main.get('sale') else ''}.</b> "
        f"The next is {e(next720[0])} at {cost_money(next720[1])}"
        if hf_first else
        f"<b>Higgsfield is not the cheapest per pass.</b> {e(cheap720[0])} costs at least {cost_money(cheap720[1])} for a 90-minute Seedance 2.5 720p pass"
    )
    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>A 90-minute feature costs at least {spend('k4-1080p', 'feature')} on Higgsfield {e(main_name)}</b> for one Kling 4.0 1080p pass. The pass uses {num(hf_credits('k4-1080p', 'feature'))} credits ({cost_money(hf_pass(g, 'k4-1080p', 'feature'))} worth), {cycles(main, 'k4-1080p', 'feature')} months of the plan's credits, and credits do not roll over.</li>
<li><b>Three feature passes</b> need {cycles(main, 'k4-1080p', 'feature', 3)} months of credits: at least {spend('k4-1080p', 'feature', n=3)}. Seedance 2.5 at 720p takes {cycles(main, 'sd25-720p', 'feature')} months a pass.</li>
<li><b>A 5-minute short uses {cost_money(hf_pass(g, 'k4-1080p', 'short5'))} of credits</b> with Kling 4.0 at 1080p ({num(hf_credits('k4-1080p', 'short5'))} credits) and {fits('k4-1080p', 'short5')}.</li>
<li><b>Expect 2 to 3 passes.</b> Recurring characters drive retries. Test at 480p and finish once.</li>
<li><b>The API has no monthly cap but costs more.</b> One Kling 4.0 1080p feature pass is {cost_money(api_pass('k4-1080p', 'feature'))} on Higgsfield's API.</li>
<li>{hf_bullet}; fal, Replicate, Runway, Atlas Cloud, Magnific and Krea (Seedance 2.5), and Kling's API, WaveSpeed, Kie.ai, Segmind and Runware (Kling 4.0) are compared below.</li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Pick a plan.</b> {hf_cta}. Ultra on annual billing has the lowest cost per credit.</li>
<li><b>Skip Starter for this.</b> Higgsfield's Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>Budget your own runtime.</b> The <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a> guide prices any length and number of tries.</li>
<li><b>Compare per-second prices.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> and <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> list every seller we track.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Higgsfield plan prices follow our price catalog. Credit and API rates were read {e(CHECKED_AT)}. {e(sale)} Check {src(HF_PRICING, "Higgsfield pricing")} before you buy. Affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/ai-short-drama-generator-cost/")}">AI short drama cost</a> · <a href="{root("/guides/ai-music-video-generator-cost/")}">AI music video cost</a> · <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Higgsfield subscription: cost per film, one pass</h2>
<p>Each cell is the credits for one full pass of that runtime and what they cost on {e(main_name)}, at {rate_money(main_pc)} a credit.</p>
{credit_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_months)}</p>
<p>Each plan's monthly credits as finished minutes of film, the whole months of credits a 90-minute pass needs, and the least you pay for them. Annual plans are billed 12 months at a time.</p>
{plan_table}

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_tries)}</p>
<p>Full passes on Higgsfield {e(main_name)}:</p>
{try_table}
<p>A cheaper way to spend the tries: test at 480p and finish once. Three 480p Seedance 2.5 drafts of a 20-minute short are {num(drafts3)} credits, so three drafts plus one 1080p pass is {num(draft_plan)} credits ({cost_money(credits_usd(g, draft_plan))}), against {num(hf_credits('sd25-1080p', 'short20') * 3)} credits for three 1080p passes. Redo one shot at a time: a 10-second clip at 720p is {num(shot10)} credits.</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_api)}</p>
{api_table}

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_sellers)}</p>
<h3>Seedance 2.5: per finished minute and per 90-minute feature</h3>
<p>Each cell is the per-second rate × 60, or × {feat:,} for the feature. “~” marks rates the seller labels approximate or that we convert from credits. Plan rows are credit values that assume you use every credit; the plan's bill is under its name, and the least you pay for the feature is under the credit value. Rows that need an input video are left out. The Checked column is that seller's last check.</p>
{sd_table}
<h3>Kling 4.0: per finished minute and per 90-minute feature, no input video</h3>
{k4_table}
<p class="small">Kling 4.0 rates are from our <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> seller list, read {e(k4_checked_at)}. {e(mv.KLING_APP_NOTE)}</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>What this page does not cover</h2>
<p>Picture quality, script and storyboard images, voice, music, sound, editing and upscaling. Monthly billing costs more per credit: Higgsfield {e(plan_label(plan(g, 'hf-ultra-monthly')))} is {rate_money(per_credit(plan(g, 'hf-ultra-monthly')))} a credit, so a 90-minute Kling 4.0 1080p pass is {cost_money(hf_pass(g, 'k4-1080p', 'feature', 'hf-ultra-monthly'))}.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
