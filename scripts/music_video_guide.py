"""Guide: AI music video generator cost, a 3-minute song priced.

Imported by scripts/build_site.py. Prices a 3-minute (180-second) AI music video:
Higgsfield's subscription first, then the number of tries a song can take, then
the same footage on Higgsfield's pay-as-you-go API, then the other tools that sell
a dedicated music video workflow.

Higgsfield plan prices and credits come from data/prices.json (plans hf-plus-*,
hf-ultra-*), so the page follows the catalog when a sale price ends and the daily
check switches a plan to its regular price. Credits per second were quoted by
Higgsfield's own cost estimator; every other figure was read on the seller's own
page at CHECKED_AT and is typed in with its quote. A tool that publishes no price
is listed as "not published", never guessed.

Unit: one 180-second finished music video. A "pass" is generating all 180 seconds
of footage once. Tries are a range, not a measured rate. The page makes no claim
about output quality.
"""
import datetime
from decimal import Decimal

import deal_copy
import plan_spend
import timefmt
import typed_sales

PATH = "/guides/ai-music-video-generator-cost/"
LABEL = "AI music video cost"
PHRASE = "AI music video generator cost: a 3-minute song, priced"
QUESTION = "What does a 3-minute AI music video cost?"

CHECKED = "2026-12-13"
CHECKED_AT = "Dec 13, 2026, 2:30 PM ET (11:30 AM PT)"
SONG_S = 180

# ---------------------------------------------------------------- Higgsfield
HF_PRICING = "https://higgsfield.ai/pricing"
HF_LIPSYNC = "https://higgsfield.ai/lipsync-studio"
HF_MV_DIRECTOR = "https://mv-director.higgsfield.app/"
HF_MV_BLOG = "https://higgsfield.ai/blog/best-ai-music-video-generators"
HF_ARTIST_BLOG = "https://higgsfield.ai/blog/ai-music-video-real-artist-2026"
HF_API_PRICING = "https://open.higgsfield.ai/pricing"
HF_API_SD25 = "https://open.higgsfield.ai/models/bytedance/seedance-2.5/text-to-video"
HF_API_KLING4 = "https://open.higgsfield.ai/models/kling-video/v4.0/text-to-video"

# Catalog plan ids, in table order. The main plan is the cheapest per credit.
HF_PLAN_IDS = ["hf-plus-annual", "hf-plus-monthly", "hf-ultra-annual", "hf-ultra-monthly"]
HF_MAIN = "hf-ultra-annual"
HF_STARTER_QUOTE = "Seedance 2.0 Fast & 2.0 Mini access"

# Credits per second in the Higgsfield web app, quoted by Higgsfield's cost
# estimator for 16:9 clips. (key, label, credits per second)
HF_FOOTAGE = [
    ("sd25-480p", "Seedance 2.5, 480p draft", 3),
    ("sd25-720p", "Seedance 2.5, 720p", 7),
    ("sd25-1080p", "Seedance 2.5, 1080p", 16),
    ("k4-720p", "Kling 4.0, 720p", 2.5),
    ("k4-1080p", "Kling 4.0, 1080p", 3.75),
]
HF_CPS = {k: cps for k, _, cps in HF_FOOTAGE}
HF_LABEL = {k: label for k, label, _ in HF_FOOTAGE}
HF_CPS_QUOTE = (
    "Seedance 2.5, 10 s, 16:9: 480p 30 credits · 720p 70 credits · 1080p 160 credits "
    "(30 s at 1080p with audio off: 480 credits); Kling 4.0, 10 s, 16:9: 720p 25 credits · 1080p 37.5 credits "
    "(30 s at 1080p: 112.5 credits)"
)

# Lip sync: Higgsfield's own Dec 5, 2026 blog. Not quoted by the estimator, which
# needs an uploaded audio file before it prices a lip-sync model.
HF_LIPSYNC_CREDITS, HF_LIPSYNC_SECONDS = 30, 30
HF_LIPSYNC_QUOTE = ("Kling Avatars 2.0 Standard turns a photo of the artist and 30 seconds of audio "
                    "into a lip-synced clip for 30 credits")
HF_LIPSYNC_MAX = "5m"  # Kling Avatars 2.0 length limit shown in Lipsync Studio's model list

# Higgsfield API (pay as you go), $ per output second.
HF_API = {
    "sd25-480p": 0.1177, "sd25-720p": 0.2647, "sd25-1080p": 0.6518,
    "k4-720p": 0.1257, "k4-1080p": 0.1879,
}
HF_API_SD25_QUOTE = "Standard self-serve rates in USD per video second: 480p: $0.1177; 720p: $0.2647; 1080p: $0.6518, 4K: $1.1052."
HF_API_KLING4_QUOTE = "Standard self-serve rates in USD per video second: 720p: $0.1257; 1080p: $0.1879; 4K: $0.549."

# -------------------------------------------------------------- Competitors
NF_PRICING = "https://www.neuralframes.com/pricing"
FREEBEAT_PRICING = "https://freebeat.ai/pricing"

# Neural Frames Autopilot: its own pricing-page calculator set to a 3m song.
# (plan, $ billed yearly, credits per month)
NF_PLANS = [("Neural Ninja (yearly)", 792, 7200), ("Neural Nirvana (yearly)", 2388, 24000)]
# model: (credits for a 3m song, the page's own video-only $ for Ninja yearly, for Nirvana yearly)
NF_SONG = {
    "Seedance 2.5": (6372, 54.45, 49.25),
    "Kling 4.0": (3492, 28.05, 25.37),
}
NF_QUOTE = ("Updated estimated costs for a 3m video · Yearly Plans · Kling 4.0 3492 credits $28.05 $25.37 · "
            "Seedance 2.5 6372 credits $54.45 $49.25 · Prices shown are for video duration only. "
            "Scene images may add a small amount. · Neural Ninja 7,200 credits /mo $792 billed yearly · "
            "Neural Nirvana 24,000 credits /mo $2388 billed yearly")

