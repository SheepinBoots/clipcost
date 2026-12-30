"""Guide: The cheapest way to use Meta Muse Video 2.

Imported by scripts/build_site.py. Built on the layout of the cheapest Kling 4.5 guide.
Muse Video 2 launched on December 16, 2026 and is not in the VidFare catalog, so every figure
below is a vendor-page fact typed in from the page named next to it, with the date it was read.
Muse Video 2 makes 4 to 30 second clips at 720p only, always with sound, so there is one rate
per seller. Editing or continuing a clip also bills the seconds of input video, so the guide
prices an edit separately. The two time-limited promos (fal's 50% off, Higgsfield's "up to 64% off
Muse") are existing deal records in data/deals.json: their text drops off the page once the deal
may have ended. Neither page states a discounted per-second rate, so no rate is discounted here.
Higgsfield extras that come from its winter plan sale (free Muse usage, first-month prices, the
larger Ultra plans' sale prices) are shown only while the catalog's Higgsfield plan sale is live.
"""
import magi2_guide
import timefmt
import typed_sales

PATH = "/guides/cheapest-muse-video-2/"
LABEL = "Cheapest Muse Video 2"
PHRASE = "The cheapest way to use Meta Muse Video 2"
QUESTION = "What is the cheapest way to use Muse Video 2?"

CHECKED = "2026-12-17"
CHECKED_AT = "Dec 17, 2026, 1:05 PM ET (10:05 AM PT)"
LAUNCHED = "December 16, 2026"
MIN_S, MAX_S = 4, 30
CLIP_S = 10  # the length each table prices besides a full clip
RES = "720p"

META = "https://dev.meta.ai/models/muse-video"
FAL = "https://fal.ai/models/meta/muse-video-2/text-to-video"
FAL_EDIT = "https://fal.ai/models/meta/muse-video-2/video-to-video"
FAL_CONTINUE = "https://fal.ai/models/meta/muse-video-2/continue-video"
RUNWAY = "https://dev.runway.com/pricing"
OPENROUTER = "https://openrouter.ai/meta/muse-video-2"
KREA = "https://www.krea.ai/app/api/pricing"
KREA_MODEL = "https://www.krea.ai/models/muse-video-2"
WAVE = "https://wavespeed.ai/models/meta/muse-video-2/text-to-video"
WAVE_EDIT = "https://wavespeed.ai/models/meta/muse-video-2/video-edit"
HF_PLANS = "https://higgsfield.ai/pricing"
HF_PLANS_MD = "https://higgsfield.ai/pricing.md"
HF_BLOG = "https://higgsfield.ai/blog/best-ways-to-access-meta-muse"
HF_API = "https://open.higgsfield.ai/pricing"
MUSE_SUBS = "https://www.meta.com/help/subscriptions/1021145227643680/"

FAL_DEAL = "fal-muse-video-2-50"
HF_DEAL = "hf-winter-gen-discounts-dec21"
HF_SALE_PLAN = "hf-ultra-annual"  # its sale record is the Higgsfield winter plan sale

