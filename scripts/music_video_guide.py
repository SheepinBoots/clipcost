"""Guide: AI music video generator cost, a 3-minute song priced.

Imported by scripts/build_site.py. Prices a whole 3-minute (180-second) AI music video, retries
included, at every seller of every model we track, as what a buyer actually pays. The project
model (shots, hard and easy shots, tries per scenario) and the pricing live in project_cost.py,
which the short drama and film guides will share.

Prices come from data/prices.json (rows and plans, kept current by the daily check), live deal
records in data/deals.json, and the typed, quoted, dated seller lists in kling4_guide,
happywan_guide, magi2_guide and the constants below (Higgsfield web-app credits per second,
Higgsfield API rates, Krea, Neural Frames, Freebeat). A tool that publishes no price is listed as
"not published", never guessed. Tries are planning scenarios, not measured rates. The page makes no
claim about output quality.

The short drama and film guides still import some constants and helpers from here (HF_CPS,
HF_API, sd25_sellers, kling4_sellers, plan_label, sale_note); keep them until those guides move
to project_cost.
"""
import datetime
import math
from decimal import Decimal

import deal_copy
import plan_spend
import project_cost as pc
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


# ===================================================================== the page
# Everything below prices the whole project with project_cost: shots x tries, at every seller of
# every model we track, as what a buyer actually pays. The figures above (Higgsfield credits per
# second, Higgsfield API rates, Neural Frames, Freebeat, Krea) are the typed, quoted inputs; the
# short drama and film guides still read some of them.

PROJECT = pc.Project("music-video", "3-minute music video", SONG_S, hard_share="0.5", audio=False,
                     window_months=1, unit="song")
TABLE_RES = [("1080p", ["1080p"], "1080p"), ("720p", ["720p", "768p"], "720p (768p for Hailuo and MiniMax)")]
# Models people search for by name, named in the lead and takeaways.
HEADLINE_LINES = ["Seedance 2.5", "Kling 4.0", "Veo 3.1"]
LIPSYNC_PASSES = {"best": 1, "usual": 2, "expensive": 3}  # full-song lip-sync renders per scenario
OLD_PASSES = "2 to 3"  # what earlier versions of this page planned for: whole-song passes

INVIDEO_FAQ = "https://invideo.io/faq/how-many-ai-video-generations-do-you-need-to-budget-for/"
INVIDEO_QUOTE = ("Budget roughly 3 video generations per usable shot and expect about 25% of your clips to reach the final cut. "
                 "· 164 clips were generated and 41 made the cut (a 3-minute animated episode)")
INVIDEO_CHECKED = "2026-12-14"
PLAN_NOTES = {
    "Magnific": "annual plans only: Magnific's monthly plans are not in our price catalog",
    "Krea": "the Krea plans in our price catalog (Basic, Pro and Max yearly, Pro monthly)",
}


def _table(g):
    """Priced rows, cached per build (g is the build's globals)."""
    key = "_music_video_rows"
    if key not in g:
        g[key] = pc.table(g, PROJECT)
    return g[key]


def money(v):
    return float(v)


def page_date(g):
    dates = [CHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS]
    dates += [d for _, d in pc.typed_sources()]
    return max(dates)


def who(r, k, cm=None):
    """'fal', or 'Higgsfield Ultra 6K (monthly), 1st month on sale, then $250.00/mo' for a priced cell."""
    o, c = r["offer"], r[k]
    if o["kind"] == "payg":
        return o["seller"] + (" (estimated rate)" if o["approx"] else "")
    tail = ""
    if c.get("first") is not None:
        tail = ", 1st month on sale" + (f", then {cm(c['regular'])}/mo" if cm else "")
    elif c.get("annual"):
        tail = ", billed for the year"
    elif c.get("sale"):
        tail = ", sale price"
    return f"{o['seller']} {c['plan_label']}{tail}"


def _usd(r, k):
    return money(r[k]["usd"])


def _cell_money(r, k, cm):
    """'~' only on pay-as-you-go rates the seller labels approximate; a plan bill is exact."""
    approx = r["offer"]["approx"] and r["offer"]["kind"] == "payg"
    return f"{'~' if approx else ''}{cm(r[k]['usd'])}"