# Freebeat: monthly plans and its public credit table. The plan prices are a "Limited" discount with no
# stated end, kept in data/typed_sales.json (freebeat-monthly-limited) so the list prices return on their own
# once an end is recorded and passes.
FREEBEAT_SALE = "freebeat-monthly-limited"
FREEBEAT_CREDITS = {"Pro (monthly)": 10000, "Ultimate (monthly)": 19000}
FREEBEAT_PRICES = typed_sales.figures(FREEBEAT_SALE)
FREEBEAT_ON_SALE = typed_sales.active(FREEBEAT_SALE)
FREEBEAT_PLANS = [(name, FREEBEAT_PRICES[name], credits) for name, credits in FREEBEAT_CREDITS.items()]
FREEBEAT_LIPSYNC_CPS = 8
FREEBEAT_QUOTE = typed_sales.get(FREEBEAT_SALE)["quote"] + " · Lip Sync Video 8 Per second of video"

TRIES = [1, 2, 3, 5]

# ------------------------------------------------- Every other video seller
# Seedance 2.5 sellers come from the price catalog (data/prices.json rows), so
# they follow the daily check. Kling 4.0 sellers come from the cheapest Kling 4.0
# guide's seller list (kling4_guide.ROWS), read on its own CHECKED_AT.
SD25_RES = ["480p", "720p", "1080p"]
SKIP_PLATFORMS = ("Higgsfield", "Higgsfield API")  # shown in their own rows from the figures above

# Krea app (subscription): its pricing FAQ, read at CHECKED_AT. Not in the catalog as a per-second row.
KREA_PRICING = "https://www.krea.ai/pricing"
KREA_PLAN_ID = "krea-max-yearly"  # the yearly plan whose monthly units cover a 3-minute song
KREA_UNITS_5S_720P = 856
KREA_QUOTE = ("A 5-second 720p Seedance 2.5 video with no video reference uses about 856 compute units. "
              "On Basic, Pro, and Max, that is $0.17 to $0.18 per second of video billed yearly")
KLING_APP_NOTE = "Kling's own app plans: no Kling 4.0 credit cost per second published that we could read (not verified)."

# Live overrides for catalog rows that no longer match the vendor page: {(platform, None): {"rates", "url", "quote"}}.
# Empty: the Atlas Cloud Seedance 2.5 rates that were here are now catalog rows r073-r075 (re-read Dec 13, 2026),
# so the page follows the daily check. Add an override only until the catalog row is fixed, then remove it.
LIVE_SD25 = {}
MAGNIFIC_QUOTE = ("Seedance 2.5 Draft 480p 800 credits/4s · Seedance 2.5 720p 1,760 credits/4s · Seedance 2.5 1080p 3,160 credits/4s "
                  "(re-read live; the plan's US-dollar price is from our Dec 12 check, because the page showed euros to our browser)")

# Live re-checks for this page at CHECKED_AT (each matched the catalog or the Kling 4.0 guide).
RECHECKED = ("fal Seedance 2.5 ($0.2205/$0.4730/$1.164 per second), fal Kling 4.0 ($0.157/$0.235), WaveSpeed Kling 4.0 "
             "($0.1413/$0.2115, 10% off), Replicate Seedance 2.5 ($0.1028/$0.2312), Runway API, Kie.ai, Krea API Kling 4.0 "
             "($0.126/$0.188), Magnific Seedance 2.5 credits, Atlas Cloud Seedance 2.5 (changed since our Dec 12 check)")


def checked_label():
    return timefmt.day_label(CHECKED)


def plan(g, pid):
    return g["plans"][pid]


def per_credit(p):
    return p["usd_month"] / p["credits_month"]


def hf_credits(key, seconds=SONG_S):
    return HF_CPS[key] * seconds


def credits_usd(g, credits, pid=HF_MAIN):
    """Exact dollars for a credit count on a catalog plan (Decimal math, so half-cents round as written)."""
    p = plan(g, pid)
    return float(Decimal(str(credits)) * Decimal(str(p["usd_month"])) / Decimal(str(p["credits_month"])))


def hf_pass(g, key, pid=HF_MAIN, n=1):
    return credits_usd(g, hf_credits(key) * n, pid)


def hf_spend(g, key, pid=HF_MAIN, n=1):
    """The least you actually pay a Higgsfield plan for n passes (whole credit cycles, annual plans a year at a time)."""
    return plan_spend.min_spend(plan(g, pid), hf_credits(key) * n)


def hf_cheapest_spend(g, key, n=1):
    """(plan, least you pay) for the Higgsfield plan that costs least for n passes."""
    return plan_spend.cheapest([plan(g, pid) for pid in HF_PLAN_IDS], hf_credits(key) * n)


def cheapest_payg(g, res="720p"):
    """(seller, $ for 180 s) cheapest Seedance 2.5 pass that needs no plan: Higgsfield's API and pay-as-you-go sellers."""
    rows = [("Higgsfield API", api_pass(f"sd25-{res}"))]
    rows += [(s["seller"].replace(" (pay as you go)", ""), usd_song(s["rates"][res])) for s in sd25_sellers(g)
             if s["rates"].get(res) and not s.get("pid")]
    return min(rows, key=lambda r: r[1])


def lipsync_credits(seconds=SONG_S):
    return HF_LIPSYNC_CREDITS / HF_LIPSYNC_SECONDS * seconds


def api_pass(key, n=1):
    return float(Decimal(str(HF_API[key])) * SONG_S * n)


def nf_per_credit(row):
    _, year, credits = row
    return year / (credits * 12)


def nf_song(model, row):
    _, year, credits = row
    return float(Decimal(NF_SONG[model][0]) * Decimal(str(year)) / Decimal(credits * 12))


def nf_spend(row, model="Seedance 2.5", n=1):
    """Least you pay a Neural Frames yearly plan for n songs: its plans bill a year at a time."""
    _, year, credits = row
    return plan_spend.spend(NF_SONG[model][0] * n, Decimal(str(year)) / 12, credits, annual=True)


def freebeat_lipsync(row):
    _, usd, credits = row
    return float(Decimal(FREEBEAT_LIPSYNC_CPS * SONG_S) * Decimal(str(usd)) / Decimal(credits))


def usd_song(rate, seconds=SONG_S):
    return float(Decimal(str(rate)) * seconds)