# Dollars per second of 720p output with sound, as each page states it.
# input = dollars per second of input video when you edit or continue a clip;
# None = the page states no input charge, so the guide does not price an edit there.
ROWS = [
    {"platform": "Meta Model API (official)", "url": META, "usd": 0.08, "input": 0.08,
     "variant": "muse-video-2.0; text, image, audio or video in",
     "quote": "Models and pricing · Model: muse-video-2.0 · Input: $0.08/sec · Output: $0.08/sec"},
    {"platform": "fal", "url": FAL, "usd": 0.08, "input": 0.08,
     "variant": "Text, image or reference to video; edit; continue",
     "quote": "Your request will cost $0.08 per second of video generated. A 5-second video will cost $0.40"},
    {"platform": "Krea API", "url": KREA, "usd": 0.08, "input": 0.08,
     "variant": "Pay as you go",
     "quote": "Muse Video 2 · Krea: $0.08 / s. Model page: “Krea charges $0.08 per second of video generated, audio included, "
              "so a 10-second clip is $0.80. Edits also charge $0.08 per second of input video, with the combined input "
              "length rounded up to the next whole second.”"},
    {"platform": "OpenRouter", "url": OPENROUTER, "usd": 0.08, "input": 0.08,
     "variant": "Served by Meta, no routing",
     "quote": "Provider: Meta · Video Output (720p) /sec $0.08 · Video Input /sec $0.08"},
    {"platform": "Runway Dev API", "url": RUNWAY, "usd": 0.08, "input": None,
     "variant": "Pay as you go, 1 credit = $0.01",
     "quote": "Muse Video 2 · Meta · $0.08 per second · 8 credits per second"},
    {"platform": "WaveSpeed", "url": WAVE, "usd": 0.09, "input": 0.09,
     "variant": "Text, image or reference to video; edit; extend",
     "quote": "Pricing is based on the selected duration of the generated video. 5 s $0.45 · 10 s $0.90 · 20 s $1.80 · 30 s $2.70. "
              "Video edit: “The source and the edited clip are each billed for the same duration”"},
    {"platform": "loopling", "url": "https://loopling.ai/developers/pricing", "checked": "2026-12-28",
     "usd": typed_sales.figures("loopling-muse-video-2-jan1")["usd"], "input": None,
     "variant": "Text, first frame or references",
     "quote": "Muse Video 2 · Text · First frame · References 4–30 s Not offered $0.0616/s"},
    {"platform": "MartLLM", "url": "https://martllm.com/models/meta-llama/muse-video-2", "checked": "2026-12-28",
     "usd": 0.0137, "input": None,
     "variant": "Marketplace; cheapest current offer, 720p",
     "quote": "Muse Video 2 API costs $0.0137 / sec on MartLLM"},
    {"platform": "GenMagic", "url": "https://genmagic.co/api/v1/models?category=video", "checked": "2026-12-29",
     "usd": 0.045, "input": None,
     "variant": "Text to video; audio always included",
     "quote": "\"id\":\"meta/muse-video-2\" … \"audio_always\":true … \"usd_per_second\":{\"720p\":0.045}"},
]

FAL_EDIT_QUOTE = "Your request will cost $0.08 per second of input video processed, plus $0.08 per second of video generated."
WAVE_EDIT_QUOTE = "For a 5-second source, you pay for 5 seconds of input and 5 seconds of output."

# Higgsfield web app: standard rate from Higgsfield's own Muse post (its pricing page's credit
# table does not list Muse yet). Promotional discounts are excluded from that figure.
HF_CREDITS_PER_S = 2.75
HF_CREDIT_QUOTE = "Muse Video 2.0 costs 2.75 credits per second, or 13.75 credits for a five-second clip."
HF_FREE_QUOTE = "7 days of free Muse Video"
HF_FREE_BANNER = "Get up to 69% OFF plans with Muse free usage for 7 days and 7-day unlimited models"
HF_FREE_LIMITS = [("Starter", "2×"), ("Plus", "4×"), ("Ultra", "6×")]
HF_FREE_WHERE = "Unlimited access and free generations are not available in MCP/CLI, Canvas, or Supercomputer."
# Prices on higgsfield.ai/pricing.md during the winter plan sale that are not catalog plans.
HF_FIRST_MONTH = [("Plus", 47, 59, 1200), ("Ultra 3K", 79, 129, 3000)]  # first month, then, credits
HF_BIG_ULTRA = [("Ultra 6K", 80, 6000), ("Ultra 9K", 115, 9000)]  # annual $/mo, credits

# Meta's Muse app (muse.ai): free with a usage limit; paid plans raise a weekly token allowance.
MUSE_FREE_QUOTE = "Muse is available for free with a usage limit."
MUSE_LIMITED = "Muse and Muse subscriptions are in limited testing and aren't available in all locations yet."
MUSE_PLANS = [("Power", 20, "500M Muse tokens per week"), ("Max", 100, "3B Muse tokens per week")]

# Checked, but no Muse Video 2 price shown.
NOT_LISTED = [
    ("Higgsfield API", HF_API, "its API price list (41 models) does not include Muse Video 2"),
    ("Muse Code plans", META, "Meta's Muse Video 2 page sells Muse Code plans from $5 a month, but their listed models are "
                              "Muse Spark, Muse Wonder and Muse Image, not Muse Video"),
    ("Adobe Firefly", META, "Meta's page quotes Adobe saying Muse Video 2 is coming “soon”"),
]