def _popular(rows):
    """{line: (row at 1080p or None, row at 720p or None)} for the headline models, usual case."""
    return {ln: (pc.cheapest(rows, "usual", ["1080p"], ln), pc.cheapest(rows, "usual", ["720p", "768p"], ln))
            for ln in HEADLINE_LINES}


def _range_1080(rows, k="usual"):
    per = [pc.cheapest(rows, k, ["1080p"], ln) for ln in pc.lines(rows)]
    per = [r for r in per if r]
    return min(per, key=lambda r: _usd(r, k)), max(per, key=lambda r: _usd(r, k))


def blurb(g):
    cm = g["cost_money"]
    rows = _table(g)
    lo, hi = _range_1080(rows)
    return (f"A 3-minute AI music video, with the retries it usually takes, costs {cm(_usd(lo, 'usual'))} to "
            f"{cm(_usd(hi, 'usual'))} in generation fees at 1080p, depending on the model. Every model and seller we track, "
            "priced as what you pay.")


def description(g):
    cm = g["cost_money"]
    rows = _table(g)
    lo, hi = _range_1080(rows)
    day = checked_label()
    options = [
        f"A 3-minute AI music video costs {cm(_usd(lo, 'usual'))} to {cm(_usd(hi, 'usual'))} at 1080p with usual retries, "
        f"by model, at the cheapest seller. What you pay, checked {day}.",
        f"A 3-minute AI music video costs {cm(_usd(lo, 'usual'))} to {cm(_usd(hi, 'usual'))} at 1080p with usual retries, "
        "depending on the model. Every seller compared.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root, rate_money, cost_money, outbound = g["e"], g["root"], g["rate_money"], g["cost_money"], g["outbound"]
    g["SITEMAP_LASTMOD"][PATH] = page_date(g)
    cm = lambda v: cost_money(money(v))
    P = PROJECT
    rows = _table(g)
    raw_offers = pc.all_offers(g)
    ht = {s[0]: s for s in pc.SCENARIOS}

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def details(text, url, label, when=CHECKED, prefix="Page lists"):
        return (f'<details class="src"><summary>source</summary><div class="math">'
                f'{e(prefix)}: {e(text)} {src(url, label)} · {e(when)}</div></details>')

    def num(v):
        v = float(v)
        return f"{int(v):,}" if v == int(v) else f"{v:,.2f}".rstrip("0").rstrip(".")

    def seller_link(o):
        if o["seller"].startswith("Higgsfield"):
            return g["plat_link"](o["seller"], o["url"])
        return src(o["url"], o["seller"]) if o["url"] else e(o["seller"])

    def W(r, k):
        return who(r, k, cm)

    def fig(r, k="usual"):
        aff = " (affiliate link)" if r["offer"]["seller"].startswith("Higgsfield") else ""
        return f"{_cell_money(r, k, cm)} with {r['offer']['line']} on {W(r, k)}{aff}"

    # ---------------------------------------------------------- sale notes
    sale_bits = []
    main_sale = sale_note(plan(g, HF_MAIN))
    if main_sale:
        sale_bits.append(main_sale)
    deal_ends = sorted({(d.get("end"), bool(d.get("end_is_estimate"))) for d in pc._live_hf_deals(g) if d.get("end")})
    if deal_ends:
        end, est = deal_ends[0]
        sale_bits.append(f"Higgsfield's first-month prices, and its Ultra 6K and 9K sale prices, are due to end "
                         f"{timefmt.day_label(end)}{' (estimated)' if est else ''}; after that this page uses the regular prices.")
    sale_text = " ".join(sale_bits)

    # ---------------------------------------------------------- headline figures
    lo = {res: {k: pc.cheapest(rows, k, rs) for k in pc.SCENARIO_KEYS} for res, rs, _ in TABLE_RES}
    lo_plan = pc.cheapest(rows, "usual", ["1080p"], kind="plan")
    payg_u = pc.cheapest(rows, "usual", ["1080p"], kind="payg")
    pop = _popular(rows)
    gens = {k: P.generations(k) for k in pc.SCENARIO_KEYS}
    secs = {k: gens[k] * pc.CLIP_S for k in pc.SCENARIO_KEYS}
    lo1080, hi1080 = _range_1080(rows)
    u1080, u720 = lo["1080p"]["usual"], lo["720p"]["usual"]

    def pop_text(ln):
        r1, r7 = pop[ln]
        bits = []
        if r7:
            bits.append(f"{_cell_money(r7, 'usual', cm)} at {r7['offer']['res_label']} ({W(r7, 'usual')})")
        if r1:
            bits.append(f"{_cell_money(r1, 'usual', cm)} at 1080p ({W(r1, 'usual')})")
        return f"{ln} " + " or ".join(bits) if bits else ""

    pop_all = "; ".join(t for t in (pop_text(ln) for ln in HEADLINE_LINES) if t)
    lead = (
        f"With the retries it usually takes, a 3-minute AI music video costs {_cell_money(lo1080, 'usual', cm)} to "
        f"{_cell_money(hi1080, 'usual', cm)} in generation fees at 1080p, depending on the model, at the cheapest seller of each. "
        f"The popular models: {pop_all}. "
        "Most of the cheapest routes are pay-as-you-go APIs, which give you clips, not a finished video: you cut them to the song yourself. "
        f"Prices checked {checked_label()}."
    )

    # ---------------------------------------------------------- scenario tables
    def scen_table(res_key, rs, label):
        per_line = []
        for ln in pc.lines(rows):
            cells = {k: pc.cheapest(rows, k, rs, ln) for k in pc.SCENARIO_KEYS}
            if all(c is None for c in cells.values()):
                continue
            per_line.append((ln, cells))
        per_line.sort(key=lambda t: (t[1]["usual"] is None, _usd(t[1]["usual"], "usual") if t[1]["usual"] else 0, t[0]))
        body = ""
        for ln, cells in per_line:
            tds = ""
            for k in pc.SCENARIO_KEYS:
                r = cells[k]
                if r is None:
                    tds += '<td class="num">no seller we track can supply it within a month</td>'
                    continue
                tds += f'<td class="num">{_cell_money(r, k, cm)}<span class="assume">{e(W(r, k))}</span></td>'
            body += f"<tr><td>{e(ln)}</td>{tds}</tr>"
        shown = {t[0] for t in per_line}
        why = {}
        for r in rows:
            o = r["offer"]
            if o["line"] in shown:
                continue
            if o["res"] in rs and o["legacy"]:
                why.setdefault(o["line"], "older version")
            elif o["res"] is None:
                why.setdefault(o["line"], "resolution not stated")
            elif o["res"] in rs and not o["rank"]:
                why.setdefault(o["line"], (o.get("note") or "not ranked").split(",")[0])
        absent = [ln for ln in pc.lines(rows) if ln not in shown and ln not in why]
        notes = []
        if why:
            notes.append("Not ranked here: " + "; ".join(f"{ln} ({w})" for ln, w in sorted(why.items()))
                         + ". Their prices are in the per-model tables below.")
        if absent:
            notes.append(f"Not sold at {res_key} by any seller we track: {', '.join(absent)}.")
        miss = "".join(f'<p class="small">{e(n)}</p>' for n in notes)
        return (f'<div class="tblwrap"><table id="scenarios-{res_key}"><thead><tr><th>Model</th>'
                + "".join(f"<th>{e(pc.SCENARIO_LABEL[k])}</th>" for k in pc.SCENARIO_KEYS)
                + f"</tr></thead><tbody>{body}</tbody></table></div>{miss}")

    tables_html = "".join(f"<h3>At {e(label)}</h3>" + scen_table(res_key, rs, label) for res_key, rs, label in TABLE_RES)

    # ---------------------------------------------------------- assumptions
    assume_rows = (
        f"<tr><td>Finished length</td><td>{SONG_S} seconds</td></tr>"
        f"<tr><td>Footage generated</td><td>{pc.TRIM}× the finished length, because you trim every clip in the edit</td></tr>"
        f"<tr><td>Length of each generation</td><td>{pc.CLIP_S} seconds, raised to a seller's minimum or next allowed length where it states one</td></tr>"
        f"<tr><td>Shots</td><td>{P.shots} ({SONG_S} × {pc.TRIM} ÷ {pc.CLIP_S}, rounded up)</td></tr>"
        f"<tr><td>Hard shots</td><td>{P.hard} (half): {e(pc.HARD_SHOTS)}</td></tr>"
        f"<tr><td>Easy shots</td><td>{P.easy}: {e(pc.EASY_SHOTS)}</td></tr>"
        + "".join(f"<tr><td>{e(pc.SCENARIO_LABEL[k])}</td><td>{ht[k][2]} tries per hard shot, {ht[k][3]} per easy shot: "
                  f"{gens[k]} generations, {secs[k]:,} seconds billed (about {num(round(P.multiplier(k), 2))} tries per shot)</td></tr>"
                  for k in pc.SCENARIO_KEYS)
        + "<tr><td>Sound</td><td>Off where a seller prices it separately: your song is the soundtrack</td></tr>"
        "<tr><td>Subscriptions</td><td>The credits must come within one month of billing (finish the video in a month); "
        "annual plans are billed for the whole year</td></tr>"
    )
    assume_table = f'<div class="tblwrap fit"><table id="assumptions"><tbody>{assume_rows}</tbody></table></div>'

    a_tries = (
        "No seller publishes a retry rate, so these are planning scenarios, not measurements. We split the song into hard shots "
        f"({pc.HARD_SHOTS}) and easy shots ({pc.EASY_SHOTS}). The best case is {ht['best'][2]} tries per hard shot and "
        f"{ht['best'][3]} per easy shot, the usual case {ht['usual'][2]} and {ht['usual'][3]}, the expensive case "
        f"{ht['expensive'][2]} and {ht['expensive'][3]}. That is {gens['best']}, {gens['usual']} and {gens['expensive']} "
        f"generations for {P.shots} shots, or about {num(round(P.multiplier('usual') * pc.TRIM, 1))} times the song's length "
        f"in the usual case. Earlier versions of this page planned on {OLD_PASSES} passes of the whole song; counting tries per "
        "shot, and the footage you trim away, comes out higher. For comparison, invideo, which sells AI video credits, tells "
        "buyers to budget about 3 generations per usable shot and reports a 3-minute animated episode where 41 of 164 "
        "generated clips made the cut, about 4 per clip."
    )

    # ---------------------------------------------------------- plan vs pay as you go
    ultra_a_raw, ultra_m = plan(g, "hf-ultra-annual"), pc.effective_plan(g, plan(g, "hf-ultra-monthly"))
    ultra_a = pc.effective_plan(g, ultra_a_raw)
    monthly = Decimal(str(ultra_m["usd_month"]))
    annual_bill = Decimal(str(ultra_a["usd_month"])) * 12
    breakeven = math.ceil(annual_bill / monthly)
    reg = ((ultra_a.get("sale") or {}).get("regular") or {}).get("usd_month")
    be_regular = ""
    if reg:
        be_reg = math.ceil(Decimal(str(reg)) * 12 / monthly)
        be_regular = (f" At the regular annual price ({cm(Decimal(str(reg)) * 12)} a year) it is about {be_reg} videos.")
    a_plan = (
        "For one music video, usually pay as you go. A subscription bills whole months, annual plans bill the whole year up "
        "front, and unused Higgsfield and Krea credits do not roll over. "
        + (f"In the usual case at 1080p, the cheapest pay-as-you-go route is {fig(payg_u)}, and the cheapest subscription route "
           f"is {fig(lo_plan)}. " if payg_u and lo_plan else "")
        + f"An annual plan pays off only if you make several videos a year: Higgsfield {plan_label(ultra_a)} is billed "
        f"{cm(annual_bill)} for the year, against {cm(monthly)} for one month of {plan_label(ultra_m)}, so annual is cheaper from "
        f"about {breakeven} videos a year that each fit in one month's {ultra_m['credits_month']:,} credits.{be_regular}"
    )

    # ---------------------------------------------------------- ways to spend less
    tactics = []
    audio_pairs = {}
    for o in raw_offers:
        if o["kind"] != "payg" or o.get("audio") is None or o["legacy"]:
            continue
        audio_pairs.setdefault((o["line"], o["seller"], o["res_label"]), {})[o["audio"]] = o
    audio_lines, seen_a = [], set()
    for (ln, seller, res), d in sorted(audio_pairs.items(), key=lambda kv: (pc.RES_ORDER.get(kv[1].get(False, kv[1].get(True))["res"], 9), kv[0])):
        if True in d and False in d and d[False]["res"] is not None and (ln, seller) not in seen_a:
            on = pc.price(g, P, d[True], "usual")["usd"]
            off = pc.price(g, P, d[False], "usual")["usd"]
            if off < on:
                seen_a.add((ln, seller))
                audio_lines.append(f"{ln} on {seller} ({res}): {cm(off)} with sound off, {cm(on)} with it on")
    if audio_lines:
        tactics.append(("Generate without sound where it costs extra",
                        "Your song is the soundtrack, so you do not need generated sound. Some sellers charge less without it "
                        "(usual case): " + "; ".join(audio_lines[:4]) + ". The tables above already use the sound-off price "
                        "where a seller lists one. Seedance 2.5 on Higgsfield costs the same either way."))
    by = {}
    for o in raw_offers:
        if o["kind"] == "payg" and o["rank"] and o["res"] in ("480p", "1080p") and o.get("audio") in (None, False):
            by.setdefault((o["line"], o["seller"]), {})[o["res"]] = o
    hard_tests = ht["usual"][2] - 2
    best_low = {}
    for (ln, seller), d in by.items():
        if "480p" in d and "1080p" in d:
            lo_r, hi_r = d["480p"]["rate"], d["1080p"]["rate"]
            full = Decimal(gens["usual"] * pc.CLIP_S) * hi_r
            mixed = (Decimal(P.hard * hard_tests * pc.CLIP_S) * lo_r
                     + Decimal((P.hard * 2 + P.easy * ht["usual"][3]) * pc.CLIP_S) * hi_r)
            if mixed < full and (ln not in best_low or mixed < best_low[ln][4]):
                best_low[ln] = (full - mixed, ln, seller, full, mixed)
    low_lines = sorted(best_low.values(), key=lambda t: (t[1] not in HEADLINE_LINES, -t[0], t[1]))[:4]
    if low_lines:
        tactics.append(("Try hard shots at 480p, then make the keepers at 1080p",
                        f"In the usual case each hard shot takes {ht['usual'][2]} tries. If the first {hard_tests} are 480p tests of the "
                        "prompt and only the last 2 are at 1080p (a new 1080p generation is a new take, so plan on 2), the usual case "
                        "costs: " + "; ".join(f"{ln} on {seller}: {cm(mixed)} instead of {cm(full)}" for _, ln, seller, full, mixed in low_lines)
                        + ". We compare price, not picture: check that your 480p tests tell you what you need."))
    sd_payg = pc.cheapest(rows, "usual", ["1080p"], "Seedance 2.5", kind="payg")
    if sd_payg:
        per = (ht["usual"][2] - ht["usual"][3]) * pc.CLIP_S
        tactics.append(("Swap some close-ups for wide shots",
                        f"Each hard shot you turn into an easy one saves {ht['usual'][2] - ht['usual'][3]} generations in the usual case, "
                        f"{per} seconds of footage: {cm(Decimal(per) * sd_payg['offer']['rate'])} with Seedance 2.5 at 1080p on "
                        f"{sd_payg['offer']['seller']}."))
    tactics.append(("Redo one shot, not the whole song",
                    f"Regenerate only the {pc.CLIP_S}-second clip that failed. Every figure on this page assumes you do; "
                    f"generating all {SONG_S} seconds again costs {SONG_S // pc.CLIP_S} times as much as one shot."))
    tactics.append(("Buy a year only if you will use it",
                    f"Higgsfield {plan_label(ultra_a)} is cheaper than {plan_label(ultra_m)} from about {breakeven} videos a year."
                    f"{be_regular} For one video, a monthly plan or pay as you go costs less."))
    tactics_html = "".join(f"<h3>{e(t)}</h3><p>{e(b)}</p>" for t, b in tactics)

    # ---------------------------------------------------------- lip sync
    lip_offer = {"family": "Higgsfield", "plan_ids": list(HF_PLAN_IDS), "kind": "plan"}
    lip = {}
    for k in pc.SCENARIO_KEYS:
        credits = Decimal(str(lipsync_credits())) * LIPSYNC_PASSES[k]
        best = None
        for ch in pc.plan_choices(g, lip_offer):
            c = pc.plan_cost(ch, "Higgsfield", credits, P.window)
            if c and (best is None or c[0] < best[0]):
                best = (c[0], ch["plan"]["plan"], ch["first"], Decimal(str(ch["plan"]["usd_month"])))
        lip[k] = (credits, best)
    lip_bits = []
    for k in pc.SCENARIO_KEYS:
        b = lip[k][1]
        if b:
            bit = f"{cm(b[0])} ({b[1]}{', 1st month on sale, then ' + cm(b[3]) + '/mo' if b[2] is not None else ''})"
            if bit not in lip_bits:
                lip_bits.append(bit)
    lip_pay = (lip_bits[0] + " in every scenario") if len(lip_bits) == 1 else "; ".join(lip_bits)
    lip_text = (
        f"Lip-syncing the vocals is a separate step. Higgsfield says its Kling Avatars 2.0 lip-syncs {HF_LIPSYNC_SECONDS} seconds of "
        f"audio for {HF_LIPSYNC_CREDITS} credits, so the whole song is {num(lipsync_credits())} credits a render. With "
        + ", ".join(f"{LIPSYNC_PASSES[k]} render{'s' if LIPSYNC_PASSES[k] > 1 else ''} ({pc.SCENARIO_LABEL[k].lower()})" for k in pc.SCENARIO_KEYS)
        + f", that is {num(lip['best'][0])} to {num(lip['expensive'][0])} credits. If your footage is on a Higgsfield plan, "
        "they come out of the same credits. Bought on their own, on Plus or Ultra (Starter lists Seedance 2.0 models only, "
        "so we leave it out), the least you pay is " + lip_pay + ". Higgsfield's API pricing page lists no lip-sync model."
    )

    # ---------------------------------------------------------- music video tools
    nf_rows = ""
    for model in ("Seedance 2.5", "Kling 4.0"):
        credits, d_ninja, d_nirvana = NF_SONG[model]
        fits = [(year, name) for name, year, cmon in NF_PLANS if credits <= cmon]
        least = min(fits) if fits else None
        nf_rows += (f"<tr><td>{src(NF_PRICING, 'Neural Frames Autopilot')} ({e(model)})</td><td class=\"num\">{credits:,}</td>"
                    f'<td class="num">{cost_money(d_ninja)}<span class="assume">its own figure, Neural Ninja yearly</span></td>'
                    + (f'<td class="num">{cost_money(least[0])}<span class="assume">{e(least[1])}, billed for the year</span></td>'
                       if least else '<td class="num">more than a month of its largest plan</td>')
                    + "</tr>")
    tools_table = (
        '<div class="tblwrap"><table id="music-video-tools-table"><thead><tr><th>Tool</th><th>Credits, one render of the song</th>'
        "<th>Credit value</th><th>Least you pay</th></tr></thead>"
        f"<tbody>{nf_rows}</tbody></table></div>"
        f'<p class="small">Neural Frames does not state the resolution, and its price includes the automatic edit. Its calculator '
        "prices one render of the song and does not mention retries; a second full render costs the same again. "
        f'{details(NF_QUOTE, NF_PRICING, "Neural Frames pricing")}</p>'
    )
    fb_ult = FREEBEAT_PLANS[1]
    a_studio = (
        "Yes. Higgsfield says its MV Director takes a song (MP3, WAV or M4A) and 1 to 4 photos, reads the BPM and sections, keeps "
        "the same face in every shot, writes a shot plan, cuts on the beat, lip-syncs the vocals and exports one MP4. It uses "
        "Higgsfield credits, but Higgsfield does not publish a price per video, so we cannot price it here."
    )
    a_tools = (
        "Yes. Neural Frames' Autopilot builds a full music video from your song and publishes what one render costs: "
        f"{NF_SONG['Seedance 2.5'][0]:,} credits with Seedance 2.5 and {NF_SONG['Kling 4.0'][0]:,} with Kling 4.0. Its plans are "
        "billed a year at a time. Freebeat sells an AI music video generator too; it lists lip sync at "
        f"{FREEBEAT_LIPSYNC_CPS} credits a second, which is {cost_money(freebeat_lipsync(fb_ult))} of credits for 180 seconds on "
        f"{fb_ult[0]} ({cost_money(fb_ult[1])} a month), but publishes no price per video."
    )
    a_sellers = (
        "Yes. Each model is sold by several sellers: API sellers such as fal, Replicate, Runway, Atlas Cloud, WaveSpeed, Kie.ai, "
        "xAI and Google, and apps with plans such as Higgsfield, Magnific and Krea. The per-model tables below list every seller "
        "we track. None of the API sellers is a music video tool: you get clips and cut them to the song yourself."
    )

    # ---------------------------------------------------------- every seller
    by_line = {}
    for r in rows:
        by_line.setdefault(r["offer"]["line"], []).append(r)
    order = sorted(by_line, key=lambda ln: (pc.cheapest(rows, "usual", ["720p", "768p", "1080p"], ln) is None,
                                             _usd(pc.cheapest(rows, "usual", ["720p", "768p", "1080p"], ln), "usual")
                                             if pc.cheapest(rows, "usual", ["720p", "768p", "1080p"], ln) else 0, ln))
    detail_html = ""
    for ln in order:
        rs = sorted(by_line[ln], key=lambda r: (pc.RES_ORDER.get(r["offer"]["res"], 9), r["offer"]["res_label"],
                                               _usd(r, "usual") if r["usual"] else 9e9, r["offer"]["seller"]))
        trs = ""
        for r in rs:
            o = r["offer"]
            rate = (f"{'~' if o['approx'] else ''}{rate_money(money(o['rate']))}/s" if o["kind"] == "payg"
                    else f"{num(o['cps'])} credits/s on plans")
            notes = []
            if o.get("audio") is not None:
                notes.append(f"sound {'on' if o['audio'] else 'off'}")
            if o["legacy"]:
                notes.append("older version, not ranked")
            if o["res"] is None:
                notes.append("resolution not stated, not ranked")
            if o.get("note") and (not o["rank"] and not o["legacy"] and o["res"] is not None or "sound:" in o["note"]):
                notes.append(o["note"].strip("; "))
            if o["kind"] == "plan" and o.get("family") in PLAN_NOTES:
                notes.append(PLAN_NOTES[o["family"]])
            note = f'<br><span class="small">{e("; ".join(notes))}</span>' if notes else ""
            order_k = ["usual", "best", "expensive"]
            cells = "".join(
                (f'<td class="num">{_cell_money(r, k, cm)}'
                 + (f'<span class="assume">{e(W(r, k))}</span>' if o["kind"] == "plan" else "") + "</td>")
                if r[k] else '<td class="num">not within a month</td>' for k in order_k)
            quote = o.get("quote") or ""
            srcbit = details(quote, o["url"], o["seller"], o.get("checked") or CHECKED) if quote and o["url"] else ""
            trs += (f"<tr><td>{seller_link(o)}{note}</td><td>{e(o['res_label'])}</td>{cells}"
                    f'<td class="num">{e(rate)}</td><td>{srcbit}</td></tr>')
        c = pc.cheapest(rows, "usual", ["720p", "768p", "1080p"], ln)
        summary = (f"{ln}: {len(rs)} price{'s' if len(rs) != 1 else ''}"
                   + (f", usual case from {_cell_money(c, 'usual', cm)} ({c['offer']['res_label']})" if c else ""))
        detail_html += (
            f'<details class="more"><summary>{e(summary)}</summary><div class="tblwrap"><table>'
            "<thead><tr><th>Seller</th><th>Res.</th><th>Usual</th><th>Best</th><th>Expensive</th><th>Price</th>"
            f"<th>Source</th></tr></thead><tbody>{trs}</tbody></table></div></details>"
        )

    # ---------------------------------------------------------- text blocks
    model_rank = sorted((_usd(r, "usual"), ln, r) for ln in pc.lines(rows)
                        for r in [pc.cheapest(rows, "usual", ["1080p"], ln)] if r)
    a1 = (
        f"With usual retries ({gens['usual']} generations of {pc.CLIP_S} seconds for {P.shots} shots), it costs "
        f"{_cell_money(lo1080, 'usual', cm)} to {_cell_money(hi1080, 'usual', cm)} at 1080p, depending on the model, at the "
        f"cheapest seller of each: from {lo1080['offer']['line']} on {W(lo1080, 'usual')} to {hi1080['offer']['line']} on "
        f"{W(hi1080, 'usual')}. The cheapest 720p route is {fig(u720)}. The popular models: {pop_all}."
    )
    a_models = (
        "At 1080p in the usual case, the cheapest models are "
        + "; ".join(f"{ln} ({_cell_money(r, 'usual', cm)} on {W(r, 'usual')})" for _, ln, r in model_rank[:3])
        + f". The most expensive is {model_rank[-1][1]} ({_cell_money(model_rank[-1][2], 'usual', cm)}). "
        "This ranks price only, not what each model produces."
    )
    a_how = (
        f"A music video here is {SONG_S} seconds of finished footage. We turn it into {P.shots} shots of {pc.CLIP_S} seconds "
        f"(generating {pc.TRIM}× what the edit keeps), split them into hard and easy shots, and multiply by the tries per shot "
        "in each scenario. Pay-as-you-go prices are generations × seconds × the seller's rate. Subscription prices are what you "
        "are billed to get those credits within one month: whole months, annual plans for the whole year, no rollover, across "
        "every tier that sells the model, including first-month and sale prices while they last. Credits a seller quotes per 2, "
        "4 or 6 seconds are prorated per second. Sound is off where it is priced separately. Prices come from our daily-checked "
        "price catalog and, for Kling 4.0, HappyWan, MAGI-2 and Higgsfield's web-app credits, from the seller pages quoted on "
        "our cheapest-seller guides, each with the date it was read. Song creation, editing and upscaling are not included. "
        "The full method is on the about page."
    )
    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI music video take?", a_tries),
        ("Is a subscription or pay as you go cheaper for one music video?", a_plan),
        ("Which AI video model is cheapest for a music video?", a_models),
        ("Does Higgsfield have a music video generator?", a_studio),
        ("Do other tools have an AI music video generator?", a_tools),
        ("Where else can I generate the footage?", a_sellers),
        ("How do we calculate this?", a_how),
    ]

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>Usual case at 1080p: {e(_cell_money(lo1080, 'usual', cm))} to {e(_cell_money(hi1080, 'usual', cm))}</b>, depending on the model. The cheapest 720p route is {e(fig(u720))}.</li>
<li><b>Retries are most of the bill.</b> The usual case is {gens['usual']} generations for {P.shots} shots, about {num(round(P.multiplier('usual'), 1))} tries per shot.</li>
<li><b>For one video, pay as you go usually wins.</b> Plans bill whole months or a year up front.</li>
<li><b>Higgsfield's sale prices end soon.</b> Cells marked “sale price” or “1st month on sale” go back to the regular price after the sale.</li>
<li><b>Lip sync adds {num(lip['best'][0])} to {num(lip['expensive'][0])} Higgsfield credits.</b></li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Price your own song.</b> Change the length and tries in the <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a> calculator.</li>
<li><b>Compare one model in depth.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> · <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> · <a href="{root("/guides/cheapest-happywan/")}">cheapest HappyWan</a> · <a href="{root("/guides/cheapest-magi-2/")}">cheapest MAGI-2</a>.</li>
<li><b>Check Higgsfield's plans.</b> {src(HF_PRICING, "See Higgsfield plans")}. Its Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Prices follow our daily price check; Kling 4.0, HappyWan, MAGI-2 and Higgsfield web-app credits were read on the dates in each source note. {e(sale_text)} Higgsfield links are affiliate links; affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/ai-short-drama-generator-cost/")}">AI short drama cost</a> · <a href="{root("/guides/ai-movie-generator-cost/")}">AI film cost</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>
<p>Each cell is the least you pay for that model in that scenario, at the seller and plan named under it. “~” marks a rate the seller labels approximate.</p>
{tables_html}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)} {src(INVIDEO_FAQ, "invideo")} <span class="small">(read {e(timefmt.day_label(INVIDEO_CHECKED))})</span></p>
{assume_table}

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_plan)}</p>

<h2>Ways to spend less on a music video</h2>
{tactics_html}

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_models)}</p>

<h2>Lip sync for the vocals</h2>
<p>{e(lip_text)} {src(HF_MV_BLOG, "Higgsfield, Dec 5, 2026")} · {src(HF_LIPSYNC, "Higgsfield Lipsync Studio")}</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_studio)} {src(HF_MV_BLOG, "Higgsfield's guide to MV Director and other music video generators")}</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_tools)} {src(FREEBEAT_PRICING, "Freebeat pricing")}</p>
{tools_table}

<h2>{e(faqs[6][0])}</h2>
<p>{e(a_sellers)}</p>
<p>All {len(rows)} prices behind the tables above, by model. Open a model to see each seller's rate and what a 3-minute music video costs there in each scenario.</p>
{detail_html}

<h2>What this page does not cover</h2>
<p>Picture quality, making the song, editing, upscaling, and video-to-video or reference-video modes, which several sellers bill at a higher rate. Credit top-up packs are left out because the sellers we price publish no pack prices for them.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