def sd25_sellers(g):
    """Seedance 2.5 sellers other than Higgsfield, from the catalog: one entry per platform and plan.

    Each entry: {"seller", "url", "approx", "checked", "rates": {res: $/s}}. Rows that need an input
    video, and discontinued rows, are left out. Sorted by the 720p rate (sellers without one last).
    """
    groups = {}
    for r in g["rows"]:
        if r.get("model") != "seedance-2-5" or r.get("platform") in SKIP_PLATFORMS:
            continue
        if r.get("status") == "discontinued" or r.get("resolution") not in SD25_RES:
            continue
        variant = (r.get("variant") or "").lower()
        if "video_in" in variant and "non_video_in" not in variant:
            continue
        pid = r.get("plan")
        plan_name = (g["plans"].get(pid) or {}).get("plan") if pid else None
        key = (r["platform"], plan_name or "pay as you go")
        e = groups.setdefault(key, {"seller": f"{r['platform']} {plan_name}" if plan_name else f"{r['platform']} (pay as you go)",
                                    "url": r.get("source_url") or "", "approx": False, "checked": r.get("checked") or "",
                                    "rates": {}, "notes": [], "pid": pid})
        res = r["resolution"]
        if res not in e["rates"] or r["usd_per_second"] < e["rates"][res]:
            e["rates"][res] = r["usd_per_second"]
        e["approx"] = e["approx"] or r.get("status") == "estimate"
        e["checked"] = max(e["checked"], r.get("checked") or "")
    out = list(groups.values())
    # Several yearly plans of one seller: keep the cheapest per credit only, so the table stays one row per seller and billing.
    best = {}
    for e_ in out:
        plat = e_["seller"].split(" ")[0]
        k = (plat, "plan" if "(pay as you go)" not in e_["seller"] else "api")
        if k not in best or (e_["rates"].get("720p") or 9e9) < (best[k]["rates"].get("720p") or 9e9):
            best[k] = e_
    out = list(best.values())
    for e_ in out:
        plat = e_["seller"].replace(" (pay as you go)", "")
        live = LIVE_SD25.get((plat, None)) if "(pay as you go)" in e_["seller"] else None
        if live:
            e_.update(rates=dict(live["rates"]), url=live["url"], quote=live["quote"], checked=CHECKED, approx=True)
        if e_["seller"].startswith("Magnific"):
            e_["quote"] = MAGNIFIC_QUOTE
    kp = g["plans"].get(KREA_PLAN_ID)
    if kp:
        units_s = Decimal(KREA_UNITS_5S_720P) / 5
        out.append({"seller": f"Krea {kp['plan']}", "url": KREA_PRICING, "approx": True, "checked": CHECKED, "pid": KREA_PLAN_ID,
                    "rates": {"720p": float(units_s * Decimal(str(kp["usd_month"])) / Decimal(kp["credits_month"]))},
                    "quote": KREA_QUOTE})
    return sorted(out, key=lambda x: (x["rates"].get("720p") is None, x["rates"].get("720p") or 0, x["seller"]))


def kling4_sellers():
    import kling4_guide
    rows = [{"seller": r["platform"], "url": r["url"], "rates": {"720p": r.get("r720"), "1080p": r.get("r1080")},
             "quote": r.get("quote", ""), "status": r.get("status", "")} for r in kling4_guide.ROWS]
    return sorted(rows, key=lambda x: (x["rates"]["720p"] is None, x["rates"]["720p"] or 0, x["seller"])), kling4_guide.CHECKED_AT


def cheapest_sd25(g, res="720p"):
    """(seller, $ for 180 s) cheapest Seedance 2.5 pass at res, Higgsfield plan and API included."""
    rows = [(f"Higgsfield {plan_label(plan(g, HF_MAIN))}", hf_pass(g, f"sd25-{res}")),
            ("Higgsfield API", api_pass(f"sd25-{res}"))]
    rows += [(s["seller"], usd_song(s["rates"][res])) for s in sd25_sellers(g) if s["rates"].get(res)]
    return min(rows, key=lambda r: r[1])


def plan_label(p):
    return p["plan"].replace("Ultra", "Ultra 3,000") if p["credits_month"] == 3000 else p["plan"]


def sale_note(p, now=None):
    """One sentence when the catalog marks this plan's price as a sale that has not ended."""
    sale = p.get("sale")
    if not sale or not sale.get("ends_at"):
        return ""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    end = datetime.datetime.fromisoformat(sale["ends_at"].replace("Z", "+00:00"))
    if end <= now:
        return ""
    reg = sale.get("regular", {}).get("usd_month")
    tail = f" The regular annual price is ${reg:,}/mo." if reg else ""
    return f"{plan_label(p)} is a sale price, due to end {timefmt.et_pt(sale['ends_at'])}.{tail}"


def page_date(g):
    dates = [CHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS]
    return max(dates)


def blurb(g):
    cm = g["cost_money"]
    return (
        f"One 720p Seedance 2.5 pass of a 3-minute song uses {cm(hf_pass(g, 'sd25-720p'))} of Higgsfield "
        f"{plan_label(plan(g, HF_MAIN))} credits, but plans bill whole months or years: the least you pay is "
        f"{cm(hf_cheapest_spend(g, 'sd25-720p')[1])}, on {plan_label(hf_cheapest_spend(g, 'sd25-720p')[0])}. "
        f"Higgsfield's API charges {cm(api_pass('sd25-720p'))} with no plan."
    )