def join(names):
    names = list(names)
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def checked_label():
    return timefmt.day_label(CHECKED)


def cheapest(rows=None):
    return min(rows or ROWS, key=lambda r: (r["usd"], r["platform"].lower()))


def ties(value, rows=None):
    return [r["platform"] for r in sorted(rows or ROWS, key=lambda r: r["platform"].lower())
            if round(r["usd"], 4) == round(value, 4)]


def edit_cost(row, secs=CLIP_S):
    """Editing a `secs`-second clip into a `secs`-second result: input seconds plus output seconds."""
    if row.get("input") is None:
        return None
    return row["input"] * secs + row["usd"] * secs


def meta_row():
    return next(r for r in ROWS if r["platform"].startswith("Meta Model API"))


def plan_rows(g):
    """Higgsfield plans from data/prices.json (an ended sale falls back to its regular price)."""
    out = []
    for p in magi2_guide.hf_plans(g):
        out.append({"platform": "Higgsfield", "plan": p["name"], "url": HF_PLANS, "sale": p["sale"],
                    "regular": p["regular"], "usd_month": p["usd_month"], "credits": p["credits"], "bill": p["bill"],
                    # usd × cps / credits keeps exact halves for half-up rounding.
                    "usd": p["usd_month"] * HF_CREDITS_PER_S / p["credits"]})
    return out


def best_plan(g):
    return min(plan_rows(g), key=lambda r: r["usd"])


def hf_sale(g):
    """The Higgsfield winter plan sale record while it is live, else None."""
    return next((p["sale"] for p in magi2_guide.hf_plans(g) if p["id"] == HF_SALE_PLAN and p["sale"]), None)


def _deal(g, deal_id):
    """The deal record while it is live, else None. A date-only end is treated as the start of that
    day, so the page never says a promotion is running after it may have ended."""
    d = g["DEAL_BY_ID"].get(deal_id)
    if not d or not g["dealmod"].is_current(d, g["TODAY"]):
        return None
    if not d.get("ends_at") and d.get("end") and d["end"] <= g["TODAY"]:
        return None
    return d


def _plan_rate(g, r):
    rm = g["rate_money"]
    text = f"{r['plan']} at {rm(r['usd'])}/s ({r['bill']}"
    if r["sale"]:
        text += f"; a sale price until about {timefmt.et_pt(r['sale']['ends_at'])}"
        if r["regular"]:
            text += f", {rm(r['regular'] * HF_CREDITS_PER_S / r['credits'])}/s at the price before the sale"
    return text + ")"


def blurb(g):
    b, bp, rm = cheapest(), best_plan(g), g["rate_money"]
    text = (f"Muse Video 2 costs from {rm(b['usd'])}/s at {RES} with sound, pay as you go "
            f"({g['cost_money'](b['usd'] * MAX_S)} for a full {MAX_S}-second clip). ")
    if bp["usd"] < b["usd"]:
        text += f"A Higgsfield plan goes lower if every credit is used: {_plan_rate(g, bp)}."
    else:
        text += f"No Higgsfield plan beats that; the lowest is {rm(bp['usd'])}/s on {bp['plan']}, if every credit is used."
    return text