def description(g):
    cm = g["cost_money"]
    options = [
        f"A 3-minute AI music video costs at least {cm(hf_cheapest_spend(g, 'sd25-720p')[1])} on a Higgsfield plan or "
        f"{cm(api_pass('sd25-720p'))} on its API at 720p. Tries and sellers compared, checked {checked_label()}.",
        f"A 3-minute AI music video costs at least {cm(hf_cheapest_spend(g, 'sd25-720p')[1])} on a Higgsfield plan or "
        f"{cm(api_pass('sd25-720p'))} on its API at 720p. Tries, fal and other sellers compared.",
        "What a 3-minute AI music video costs per try on Higgsfield, its API, fal and other sellers, and how many tries to expect.",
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
    hf_cta = src(HF_PRICING, "See Higgsfield plans")
    hf_lipsync = src(HF_LIPSYNC, "Higgsfield Lipsync Studio")
    sale = sale_note(main)

    # 1. Subscription first: credits per second and credits for a full song.
    credit_rows = "".join(
        f"<tr><td>{e(label)}</td><td class=\"num\">{num(cps)}</td><td class=\"num\">{num(hf_credits(k))}</td>"
        f"<td class=\"num\">{cost_money(hf_pass(g, k))}</td></tr>"
        for k, label, cps in HF_FOOTAGE
    )
    credit_rows += (
        f"<tr><td>Lip sync, Kling Avatars 2.0 Standard</td><td class=\"num\">{num(HF_LIPSYNC_CREDITS / HF_LIPSYNC_SECONDS)}</td>"
        f"<td class=\"num\">{num(lipsync_credits())}</td><td class=\"num\">{cost_money(credits_usd(g, lipsync_credits()))}</td></tr>"
    )
    credit_table = (
        '<div class="tblwrap fit"><table id="hf-credit-table"><thead><tr><th>Model and resolution</th><th>Credits / second</th>'
        f"<th>Credits for 180 s</th><th>Credit value, 180 s on {e(main_name)}</th></tr></thead><tbody>{credit_rows}</tbody></table></div>"
        f'<p class="small">Higgsfield\'s cost estimator quoted: {e(HF_CPS_QUOTE)}. Read {e(CHECKED_AT)}. '
        f"Lip sync: Higgsfield's own music video guide says “{e(HF_LIPSYNC_QUOTE)}” ({src(HF_MV_BLOG, 'Higgsfield, Dec 5, 2026')}); "
        "the estimator needs an uploaded song before it prices lip sync, so that rate was not re-quoted.</p>"
    )

    plan_rows = ""
    for pid in HF_PLAN_IDS:
        p = plan(g, pid)
        pc = per_credit(p)
        cells = "".join(f'<td class="num">{cost_money(credits_usd(g, hf_credits(k), pid))}</td>' for k in ("sd25-720p", "sd25-1080p", "k4-1080p"))
        passes = p["credits_month"] / hf_credits("sd25-720p")
        quote = f"{p['plan']} ${p['usd_month']:,}/mo · {p['credits_month']:,} credits/mo ({p.get('billing', '')})"
        plan_rows += (
            f"<tr><td>{e(plan_label(p))}</td><td class=\"num\">{cost_money(p['usd_month'])}/mo</td>"
            f"<td class=\"num\">{p['credits_month']:,}</td><td class=\"num\">{rate_money(pc)}</td>{cells}"
            f"<td class=\"num\">{passes:.2f}</td>"
            f"<td class=\"num\">{cost_money(hf_spend(g, 'sd25-720p', pid))}<br><span class=\"small\">{e(plan_spend.bill_phrase(p, cost_money))}</span></td>"
            f"<td>{details(quote, p.get('source_url') or HF_PRICING, 'Higgsfield pricing', p.get('checked') or CHECKED, 'Price catalog row')}</td></tr>"
        )
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Plan</th><th>Price</th>'
        "<th>Credits / month</th><th>$ / credit</th><th>Credit value, Seedance 2.5 720p, 180 s</th><th>Credit value, Seedance 2.5 1080p, 180 s</th>"
        "<th>Credit value, Kling 4.0 1080p, 180 s</th><th>Seedance 720p songs / month (1 try)</th><th>Least you pay, one Seedance 2.5 720p pass</th><th>Source</th></tr></thead>"
        f"<tbody>{plan_rows}</tbody></table></div>"
    )

    # 2. Tries.
    try_keys = ("sd25-720p", "sd25-1080p", "k4-1080p")
    try_rows = ""
    for n in TRIES:
        try_rows += f'<tr><td class="num">{n}</td>' + "".join(
            f'<td class="num">{num(hf_credits(k) * n)}</td><td class="num">{cost_money(hf_pass(g, k, n=n))}</td>' for k in try_keys
        ) + "</tr>"
    try_table = (
        '<div class="tblwrap fit"><table id="tries-table"><thead><tr><th>Full passes</th>'
        + "".join(f"<th>Credits, {e(HF_LABEL[k])}</th><th>Credit value, {e(HF_LABEL[k])}</th>" for k in try_keys)
        + f"</tr></thead><tbody>{try_rows}</tbody></table></div>"
    )
    try_spends = sorted({hf_spend(g, k, n=n) for k in try_keys for n in TRIES})
    if len(try_spends) == 1:
        try_spend_text = (f"What you pay is whole billing periods, not the credit value: on {main_name} every row above is "
                          f"{cost_money(try_spends[0])}, {plan_spend.bill_phrase(main, cost_money)}.")
    else:
        try_spend_text = (f"What you pay is whole billing periods, not the credit value: on {main_name} the rows above cost "
                          f"{cost_money(try_spends[0])} to {cost_money(try_spends[-1])}, {plan_spend.bill_phrase(main, cost_money)}.")
    cheap3, cheap3_usd = hf_cheapest_spend(g, "sd25-720p", n=3)
    drafts3 = hf_credits("sd25-480p") * 3
    draft_plan = drafts3 + hf_credits("sd25-1080p")
    shot10 = HF_CPS["sd25-720p"] * 10

    # 3. API.
    api_rows = ""
    for k, label, _ in HF_FOOTAGE:
        api_rows += (
            f"<tr><td>{e(label)}</td><td class=\"num\">{usd4(HF_API[k])}</td><td class=\"num\">{cost_money(api_pass(k))}</td>"
            f"<td class=\"num\">{cost_money(hf_pass(g, k))}</td><td class=\"num\">{api_pass(k) / hf_pass(g, k):.1f}×</td>"
            f"<td class=\"num\">{cost_money(hf_cheapest_spend(g, k)[1])}<br><span class=\"small\">{e(plan_label(hf_cheapest_spend(g, k)[0]))}</span></td></tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table id="api-table"><thead><tr><th>Model and resolution</th><th>Higgsfield API $/s</th>'
        f"<th>API, 180 s</th><th>{e(main_name)}, credit value, 180 s</th><th>API vs credit value</th><th>Least you pay a plan, 180 s</th></tr></thead>"
        f"<tbody>{api_rows}</tbody></table></div>"
        f'<p class="small">API pages list: {e(HF_API_SD25_QUOTE)} ({src(HF_API_SD25, "Higgsfield API, Seedance 2.5")}); '
        f'{e(HF_API_KLING4_QUOTE)} ({src(HF_API_KLING4, "Higgsfield API, Kling 4.0")}). Read {e(CHECKED_AT)}.</p>'
    )
    api_3 = api_pass("sd25-720p", n=3)
    api_draft = float(Decimal(str(api_pass("sd25-480p", n=3))) + Decimal(str(api_pass("sd25-1080p"))))

    # 4. Competitors: one full-song pass.
    ninja, nirvana = NF_PLANS
    fb_pro, fb_ult = FREEBEAT_PLANS
    comp_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}</td><td>MV Director, Lipsync Studio</td>"
        f'<td class="num">{rate_money(main_pc)}</td>'
        f'<td class="num">{cost_money(hf_pass(g, "sd25-720p"))} (720p) · {cost_money(hf_pass(g, "sd25-1080p"))} (1080p)</td>'
        f'<td class="num">{cost_money(hf_pass(g, "k4-1080p"))} (1080p)</td>'
        f'<td class="num">{cost_money(credits_usd(g, lipsync_credits()))}</td>'
        + (f'<td class="num">{cost_money(hf_spend(g, "sd25-720p"))}<br>' if hf_spend(g, "sd25-720p") == hf_spend(g, "k4-1080p") else
           f'<td class="num">{cost_money(hf_spend(g, "sd25-720p"))} (720p) · {cost_money(hf_spend(g, "k4-1080p"))} (Kling 4.0)<br>')
        + f'<span class="small">{e(plan_spend.bill_phrase(main, cost_money))}</span></td>'
        + f"<td>{details(HF_CPS_QUOTE + ' · ' + HF_LIPSYNC_QUOTE, HF_MV_BLOG, 'Higgsfield', prefix='Higgsfield estimator and blog')}</td></tr>"
    )
    for row in NF_PLANS:
        comp_rows += (
            f"<tr><td>{src(NF_PRICING, 'Neural Frames ' + row[0])}</td><td>Autopilot</td>"
            f'<td class="num">{rate_money(nf_per_credit(row))}</td>'
            f'<td class="num">{cost_money(nf_song("Seedance 2.5", row))} (resolution not stated)</td>'
            f'<td class="num">{cost_money(nf_song("Kling 4.0", row))} (resolution not stated)</td>'
            '<td class="num">not stated</td>'
            f'<td class="num">{cost_money(nf_spend(row))}<br><span class="small">billed {cost_money(row[1])} a year</span></td>'
            f"<td>{details(NF_QUOTE, NF_PRICING, 'Neural Frames pricing')}</td></tr>"
        )
    for row in FREEBEAT_PLANS:
        comp_rows += (
            f"<tr><td>{src(FREEBEAT_PRICING, 'Freebeat ' + row[0])}</td><td>AI music video generator</td>"
            f'<td class="num">{rate_money(row[1] / row[2])}</td>'
            '<td class="num">not in its public credit table (not verified)</td><td class="num">not in its public credit table (not verified)</td>'
            f'<td class="num">{cost_money(freebeat_lipsync(row))}</td>'
            f'<td class="num">not in its public credit table<br><span class="small">billed {cost_money(row[1])} a month</span></td>'
            f"<td>{details(FREEBEAT_QUOTE, FREEBEAT_PRICING, 'Freebeat pricing')}</td></tr>"
        )
    comp_table = (
        '<div class="tblwrap fit"><table id="music-video-tools-table"><thead><tr><th>Seller and plan</th><th>Music video tool</th>'
        "<th>$ / credit</th><th>Credit value, Seedance 2.5, 180 s</th><th>Credit value, Kling 4.0, 180 s</th><th>Credit value, lip sync, 180 s</th>"
        "<th>Least you pay, one Seedance 2.5 song</th><th>Source</th></tr></thead>"
        f"<tbody>{comp_rows}</tbody></table></div>"
    )
    nf_sd_ninja = nf_song("Seedance 2.5", ninja)
    nf_k4_ninja = nf_song("Kling 4.0", ninja)

    # 5. Every other seller of the same models: one 180 s pass.
    def plan_bill(p):
        return f'<br><span class="small">credit value; plan {e(plan_spend.bill_phrase(p, cost_money))}</span>'

    def song_cell(rate, approx=False):
        if rate is None:
            return '<td class="num">not listed</td>'
        return f'<td class="num">{"~" if approx else ""}{cost_money(usd_song(rate))}<br><span class="small">{rate_money(rate)}/s</span></td>'

    hf_sd_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        + "".join(f'<td class="num">{cost_money(hf_pass(g, "sd25-" + r))}</td>' for r in SD25_RES)
        + f"<td>{e(CHECKED)}</td></tr>"
        f"<tr><td>{g['plat_link']('Higgsfield API', HF_API_SD25)} (pay as you go)</td>"
        + "".join(song_cell(HF_API["sd25-" + r]) for r in SD25_RES)
        + f"<td>{e(CHECKED)}</td></tr>"
    )
    sellers = sd25_sellers(g)
    sd_rows = ""
    for s in sellers:
        quote = s.get("quote")
        srcbit = details(quote, s["url"], "source", CHECKED) if quote else src(s["url"], "source")
        bill = plan_bill(g["plans"][s["pid"]]) if s.get("pid") in g["plans"] else ""
        sd_rows += (f"<tr><td>{e(s['seller'])} {srcbit}{bill}</td>" + "".join(song_cell(s["rates"].get(r), s["approx"]) for r in SD25_RES)
                    + f"<td>{e(s['checked'])}</td></tr>")
    sd_table = (
        '<div class="tblwrap fit"><table id="seedance-sellers-table"><thead><tr><th>Seller and plan</th>'
        "<th>480p, 180 s</th><th>720p, 180 s</th><th>1080p, 180 s</th><th>Checked</th></tr></thead>"
        f"<tbody>{hf_sd_rows}{sd_rows}</tbody></table></div>"
    )
    k4_rows_data, k4_checked_at = kling4_sellers()
    k4_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_PRICING)} {e(main_name)}{plan_bill(main)}</td>"
        f'<td class="num">{cost_money(hf_pass(g, "k4-720p"))}</td><td class="num">{cost_money(hf_pass(g, "k4-1080p"))}</td><td>credits quoted by Higgsfield\'s estimator</td></tr>'
    )
    for s in k4_rows_data:
        k4_rows += (f"<tr><td>{src(s['url'], s['seller'])}</td>" + song_cell(s["rates"]["720p"]) + song_cell(s["rates"]["1080p"])
                    + f"<td>{details(s['quote'], s['url'], s['seller'], k4_checked_at)}</td></tr>")
    k4_table = (
        '<div class="tblwrap fit"><table id="kling4-sellers-table"><thead><tr><th>Seller</th>'
        "<th>720p, 180 s</th><th>1080p, 180 s</th><th>Source</th></tr></thead>"
        f"<tbody>{k4_rows}</tbody></table></div>"
    )
    c720 = cheapest_sd25(g, "720p")
    c1080 = cheapest_sd25(g, "1080p")
    k4_api = [s for s in k4_rows_data if s["rates"]["1080p"] is not None]
    k4_cheap = min(k4_api, key=lambda s: s["rates"]["1080p"])
    fal_sd = next((s for s in sellers if s["seller"].startswith("fal")), None)
    fal_k4 = next((s for s in k4_rows_data if s["seller"] == "fal"), None)
    payg720 = cheapest_payg(g, "720p")
    a_sellers = (
        "Yes. The same models are sold by API sellers such as fal, Replicate, Runway, Atlas Cloud, WaveSpeed and Kie.ai, "
        "and by subscription apps such as Magnific and Krea. "
        f"For Seedance 2.5, the lowest per-pass figure we found at 720p is {c720[0]} at {cost_money(c720[1])}, and at 1080p "
        f"{c1080[0]} at {cost_money(c1080[1])}"
        + (" (the credit value of a plan: the plan itself bills whole months or years). " if c720[0].startswith("Higgsfield ") and c720[0] != "Higgsfield API" else ". ")
        + f"The cheapest 720p pass that needs no plan is {payg720[0]} at {cost_money(payg720[1])}. "
        + (f"On fal, the same pass is about {cost_money(usd_song(fal_sd['rates']['720p']))} at 720p and about "
           f"{cost_money(usd_song(fal_sd['rates']['1080p']))} at 1080p. " if fal_sd and fal_sd["rates"].get("1080p") else "")
        + f"For Kling 4.0 at 1080p, Higgsfield {main_name} is {cost_money(hf_pass(g, 'k4-1080p'))} and the cheapest pay-as-you-go "
        f"seller is {k4_cheap['seller']} at {cost_money(usd_song(k4_cheap['rates']['1080p']))}"
        + (f"; fal is {cost_money(usd_song(fal_k4['rates']['1080p']))}" if fal_k4 else "")
        + ". Plan figures are credit values that assume you use every credit; pay-as-you-go figures are what you pay. "
        "None of these API sellers is a music video tool: you cut the clips to the song yourself."
    )

    cheap1, cheap1_usd = hf_cheapest_spend(g, "sd25-720p")
    lead = (
        f"On a Higgsfield subscription, one pass of a 3-minute music video uses {num(hf_credits('sd25-720p'))} credits with "
        f"Seedance 2.5 at 720p, {num(hf_credits('sd25-1080p'))} at 1080p, or {num(hf_credits('k4-1080p'))} with Kling 4.0 at 1080p. "
        f"Subscription credits do not roll over and annual plans bill the year up front, so the least you pay for one 720p "
        f"Seedance 2.5 pass is {cost_money(cheap1_usd)}: {plan_spend.cycles(hf_credits('sd25-720p'), cheap1['credits_month'])} "
        f"month{'s' if plan_spend.cycles(hf_credits('sd25-720p'), cheap1['credits_month']) > 1 else ''} of {plan_label(cheap1)}. On {main_name} you pay "
        f"{cost_money(hf_spend(g, 'sd25-720p'))}{' up front' if plan_spend.is_annual(main) else ''}, which covers up to "
        f"{plan_spend.covered(main, hf_credits('sd25-720p'))} such passes; used in full, one pass is {cost_money(hf_pass(g, 'sd25-720p'))} of its credits "
        f"({cost_money(hf_pass(g, 'sd25-1080p'))} at 1080p, {cost_money(hf_pass(g, 'k4-1080p'))} with Kling 4.0). Lip-syncing the whole song adds "
        f"{num(lipsync_credits())} credits. Few songs come out right in one pass: plan on 2 to 3, at least {cost_money(cheap3_usd)} "
        f"for 3 at 720p, on {plan_label(cheap3)}. Higgsfield's pay-as-you-go API charges {cost_money(api_pass('sd25-720p'))} for "
        "the same 720p pass, with no plan."
    )

    a1 = (
        f"At least {cost_money(cheap1_usd)} on a Higgsfield plan for one pass with Seedance 2.5 at 720p, on {plan_label(cheap1)}, "
        f"or {cost_money(api_pass('sd25-720p'))} on Higgsfield's pay-as-you-go API. Plan credits do not roll over and annual plans bill the year "
        f"up front, so on {main_name} you pay {cost_money(hf_spend(g, 'sd25-720p'))} for up to "
        f"{plan_spend.covered(main, hf_credits('sd25-720p'))} passes. Used in full, one pass is {cost_money(hf_pass(g, 'sd25-720p'))} of "
        f"{main_name} credits at 720p, {cost_money(hf_pass(g, 'sd25-1080p'))} at 1080p and {cost_money(hf_pass(g, 'k4-1080p'))} with Kling 4.0 at 1080p; "
        f"lip sync for the full 180 seconds adds {cost_money(credits_usd(g, lipsync_credits()))} of credits. With 2 to 3 passes at 720p, "
        f"that is {cost_money(hf_pass(g, 'sd25-720p', n=2))} to {cost_money(hf_pass(g, 'sd25-720p', n=3))} of credits; "
        f"the least you pay for 3 passes is {cost_money(cheap3_usd)}, on {plan_label(cheap3)}."
    )
    a_tries = (
        "No seller publishes an average, so treat this as a range, not a measured rate. A 3-minute song is about 18 shots of "
        "10 seconds. Wide shots and abstract visuals can land on the first try; close-up singing, hands and dance moves "
        "are the shots most likely to need redoing. Our planning range is 2 to 3 full passes' worth of credits for a song, "
        "and up to 5 if the video is mostly performance close-ups. Higgsfield's own cost example assumes “one pass with no retries”, and Neural "
        "Frames' calculator prices one render of the song, so both are the floor."
    )
    a_studio = (
        "Higgsfield has MV Director, an AI music video generator on its own site: you upload a song (MP3, WAV or M4A) and 1 to 4 "
        "photos, and it reads the BPM and sections, keeps the same face in every shot, writes a shot plan, cuts on the beat, "
        "lip-syncs the vocals and exports one MP4. It uses Higgsfield credits, but Higgsfield does not publish a price per video. "
        f"For a hands-on workflow, Lipsync Studio's Kling Avatars 2.0 model syncs up to {HF_LIPSYNC_MAX} of audio, which covers a whole song, "
        "and Cinema Studio 4.0 makes the story shots."
    )
    a_api = (
        f"Per credit used, yes. Higgsfield's API bills per second with no plan: Seedance 2.5 is {usd4(HF_API['sd25-720p'])} at 720p and "
        f"{usd4(HF_API['sd25-1080p'])} at 1080p, Kling 4.0 is {usd4(HF_API['k4-1080p'])} at 1080p. A 180-second 720p Seedance 2.5 "
        f"pass is {cost_money(api_pass('sd25-720p'))}, {api_pass('sd25-720p') / hf_pass(g, 'sd25-720p'):.1f}× the {main_name} credit value. "
        + (f"For a single pass that is still less than the least you pay for a plan, {cost_money(cheap1_usd)} on {plan_label(cheap1)}; "
           "the plan wins once you use most of its credits. " if api_pass('sd25-720p') < cheap1_usd else
           f"The least you pay for a plan is {cost_money(cheap1_usd)}, on {plan_label(cheap1)}. ")
        + 
        "The API pricing page lists no lip-sync model, so a full music video with singing needs the web app or another tool. "
        "The API makes sense for automation, not for one artist making one video."
    )
    a_comp = (
        "Yes. Neural Frames has Autopilot, which builds a full music video from your song, and Freebeat sells an AI music video "
        "generator. Neural Frames publishes a cost for a 3-minute song: "
        f"{NF_SONG['Seedance 2.5'][0]:,} credits with Seedance 2.5 and {NF_SONG['Kling 4.0'][0]:,} with Kling 4.0. On Neural Ninja (yearly) "
        f"that is {cost_money(nf_sd_ninja)} and {cost_money(nf_k4_ninja)} of credits, against {cost_money(hf_pass(g, 'sd25-720p'))} (720p) and "
        f"{cost_money(hf_pass(g, 'k4-1080p'))} (1080p) of Higgsfield {main_name} credits. Both plans bill a year up front, so the least you pay "
        f"is {cost_money(nf_spend(ninja))} on Neural Ninja and {cost_money(hf_spend(g, 'sd25-720p'))} on {main_name}. "
        "Neural Frames does not state the resolution, and its price includes the automatic edit. Freebeat lists lip sync at "
        f"{FREEBEAT_LIPSYNC_CPS} credits a second ({cost_money(freebeat_lipsync(fb_ult))} of credits for 180 s on Ultimate, monthly, which bills "
        f"{cost_money(fb_ult[1])} a month), but its public "
        "credit table has no Seedance 2.5 or Kling 4.0 rate and no price per music video."
    )
    a_unlim = deal_copy.hf_draft_unlimited_ended_sentence("the regular video generator and MV Director") if not deal_copy.hf_draft_unlimited_live(g) else (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield website, "
        "one generation at a time. That makes extra 480p test shots free in the regular video generator. Higgsfield says unlimited "
        "and free generations do not work in MCP, Canvas or Supercomputer, and it does not say whether MV Director counts, so this "
        "page does not price drafts at $0 there (not verified)."
    )
    a_how = (
        f"A music video here is {SONG_S} seconds of finished footage, and a pass is generating all of it once. "
        "A plan's cost per credit is its monthly price ÷ its monthly credits, so a credit value assumes you use every credit you pay for. "
        "What you actually pay is whole credit cycles: subscription credits do not roll over, and annual plans bill 12 months at a time, "
        "so the least you pay is the plan price × the months of credits a job needs, rounded up to a year on annual billing. "
        "Extra credit packs are not counted: Higgsfield's pricing page lists none with a price. "
        "Higgsfield plan prices come from our price catalog, checked against Higgsfield's pricing page; credits per second were "
        "quoted by Higgsfield's cost estimator. Neural Frames figures use its own credits for a 3-minute song × its yearly price "
        "per credit; its table's lower dollar figures leave out scene images. Song creation, editing and upscaling are not included. "
        f"Pages were read {CHECKED_AT}. The full method is on the about page."
    )

    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI music video take?", a_tries),
        ("Does Higgsfield have a music video generator?", a_studio),
        ("Does the Higgsfield API cost more than a subscription?", a_api),
        ("Where else can I generate the same footage?", a_sellers),
        ("Do other tools have an AI music video generator?", a_comp),
        ("Does unlimited Seedance 2.5 Draft make tries free?", a_unlim),
        ("How do we calculate this?", a_how),
    ]

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>One pass of a 3-minute song costs at least {cost_money(cheap1_usd)} on a Higgsfield plan</b> ({e(plan_label(cheap1))}) or {cost_money(api_pass('sd25-720p'))} on its API, with Seedance 2.5 at 720p. It uses {num(hf_credits('sd25-720p'))} credits, worth {cost_money(hf_pass(g, 'sd25-720p'))} on {e(main_name)}, but credits do not roll over and {e(main_name)} is {e(plan_spend.bill_phrase(main, cost_money))}.</li>
<li><b>Expect 2 to 3 passes.</b> Three 720p Seedance 2.5 passes cost at least {cost_money(cheap3_usd)} on {e(plan_label(cheap3))}; their credits are worth {cost_money(hf_pass(g, 'sd25-720p', n=3))} on {e(main_name)}. Test shots at 480p ({num(hf_credits('sd25-480p'))} credits a song) and finish once.</li>
<li><b>Lip sync is cheap next to the footage.</b> {num(lipsync_credits())} credits ({cost_money(credits_usd(g, lipsync_credits()))} of credits) for the whole song with Kling Avatars 2.0.</li>
<li><b>The API costs more per pass but needs no plan.</b> {cost_money(api_pass('sd25-720p'))} for the same 720p Seedance 2.5 pass, {api_pass('sd25-720p') / hf_pass(g, 'sd25-720p'):.1f}× the {e(main_name)} credit value, and it lists no lip-sync model.</li>
<li><b>Higgsfield is not the only seller.</b> The cheapest 720p Seedance 2.5 pass with no plan is {e(payg720[0])} at {cost_money(payg720[1])}; fal, Replicate, Runway, Atlas Cloud, Magnific, Krea, WaveSpeed and Kie.ai are compared below.</li>
<li><b>Neural Frames costs more per pass but edits for you.</b> Its Autopilot prices a 3-minute Seedance 2.5 video at {NF_SONG['Seedance 2.5'][0]:,} credits ({cost_money(nf_sd_ninja)} of credits on Neural Ninja, which bills {cost_money(ninja[1])} a year).</li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Pick a plan.</b> {hf_cta}. Ultra on annual billing has the lowest cost per credit, but it bills a year up front; for one song, a month of a monthly plan or the API costs less.</li>
<li><b>Sync the vocals.</b> {hf_lipsync} shows each model's cost on the Generate button before you spend.</li>
<li><b>Skip Starter for this.</b> Higgsfield's Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>Compare per-second prices.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> and <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> list every seller we track.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

    fb_discount = " at a limited-time discount" if FREEBEAT_ON_SALE else ""
    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seller pages checked {e(CHECKED_AT)}. Higgsfield plan prices follow our price catalog. {e(sale)} Check {src(HF_PRICING, "Higgsfield pricing")} before you buy. Affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/ai-short-drama-generator-cost/")}">AI short drama cost</a> · <a href="{root("/guides/seedance-2-5-unlimited/")}">unlimited Seedance 2.5</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Higgsfield subscription: cost per 3-minute pass</h2>