def description(g):
    b, rm = cheapest(), g["rate_money"]
    options = [
        f"Meta Muse Video 2 from {rm(b['usd'])}/s at {RES} with sound. {len(ROWS)} APIs, Higgsfield plans, "
        f"free options and edit costs. Checked {timefmt.day_label(b.get('checked') or CHECKED)}.",
        f"Meta Muse Video 2 from {rm(b['usd'])}/s at {RES} with sound: {len(ROWS)} APIs, Higgsfield plans, "
        "free options and what an edit costs.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120 to 160 characters")


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    cost_money = g["cost_money"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def money_td(v, missing="not stated"):
        return f'<td class="num">{missing}</td>' if v is None else f'<td class="num">{cost_money(v)}</td>'

    fal_deal, hf_deal, sale = _deal(g, FAL_DEAL), _deal(g, HF_DEAL), hf_sale(g)
    sale_end = timefmt.et_pt(sale["ends_at"]) if sale else None
    plans = plan_rows(g)
    head = (f"<thead><tr><th>Where</th><th>Type</th><th>$/s</th><th>{CLIP_S} s clip</th>"
            f"<th>{MAX_S} s clip</th><th>Edit a {CLIP_S} s clip</th><th>Status</th><th>Source</th></tr></thead>")
    each = f"{RES}, with sound"

    def api_status(r):
        if r["platform"] == "fal" and fal_deal:
            return f"list price; a “{fal_deal['percent']}% off” banner shows no discounted rate"
        if r["platform"] == "loopling":
            if typed_sales.active("loopling-muse-video-2-jan1"):
                return ("$0.0616/s until Dec 31, 2026, 7:00 PM ET (4:00 PM PT); "
                        "then $0.080/s")
            return "list price after the Dec 31, 2026, 7:00 PM ET (4:00 PM PT) change"
        if r["platform"] == "MartLLM":
            return "cheapest current marketplace offer; can change"
        return "list price"

    def api_tr(r):
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}<div class=\"small\">{e(r['variant'])} · {e(RES + (', sound supported' if r['platform']=='MartLLM' else ', with sound'))}</div></td>"
            "<td>pay-as-you-go API</td>"
            f'<td class="num">{rate_money(r["usd"])}</td>'
            + money_td(r["usd"] * CLIP_S) + money_td(r["usd"] * MAX_S) + money_td(edit_cost(r)) +
            f"<td>{e(api_status(r))}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">Page lists: {e(r["quote"])} '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    def plan_tr(r):
        status = f"sale price until about {timefmt.et_pt(r['sale']['ends_at'])}" if r["sale"] else "plan rate"
        note = (f"${r['usd_month']:g}/mo ÷ {r['credits']:,} credits × {HF_CREDITS_PER_S:g} credits per second. "
                f"Higgsfield: “{HF_CREDIT_QUOTE}”")
        if r["sale"] and r["regular"]:
            note += (f" Before this sale the annual price was ${r['regular']:g}/mo, "
                     f"{rate_money(r['regular'] * HF_CREDITS_PER_S / r['credits'])}/s.")
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])} · {e(r['plan'])}<div class=\"small\">{e(r['bill'])} · {e(each)}</div></td>"
            "<td>credit plan</td>"
            f'<td class="num">{rate_money(r["usd"])}<div class="small">every credit used</div></td>'
            + money_td(r["usd"] * CLIP_S) + money_td(r["usd"] * MAX_S) + money_td(None, "not checked") +
            f"<td>{e(status)}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(note)} '
            f'{src(HF_BLOG, "Higgsfield Muse post")} · {src(r["url"], "plan prices")} · {e(CHECKED)}</div></details></td>'
            "</tr>"
        )

    items = [("a", r) for r in ROWS] + [("p", r) for r in plans]
    items.sort(key=lambda x: (x[1]["usd"], x[0], x[1]["platform"].lower(), x[1].get("plan", "")))
    body_rows = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    b = cheapest()
    low = ties(b["usd"])
    bp = best_plan(g)
    hf = sorted(plans, key=lambda r: r["usd"])
    beating = [r for r in hf if r["usd"] < b["usd"]]
    meta_is_cheapest = round(meta_row()["usd"], 4) == round(b["usd"], 4)
    with_input = [r for r in ROWS if r.get("input") is not None]
    no_input = [r["platform"] for r in ROWS if r.get("input") is None]

    lead = (
        f"Meta released Muse Video 2 on {LAUNCHED}. It makes {MIN_S} to {MAX_S} second clips at {RES} with sound. "
        f"On {timefmt.day_label(b.get('checked') or CHECKED)} the lowest pay-as-you-go price was {rate_money(b['usd'])}/s, on {join(low)}. "
        f"A {CLIP_S}-second clip costs {cost_money(b['usd'] * CLIP_S)} and a full {MAX_S}-second clip {cost_money(b['usd'] * MAX_S)}. "
        + (f"A Higgsfield credit plan goes lower if you use every credit: {_plan_rate(g, bp)}. Unused credits do not roll over. "
           if beating else
           f"No Higgsfield credit plan beats that right now; the lowest is {rate_money(bp['usd'])}/s on {bp['plan']}, "
           "if every credit is used. ")
        + "Affiliate links never change this price order."
    )

    free_bits = ["Meta's Muse app is free up to a usage limit, where Muse is available"]
    if sale:
        free_bits.append(f"Higgsfield's paid plans include 7 days of free Muse Video on its website during its winter sale, "
                         f"which ends about {sale_end}")
    a1 = (
        f"Pay as you go: {rate_money(b['usd'])}/s on {join(low)} "
        f"({cost_money(b['usd'] * CLIP_S)} for {CLIP_S} seconds, {cost_money(b['usd'] * MAX_S)} for {MAX_S}). "
        + ("No pay-as-you-go seller we checked charges less than Meta's own API, and every rate includes sound. "
           if meta_is_cheapest else
           "MartLLM's page says sound is supported; the other rates here include sound. ")
        + (f"With a subscription, {len(beating)} Higgsfield plan{'s' if len(beating) > 1 else ''} beat{'' if len(beating) > 1 else 's'} that "
           "if every credit is used: " + "; ".join(_plan_rate(g, r) for r in beating) + ". Unused credits do not roll over. "
           if beating else
           f"No Higgsfield plan beats that per second; the lowest is {rate_money(bp['usd'])}/s on {bp['plan']} "
           f"({bp['bill']}), if every credit is used. ")
        + "To try it for nothing: " + "; ".join(free_bits) + "."
    )

    ex = with_input[0]
    same_rate = all(r["input"] == r["usd"] for r in with_input)
    a_edit = (
        f"Editing or continuing a clip bills the input video too. {join(r['platform'] for r in with_input)} each charge for "
        "every second of input video on top of every second of output"
        + (", at the same rate" if same_rate else "") + ". "
        f"At {rate_money(ex['usd'])}/s, editing a {CLIP_S}-second clip into a new {CLIP_S}-second clip costs {cost_money(edit_cost(ex))}"
        + (", twice the cost of making it" if ex["input"] == ex["usd"] else "")
        + f", and editing a full {MAX_S}-second clip costs {cost_money(edit_cost(ex, MAX_S))}. "
        f"fal's edit page: “{FAL_EDIT_QUOTE}” WaveSpeed's: “{WAVE_EDIT_QUOTE}” "
        + (f"{join(no_input)} {'does' if len(no_input) == 1 else 'do'} not state an input charge on the pages we read, "
           f"so the table says “not stated” for {'its' if len(no_input) == 1 else 'their'} edit cost. " if no_input else "")
        + "If you plan to edit a lot, generate short clips and edit those, because you pay for every input second."
    )

    plan_list = "; ".join(f"{name} ${usd}/month, {allow}" for name, usd, allow in MUSE_PLANS)
    a_free = (
        f"Partly. Meta's Muse app: “{MUSE_FREE_QUOTE}” Meta's help page does not say whether video is in the free tier "
        f"or how much of the limit one video uses, and adds: “{MUSE_LIMITED}” Higgsfield's Muse post says Meta's Muse app "
        f"offers Muse Video 2. Muse's paid plans raise a weekly token allowance: {plan_list}. "
    )
    if sale:
        limits = join(f"{m} the standard daily limit on {p}" if i == 0 else f"{m} on {p}" for i, (p, m) in enumerate(HF_FREE_LIMITS))
        a_free += (
            f"Higgsfield's winter sale banner reads “{HF_FREE_BANNER}”, and its Starter, Plus and Ultra plans list "
            f"“{HF_FREE_QUOTE}” under free daily usage. The plan cards show {limits}, without stating the standard limit. "
            f"It works on higgsfield.ai only: “{HF_FREE_WHERE}” The sale ends about {sale_end}. "
        )
    a_free += "None of the pay-as-you-go APIs we checked lists free Muse Video 2 generations."

    promo_text = ""
    if hf_deal:
        promo_text = (f" Higgsfield's pricing page also says “{hf_deal['source_quote']}”. It does not say what Muse costs with "
                      "that discount, and Higgsfield's Muse post leaves promotions out of its 2.75 credits, "
                      f"so the credit cost you see may be lower until {timefmt.day_label(hf_deal['end'])}.")
    extras = ""
    if sale:
        fm = "; ".join(f"{n} {cost_money(first)} for the first month, then {cost_money(then)} a month "
                       f"({rate_money(first * HF_CREDITS_PER_S / cr)}/s in that first month)" for n, first, then, cr in HF_FIRST_MONTH)
        big = "; ".join(f"{n} ${usd}/mo billed annually, {rate_money(usd * HF_CREDITS_PER_S / cr)}/s" for n, usd, cr in HF_BIG_ULTRA)
        extras = (f" During the sale, Higgsfield also lists monthly first-month prices: {fm}. "
                  f"The larger annual Ultra plans work out lower still: {big}. VidFare's catalog does not track these, "
                  "so they are not in the table, and they assume every credit is used.")
    elif HF_BIG_ULTRA:
        extras = " Higgsfield also sells larger Ultra plans (6,000 and 9,000 credits a month) that VidFare's catalog does not track."
    a_hf = (
        f"Higgsfield's Muse post lists {HF_CREDITS_PER_S:g} credits per second, so a {CLIP_S}-second clip takes "
        f"{HF_CREDITS_PER_S * CLIP_S:g} credits and a {MAX_S}-second clip {HF_CREDITS_PER_S * MAX_S:g}. On its plans that is "
        + "; ".join(f"{rate_money(r['usd'])}/s on {r['plan']}" for r in hf)
        + ", if every credit is used."
        + (f" The annual prices are a sale that ends about {sale_end}." if sale else "")
        + extras + promo_text
        + " A plan only beats the APIs if its credits are cheap enough and you spend them; the credits also cover Higgsfield's other models. "
        "The Higgsfield API does not sell Muse Video 2."
    )

    faqs = [
        (QUESTION, a1),
        ("What does editing or extending a clip cost?", a_edit),
        ("Can you use Muse Video 2 for free?", a_free),
        ("What does Muse Video 2 cost on Higgsfield?", a_hf),
        ("How do we calculate this?", (
            f"Pay-as-you-go rates are the dollars per second each seller's own page states for Muse Video 2 output. "
            f"Muse Video 2 renders {RES} only. Most sellers include sound in that rate. MartLLM says sound is supported and does not say the from-price requires it. "
            "A credit-plan figure is plan price × credits per second ÷ plan credits, and it assumes every credit you pay for is used. "
            f"Clip costs are the rate times {CLIP_S} or {MAX_S} seconds. An edit is priced as {CLIP_S} seconds of input plus "
            f"{CLIP_S} seconds of output, where the seller states an input charge. "
            f"Earlier seller pages were read on {CHECKED_AT}; loopling and MartLLM were read on Dec 28, 2026, 10:15 PM ET (7:15 PM PT); GenMagic was read on Dec 29, 2026, 8:17 PM ET (5:17 PM PT). The same rates are on the Muse Video 2 model page and in the credit calculator. "
            "Promotions that state no discounted rate are named but not applied. "
            "Higgsfield plan prices come from the catalog's plan data. The full method is on the about page."
        )),
    ]

    deals = []
    if fal_deal:
        deals.append(f"fal: “{fal_deal['source_quote']}”. Its Muse pages still show {rate_money(next(r for r in ROWS if r['platform'] == 'fal')['usd'])}/s "
                     f"and no discounted rate, so we have not applied the {fal_deal['percent']}% ({src(FAL, 'fal Muse Video 2')}).")
    if hf_deal:
        deals.append(f"Higgsfield: “{hf_deal['source_quote']}” ({src(HF_PLANS, 'Higgsfield pricing')}).")
    if sale:
        deals.append(f"Higgsfield's annual plan sale prices are in the table until about {sale_end}, then the table uses the prices from before the sale.")

    hidden = [
        ("Edits and extensions bill the input",
         f"{join(r['platform'] for r in with_input)} charge for every second of video you feed in "
         f"({src(META, 'Meta')}, {src(FAL_EDIT, 'fal edit')}, {src(FAL_CONTINUE, 'fal continue')}, {src(KREA_MODEL, 'Krea')}, "
         f"{src(OPENROUTER, 'OpenRouter')}, {src(WAVE_EDIT, 'WaveSpeed edit')})."),
        (f"{RES} only",
         f"Meta lists {RES} as Muse Video 2's only resolution. There is no 1080p option to pay for, so upscaling is a separate cost "
         f"({src(META, 'Meta')})."),
        ("Clip length is what you pay for",
         f"You pick a length from {MIN_S} to {MAX_S} seconds and pay for all of it. "
         f"A {MIN_S}-second test is {cost_money(b['usd'] * MIN_S)}; a {MAX_S}-second take you throw away is {cost_money(b['usd'] * MAX_S)}."),
        ("Promotions", " ".join(deals) if deals else "No Muse Video 2 promotion was live when we last checked."),
        ("Credit plans",
         f"Plan rates assume every credit is used on Muse Video 2. Higgsfield plan credits do not roll over ({src(HF_PLANS_MD, 'Higgsfield pricing')})."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{body}</p>" for t, body in hidden)
    not_listed = "".join(f"<li>{e(name)}: {e(why)} ({src(url, name)}).</li>" for name, url, why in NOT_LISTED)

    unknown = ["whether Meta's free Muse app tier includes video, and how much of its limit one video uses"]
    if sale:
        unknown.append("Higgsfield's standard daily limit for free Muse Video, and whether the free week stays on its plans after the winter sale")
    if fal_deal:
        unknown.append(f"whether fal applies its {fal_deal['percent']}% off at billing, since its pages show no discounted rate")
    if hf_deal:
        unknown.append("what Muse costs on Higgsfield with its current Muse discount")
    if no_input:
        unknown.append(f"whether {join(no_input)} charge{'s' if len(no_input) == 1 else ''} for input video on edits")
    unknown_text = "; ".join(unknown) + ". Invented figures are not shown for those gaps."

    if beating:
        suits_plan = "a Higgsfield plan (" + join(r["plan"] for r in beating) + ") if you will spend its credits"
    else:
        suits_plan = "no Higgsfield plan beats the APIs per second right now, so choose one only for its other models"

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Muse Video 2 seller pages checked {e(CHECKED_AT)}. loopling and MartLLM checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
<p>Related: <a href="{root("/guides/cheapest-kling-4-5/")}">Cheapest Kling 4.5 Preview</a> · <a href="{root("/guides/fal-ai-pricing/")}">fal pricing</a> · <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing</a> · <a href="{root("/guides/free-ai-video-generators/")}">free AI video generators</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Every Muse Video 2 price, cheapest first</h2>
<p>Dollars per second of {RES} output with sound, lowest first, with the cost of a {CLIP_S}-second clip, a full {MAX_S}-second clip, and editing a {CLIP_S}-second clip ({CLIP_S} seconds in, {CLIP_S} seconds out). Plan rates assume every paid credit is used.</p>
{table}
<p>Who each option suits: Meta's own API for buying direct; fal, Krea or OpenRouter if you already use them for other models; Runway's API if you already hold Runway Dev credits; {e(suits_plan)}.</p>

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_edit)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_free)} <span class="small">({src(MUSE_SUBS, "Muse subscriptions")}, {src(HF_PLANS_MD, "Higgsfield pricing")})</span></p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_hf)}</p>

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> the rates in the price table, with the page's wording under each row's source link. Higgsfield's credit rate comes from Higgsfield's own Muse post, because its pricing page does not list Muse credits yet. loopling and MartLLM were read Dec 28, 2026, 10:15 PM ET (7:15 PM PT): loopling $0.0616/s until Dec 31, 2026, 7:00 PM ET (4:00 PM PT), then $0.0800/s; MartLLM from $0.0137/s. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): $0.045/s at 720p, audio always included. The model list does not state an input-video charge, so an edit is not priced there.</p>
<p><b>Checked, but no Muse Video 2 price shown:</b></p>
<ul class="small">{not_listed}</ul>
<p><b>Unknown:</b> {e(unknown_text)}</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