<p>Credits grow in a straight line with length, so a 180-second song is 18 ten-second clips at the same rate. Seedance 2.5 bills the same with audio on or off; your song replaces the clip audio in the edit either way.</p>
{credit_table}
<p>Each plan's cost per credit, the credit value of one 180-second pass, how many full 720p Seedance 2.5 passes the monthly credits cover, and the least you pay for one pass. Credits do not roll over, and annual plans are billed 12 months at a time.</p>
{plan_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)}</p>
<p>Full passes on Higgsfield {e(main_name)}, valued at {rate_money(main_pc)} a credit:</p>
{try_table}
<p>{e(try_spend_text)}</p>
<p>A cheaper way to spend the tries: test at 480p and finish once. Three 480p Seedance 2.5 drafts of the song are {num(drafts3)} credits, so three drafts plus one 1080p pass is {num(draft_plan)} credits ({cost_money(credits_usd(g, draft_plan))} of credits), against {num(hf_credits('sd25-1080p') * 3)} credits for three 1080p passes. Redo one shot at a time: a 10-second clip at 720p is {num(shot10)} credits, not {num(hf_credits('sd25-720p'))}.</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_studio)} {src(HF_MV_DIRECTOR, "Open MV Director")} · {hf_lipsync}.</p>
<p class="small">Sources: {src(HF_MV_DIRECTOR, "MV Director")} (its FAQ: generating “consumes Higgsfield credits”, no amount given), {src(HF_MV_BLOG, "Higgsfield: best AI music video generators")} (Dec 5, 2026), {src(HF_ARTIST_BLOG, "Higgsfield: AI music video with a real artist")} (Oct 1, 2026). Read {e(CHECKED_AT)}.</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_api)}</p>
{api_table}
<p>With 3 passes at 720p, Seedance 2.5 on the API is {cost_money(api_3)} a song. Three 480p drafts plus one 1080p pass on the API is {cost_money(api_draft)}. Model list: {src(HF_API_PRICING, "Higgsfield API pricing")}.</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_sellers)}</p>
<h3>Seedance 2.5: one 180-second pass on every seller we track</h3>
<p>Each cell is the per-second rate × 180. “~” marks rates the seller labels approximate or that we convert from credits. Plan rows are credit values that assume you use every credit; the plan's bill is under its name. Rows that need an input video are left out. Sellers other than Higgsfield come from our daily price check; the Checked column is that seller's last check.</p>
{sd_table}
<h3>Kling 4.0: one 180-second pass, no input video</h3>
{k4_table}
<p class="small">Kling 4.0 rates are from our <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> seller list, read {e(k4_checked_at)}. {e(KLING_APP_NOTE)} Re-read live for this page at {e(CHECKED_AT)}: {e(RECHECKED)}.</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_comp)}</p>
<p>One 180-second pass on each seller, at its own published rate, and the least you pay for one song. Higgsfield is {e(main_name)}; Neural Frames is its yearly plans; Freebeat lists monthly plans{fb_discount}.</p>
{comp_table}
<p class="small">Neural Frames' own table shows {cost_money(NF_SONG['Seedance 2.5'][1])} (Ninja) and {cost_money(NF_SONG['Seedance 2.5'][2])} (Nirvana) for Seedance 2.5, and {cost_money(NF_SONG['Kling 4.0'][1])} and {cost_money(NF_SONG['Kling 4.0'][2])} for Kling 4.0, for “video duration only”; the figures above price every credit it lists, scene images included. Its calculator prices one render of the song and does not mention retries.</p>

<h2>{e(faqs[6][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>What this page does not cover</h2>
<p>Picture quality, making the song, editing and upscaling. Monthly billing costs more per credit: Higgsfield {e(plan_label(plan(g, 'hf-ultra-monthly')))} is {rate_money(per_credit(plan(g, 'hf-ultra-monthly')))} a credit, so a 720p Seedance 2.5 pass is {cost_money(hf_pass(g, 'sd25-720p', 'hf-ultra-monthly'))} of credits, but you can stop after one month: {cost_money(hf_spend(g, 'sd25-720p', 'hf-ultra-monthly'))} covers one pass.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
