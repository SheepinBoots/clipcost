"""Guide: The cheapest way to use MAGI-2.

Imported by scripts/build_site.py. Built on the layout of the cheapest HappyWan
guide. MAGI-2 (Sand AI) is not in the VidFare catalog yet, so every MAGI-2 figure
below is a vendor-page fact typed in from the page named next to it, with the date
it was checked. Higgsfield plan prices are read from data/prices.json (the plans
the daily check keeps current); only the MAGI-2 credit count per second is typed in
here. Credit-plan dollars per second are plan price / credits x credits per second,
and assume every paid credit is used. MAGI-2 has one resolution, 1080p.
"""
import plan_spend
import timefmt

PATH = "/guides/cheapest-magi-2/"
LABEL = "Cheapest MAGI-2"
PHRASE = "The cheapest way to use MAGI-2"
QUESTION = "What is the cheapest way to use MAGI-2?"

# Every vendor page below was read on this date (US Eastern).
CHECKED = "2026-12-12"
CHECKED_AT = "Dec 12, 2026, 9:30 PM ET (6:30 PM PT)"

SAND = "https://platform.sand.ai/docs/model-pricing/"
SAND_BATCH = "https://platform.sand.ai/docs/batches/"
HF_API = "https://open.higgsfield.ai/models/sand/magi-2/text-to-video/api-reference"
HF_HELP = "https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-magi-2"
HF_COST = "https://geo.higgsfield.ai/blog/recommended/where-to-use-magi-2"
HF_PLANS = "https://higgsfield.ai/pricing"
ATLAS = "https://www.atlascloud.ai/models/magi-2"
WAVE = "https://wavespeed.ai/models/sand-ai/magi-2/text-to-video"
RUNWARE = "https://runware.ai/docs/models/sandai-magi-2"
SEGMIND = "https://www.segmind.com/models/magi-2-text-to-video/pricing"
FAL = "https://fal.ai/models/sand-ai/magi-2/text-to-video"
KREA = "https://www.krea.ai/docs/api-reference/video/magi-2"
YOUART = "https://youart.ai/mcp/pricing"
YOUART_PLANS = "https://youart.ai/pricing"
CREAA = "https://creaa.ai/pricing"
PREVIEW = "https://huggingface.co/sand-ai/MAGI-2-preview"
MAG = "https://www.magnific.com/pricing"
RUNWAY = "https://docs.dev.runwayml.com/guides/pricing/"

# Dollars per second of 1080p output, as each page states it.
# kind: "api" = pay as you go, no subscription; "member" = needs a paid membership.
API_ROWS = [
    {"platform": "Sand.ai Batch API", "url": SAND, "usd": 0.05, "kind": "api",
     "variant": "Offline batch (async, no completion time)", "audio": "not stated",
     "status": "official list price",
     "quote": "Model magi-2 · Resolution 1080p · Real-time API pricing 0.08 USD/s · Batch API pricing 0.05 USD/s"},
    {"platform": "YouArt", "url": YOUART, "usd": 0.075, "kind": "member",
     "variant": "MAGI-2 and MAGI-2 Reference", "audio": "not stated",
     "status": "membership price (paid plan needed)",
     "quote": "MAGI-2 · Video · USD / second · 1080p · MAGI-2 Membership price $0.075 · MAGI-2 Reference Membership price $0.075"},
    {"platform": "Sand.ai API", "url": SAND, "usd": 0.08, "kind": "api",
     "variant": "Real-time API", "audio": "not stated",
     "status": "official list price",
     "quote": "Model magi-2 · Resolution 1080p · Real-time API pricing 0.08 USD/s"},
    {"platform": "Higgsfield API", "url": HF_API, "usd": 0.08, "kind": "api",
     "variant": "All 3 modes", "audio": "included",
     "status": "list price; one generation at a time per account; Higgsfield's help center says API access is on the Enterprise plan",
     "quote": "USD 0.08 per second of requested video; the default 5-second video costs USD 0.40. Generated audio is included."},
    {"platform": "Atlas Cloud", "url": ATLAS, "usd": 0.08, "kind": "api",
     "variant": "All 3 endpoints", "audio": "included",
     "status": "list price; failed requests not billed",
     "quote": "Atlas Cloud charges a standard $0.08 per output second across all three Magi 2 endpoints. A video lasting 10 seconds costs $0.80"},
    {"platform": "WaveSpeed", "url": WAVE, "usd": 0.08, "kind": "api",
     "variant": "Text to video", "audio": "same price on or off",
     "status": "list price ($0.40 / 5 s)",
     "quote": "5s (default) $0.40 · 10s $0.80 · 30s $2.40. Aspect ratio and generated audio do not add separate charges."},
    {"platform": "Runware", "url": RUNWARE, "usd": 0.08, "kind": "api",
     "variant": "sandai:magi@2", "audio": "not stated",
     "status": "list price",
     "quote": "MAGI-2 by Sand AI · $0.08 per second"},
    {"platform": "Segmind", "url": SEGMIND, "usd": 0.0846560847, "kind": "api",
     "variant": "Text to video", "audio": "not stated",
     "status": "list price",
     "quote": "$ 0.0846560847 /per second ( per second of output duration )"},
    {"platform": "fal", "url": FAL, "usd": 0.10, "kind": "api",
     "variant": "Text, image and reference to video", "audio": "not stated",
     "status": "list price; reference inputs not billed",
     "quote": "Billing is calculated per requested second of video. 1080p video costs $0.10 per second. A 5-second video costs $0.50."},
    {"platform": "Krea API", "url": KREA, "usd": 0.10, "kind": "api",
     "variant": "sand-ai/magi-2", "audio": "not stated",
     "status": "list price",
     "quote": "Pricing · Fixed API prices in USD. · Price: $0.10 per second"},
    {"platform": "loopling", "checked": "2026-12-28", "url": "https://loopling.ai/developers/pricing", "usd": 0.0616, "kind": "api",
     "variant": "Text or references", "audio": "audio included",
     "status": "list price",
     "quote": "MAGI-2 · Text · References 4–30 s Not offered Not offered $0.0616/s"},
    {"platform": "GenMagic", "checked": "2026-12-29", "url": "https://genmagic.co/api/v1/models?category=video", "usd": 0.09, "kind": "api",
     "variant": "Text to video", "audio": "same price on or off",
     "status": "list price",
     "quote": "\"id\":\"sand-ai/magi-2\" … \"usd_per_second\":{\"1080p\":0.09}"},
]

# Higgsfield web app: 2.5 credits per second (4 s = 10, 10 s = 25, 30 s = 75 credits).
HF_CREDITS_PER_S = 2.5
HF_PLAN_IDS = [
    ("hf-starter", "Starter"),
    ("hf-plus-monthly", "Plus monthly"),
    ("hf-plus-annual", "Plus annual"),
    ("hf-ultra-monthly", "Ultra 3K monthly"),
    ("hf-ultra-annual", "Ultra 3K annual"),
]

# Creaa MAX monthly: $69/month for 15,000 credits; MAGI-2 1080P is 20 credits/s.
CREAA_MAX = (69, 15_000)
CREAA_MAX_LIST = 79
CREAA_CREDITS_PER_S = 20
# Creaa Ultra: MAGI-2 1080P unlimited, up to 15 s per clip, on creaa.ai only.
CREAA_ULTRA = [(289, 15), (469, 30)]      # ($/month, unlimited days per billing cycle)

# YouArt annual plans with a MAGI-2 "Unlimited event": (name, $/mo billed annually, unlimited days).
YOUART_EVENT = [("Pro", 23.99, 3), ("Max", 119.99, 7)]


def checked_label(date=CHECKED):
    return timefmt.day_label(date)


def _sale_ended(p, g):
    s = p.get("sale")
    if not s:
        return False
    d = g["DEAL_BY_ID"].get(s.get("deal_id"))
    return not (d and g["dealmod"].is_current(d, g["TODAY"]))


def hf_plans(g):
    """Higgsfield plans from data/prices.json. An ended sale falls back to its regular price."""
    out = []
    for pid, name in HF_PLAN_IDS:
        p = g["plans"].get(pid)
        if not p or p.get("usd_month") is None or not p.get("credits_month"):
            continue
        usd, sale = p["usd_month"], None
        if p.get("sale"):
            if _sale_ended(p, g):
                usd = (p["sale"].get("regular") or {}).get("usd_month", usd)
            else:
                sale = p["sale"]
        out.append({"id": pid, "name": name, "usd_month": usd, "credits": p["credits_month"],
                    "per_credit": usd / p["credits_month"], "sale": sale,
                    "regular": ((p.get("sale") or {}).get("regular") or {}).get("usd_month"),
                    "bill": plan_spend.bill_phrase({"usd_month": usd, "billing": p.get("billing")}, g.get("cost_money")),
                    "checked": max(p.get("checked") or CHECKED, CHECKED)})
    return out


def plan_rows(g):
    rows = []
    for p in hf_plans(g):
        usd = p["per_credit"] * HF_CREDITS_PER_S
        note = (f"${p['usd_month']:g}/mo ÷ {p['credits']:,} credits × {HF_CREDITS_PER_S:g} credits per second.")
        status = "plan rate"
        if p["sale"]:
            end = timefmt.et_pt(p["sale"]["ends_at"])
            status = f"sale price until about {end}"
            if p["regular"]:
                note += (f" Sale price; the regular annual price is ${p['regular']:g}/mo, "
                         f"{g['rate_money'](p['regular'] / p['credits'] * HF_CREDITS_PER_S)}/s.")
        rows.append({"platform": "Higgsfield", "plan": p["name"], "usd": usd, "note": note, "bill": p["bill"],
                     "status": status, "url": HF_PLANS, "checked": p["checked"], "sale": bool(p["sale"])})
    m, c = CREAA_MAX
    rows.append({"platform": "Creaa", "plan": "MAX monthly", "usd": m / c * CREAA_CREDITS_PER_S,
                 "note": f"${m}/mo (was ${CREAA_MAX_LIST}) ÷ {c:,} credits × {CREAA_CREDITS_PER_S} credits per second "
                         "(“MAGI-2 1080P · 20 credits/s”).",
                 "bill": f"billed {(g.get('cost_money') or plan_spend.money)(m)} a month",
                 "status": "plan rate", "url": CREAA, "checked": CHECKED, "sale": False})
    return rows


def ranked(g):
    """Every per-second option, cheapest first: (kind, row)."""
    items = [("a", r) for r in API_ROWS] + [("p", r) for r in plan_rows(g)]
    items.sort(key=lambda x: (x[1]["usd"], x[0], x[1]["platform"]))
    return items


def cheapest_payg():
    return min((r for r in API_ROWS if r["kind"] == "api"), key=lambda r: (r["usd"], r["platform"]))


def cheapest_realtime():
    return min((r for r in API_ROWS if r["kind"] == "api" and "Batch" not in r["platform"]),
               key=lambda r: (r["usd"], r["platform"]))


def blurb(g):
    best = cheapest_payg()
    plan = min(plan_rows(g), key=lambda r: r["usd"])
    if plan["usd"] < best["usd"]:
        return (
            f"MAGI-2 costs from {g['rate_money'](plan['usd'])}/s on {plan['platform']} {plan['plan']} if every credit is used "
            f"({plan['bill']}). Batch jobs start at {g['rate_money'](best['usd'])}/s; real-time APIs start at "
            f"{g['rate_money'](cheapest_realtime()['usd'])}/s."
        )
    return (
        f"The lowest MAGI-2 rate we found is {g['rate_money'](best['usd'])}/s on {best['platform']} (async batch); "
        f"real-time APIs start at {g['rate_money'](cheapest_realtime()['usd'])}/s. "
        f"The best credit-plan rate is {g['rate_money'](plan['usd'])}/s on {plan['platform']} {plan['plan']} if every credit is used "
        f"({plan['bill']})."
    )


def description(g):
    best = cheapest_payg()
    plan = min(plan_rows(g), key=lambda r: r["usd"])
    if plan["usd"] < best["usd"]:
        options = [
            f"MAGI-2 from {g['rate_money'](plan['usd'])}/s on {plan['platform']} if every credit is used. "
            f"Batch from {g['rate_money'](best['usd'])}/s. Checked {checked_label()}.",
            f"MAGI-2 from {g['rate_money'](plan['usd'])}/s on a credit plan if every credit is used. APIs and unlimited offers compared.",
        ]
    else:
        options = [
            f"MAGI-2 from {g['rate_money'](best['usd'])}/s (Sand.ai batch) or {g['rate_money'](cheapest_realtime()['usd'])}/s real time. "
            f"{len(API_ROWS)} sellers, credit plans and unlimited offers compared. Checked {checked_label()}.",
            f"MAGI-2 from {g['rate_money'](best['usd'])}/s on Sand.ai batch. APIs, credit plans and unlimited offers compared.",
        ]
    for text in options:
        if len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is over 160 characters")


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    cost_money = g["cost_money"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    head = ("<thead><tr><th>Where</th><th>Variant</th><th>Type</th><th>Audio</th>"
            "<th>$/s (1080p)</th><th>10 s clip</th><th>Status</th><th>Source</th></tr></thead>")

    def api_tr(r):
        kind = "pay-as-you-go API" if r["kind"] == "api" else "membership rate"
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}</td>"
            f"<td>{e(r['variant'])}</td>"
            f"<td>{kind}</td>"
            f"<td>{e(r['audio'])}</td>"
            f'<td class="num">{rate_money(r["usd"])}</td>'
            f'<td class="num">{cost_money(r["usd"] * 10)}</td>'
            f"<td>{e(r['status'])}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">“{e(r["quote"])}” '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    def plan_tr(r):
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])} · {e(r['plan'])}<div class=\"small\">{e(r['bill'])}</div></td>"
            "<td>MAGI-2, plan credits</td>"
            "<td>credit plan</td>"
            "<td>not stated</td>"
            f'<td class="num">{rate_money(r["usd"])}<div class="small">every credit used</div></td>'
            f'<td class="num">{cost_money(r["usd"] * 10)}</td>'
            f"<td>{e(r['status'])}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(r["note"])} '
            f'{src(r["url"], "pricing page")} · {e(r["checked"])}</div></details></td>'
            "</tr>"
        )

    items = ranked(g)
    body_rows = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    # ----- figures the text quotes, all computed from the rows above -----
    plans = plan_rows(g)
    best = cheapest_payg()
    rt = cheapest_realtime()
    same_rt = sorted(r["platform"] for r in API_ROWS if r["kind"] == "api" and "Batch" not in r["platform"] and r["usd"] == rt["usd"])
    best_plan = min(plans, key=lambda r: r["usd"])
    hf = sorted([r for r in plans if r["platform"] == "Higgsfield"], key=lambda r: r["usd"])
    hf_by = {r["plan"]: r for r in hf}
    creaa = next(r for r in plans if r["platform"] == "Creaa")
    youart = next(r for r in API_ROWS if r["platform"] == "YouArt")
    sale_on = any(r["sale"] for r in hf)

    def plan_clause(r):
        return (f"{rate_money(r['usd'])}/s on {r['platform']} {r['plan']} if every credit is used "
                f"(the plan is {r['bill']}, and unused credits do not roll over)")

    plan_wins = best_plan["usd"] < best["usd"]
    lead = (
        (f"The cheapest MAGI-2 rate is {plan_clause(best_plan)}"
         + (" (a sale price)" if best_plan.get("sale") else "")
         + ". That rate needs the subscription. " if plan_wins else "")
        + f"The lowest pay-as-you-go MAGI-2 price we found on {checked_label()} is {rate_money(best['usd'])}/s on Sand.ai's own Batch API, "
        "which runs jobs in the background with no promised finish time. "
        f"For a clip you need now, the pay-as-you-go floor is {rate_money(rt['usd'])}/s on {len(same_rt)} seller{'s' if len(same_rt) != 1 else ''} "
        f"({', '.join(same_rt)}), or {rate_money(youart['usd'])}/s on YouArt with a paid membership. "
        + ("" if plan_wins else
           f"The lowest credit-plan rate is {plan_clause(best_plan)}"
           + (" (a sale price)" if best_plan.get("sale") else "")
           + ". ")
        + "MAGI-2 only comes in 1080p, so every price here is for 1080p. "
        "Affiliate links never change this price order."
    )

    a1 = (
        (f"The cheapest rate is {plan_clause(best_plan)}. That rate needs the subscription. " if plan_wins else "")
        + f"Batch jobs: {rate_money(best['usd'])}/s on the Sand.ai Batch API ({cost_money(best['usd'] * 10)} for 10 seconds). "
        f"Real time, pay as you go: {rate_money(rt['usd'])}/s on {', '.join(same_rt)} ({cost_money(rt['usd'] * 10)} for 10 seconds). "
        f"With a subscription: {rate_money(youart['usd'])}/s at YouArt's membership price, or {plan_clause(best_plan)}. "
        "Credit-plan figures assume every paid credit is used; unused credits and failed generations raise the real rate."
    )

    hf_text = (
        f"Higgsfield charges {HF_CREDITS_PER_S:g} credits per second of MAGI-2 in its web app (10 credits for 4 seconds, 25 for 10, 75 for 30), "
        "with sound on or off. On its plans that works out to "
        + "; ".join(f"{rate_money(r['usd'])}/s on {r['plan']}" for r in hf)
        + ". "
    )
    if sale_on:
        on_sale = [p for p in hf_plans(g) if p["sale"]]
        end = timefmt.et_pt(on_sale[0]["sale"]["ends_at"])
        after = "; ".join(
            f"{name} {rate_money(p['regular'] / p['credits'] * HF_CREDITS_PER_S)}/s (${p['regular']:g}/mo)"
            for p in on_sale if p["regular"] for name in [hf_by[p["name"]]["plan"]]
        )
        hf_text += f"The annual prices are a sale that Higgsfield's countdown puts at about {end}. "
        if after:
            hf_text += f"At the regular annual prices the rates are {after}. "
    hf_text += (
        f"The Higgsfield API is {rate_money(0.08)}/s, the same as Sand.ai's real-time rate. "
        "Higgsfield does not list MAGI-2 as an unlimited model. "
        "Where Higgsfield fits: it carried MAGI-2 from launch day, and its plan credits also cover its other video and image models, "
        "so it suits people who already use Higgsfield for other work. If you only want MAGI-2, an API or YouArt costs less per second "
        "unless you can use an annual Higgsfield plan's credits fully."
    )

    def creaa_clips(price, days):
        secs = price / rt["usd"]
        return f"${price}/mo ({days} unlimited days) is the price of {secs:,.1f} seconds at {rate_money(rt['usd'])}/s, about {secs / 15:,.0f} clips of 15 seconds"

    a_unlim = (
        "Not free, and not on Higgsfield. Two web apps we checked sell unlimited MAGI-2 at 1080p, on their own website only "
        "(not through their API or MCP). "
        f"Creaa Ultra: MAGI-2 unlimited up to 15 seconds per clip, on the $289/month tier (15 days per billing cycle) "
        f"or the $469/month tier (30 days). That only beats paying per second if you generate a lot: "
        f"{creaa_clips(289, 15)}, and {creaa_clips(469, 30)}. "
        f"YouArt: an “Unlimited event” on annual plans gives 3 days of unlimited MAGI-2 on Pro ($23.99/mo billed annually) "
        f"and 7 days on Max ($119.99/mo billed annually). YouArt says unlimited is credit-free access, not priority speed."
    )

    a_free = (
        "Only in a limited form. None of the seller pages we checked lists free MAGI-2 generations. "
        "The free option is Sand AI's open MAGI-2 Preview: a smaller 114B-parameter model (6B active), Apache 2.0, "
        "10-second clips only, about 307 GB of checkpoints, and Sand AI says it needs 8 NVIDIA Hopper GPUs. "
        "The full MAGI-2 model has no public weights yet."
    )

    faqs = [
        (QUESTION, a1),
        ("Is Higgsfield a good deal for MAGI-2?", hf_text),
        ("Is there unlimited MAGI-2?", a_unlim),
        ("Is MAGI-2 free?", a_free),
        ("How do we calculate this?", (
            "Pay-as-you-go rates are the dollars per second each seller's own page states for MAGI-2 output. "
            "A credit-plan figure is plan price ÷ credits × credits per second, and it assumes every credit you pay for is used. "
            f"MAGI-2 is not in the VidFare price catalog yet, so these figures were read from each seller's page. Earlier sellers were read on {checked_label()}; loopling was read on Dec 28, 2026; GenMagic was read on Dec 29, 2026. "
            "Higgsfield plan prices come from the catalog's plan data. The full method is on the about page."
        )),
    ]

    unlim_rows = [
        ("Creaa Ultra", "$289/mo", "15 days per billing cycle", "up to 15 s, 1080p", "creaa.ai only", CREAA),
        ("Creaa Ultra", "$469/mo", "30 days per billing cycle", "up to 15 s, 1080p", "creaa.ai only", CREAA),
        ("YouArt Pro (annual)", "$23.99/mo billed annually", "3 days (Unlimited event)", "not stated", "youart.ai only", YOUART_PLANS),
        ("YouArt Max (annual)", "$119.99/mo billed annually", "7 days (Unlimited event)", "not stated", "youart.ai only", YOUART_PLANS),
    ]
    unlim_head = "<thead><tr><th>Plan</th><th>Price</th><th>Unlimited MAGI-2</th><th>Clip limit</th><th>Where</th><th>Source</th></tr></thead>"
    unlim_body = "".join(
        f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td><td>{e(w)}</td><td>{src(u)} · {e(CHECKED)}</td></tr>"
        for a, b, c, d, w, u in unlim_rows
    )
    unlim_table = f'<div class="tblwrap fit"><table>{unlim_head}<tbody>{unlim_body}</tbody></table></div>'

    hidden = [
        ("Batch means waiting",
         "Sand.ai's Batch API is for “high-volume, non-time-sensitive” work: jobs run on off-peak capacity and "
         f"no completion time is guaranteed. You upload a JSONL file of up to 50,000 requests ({src(SAND_BATCH, 'Sand.ai batch docs')})."),
        ("Higgsfield API limits",
         f"The Higgsfield API runs one MAGI-2 generation at a time per account; extra requests queue ({src(HF_API, 'Higgsfield API')}). "
         f"Higgsfield's help center says API access and running several generations at once need the Enterprise plan ({src(HF_HELP, 'Higgsfield help')})."),
        ("Reference inputs and failures",
         f"fal does not bill reference images, videos or audio ({src(FAL, 'fal')}). Atlas Cloud does not bill reference inputs, "
         f"and does not bill failed or moderation-rejected requests ({src(ATLAS, 'Atlas Cloud')}). The other pages state no refund rule for failed generations."),
        ("Credit plans",
         "Credit-plan rates assume every credit is used on MAGI-2. Higgsfield plan credits do not roll over, and Higgsfield's unlimited "
         f"and free generations work on higgsfield.ai only ({src(HF_PLANS, 'Higgsfield pricing')}). Creaa's MAX price of $69 is shown "
         f"struck down from $79 ({src(CREAA, 'Creaa pricing')}). YouArt's $0.075/s membership price needs a paid YouArt plan "
         f"({src(YOUART, 'YouArt prices')})."),
        ("Self-hosting the Preview",
         f"The free MAGI-2 Preview still costs GPU time: Sand AI lists 8 Hopper GPUs ({src(PREVIEW, 'Hugging Face model card')}). "
         "That is a fit for teams that already rent or own that hardware, not a cheap way to make a few clips."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{b}</p>" for t, b in hidden)

    not_listed = [
        f"Magnific: the pricing page does not list MAGI-2 ({src(MAG, 'Magnific pricing')}).",
        f"Runway API: the pricing page does not list MAGI-2 ({src(RUNWAY, 'Runway API pricing')}).",
        "Replicate: we found no MAGI-2 model from Sand AI.",
        "VidMuse, Renoise and Topview also offer MAGI-2, but we did not find a dollar price per second on their pages, so they are not ranked.",
    ]

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">MAGI-2 seller pages checked {e(CHECKED_AT)}. loopling checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
<p>Related: <a href="{root("/guides/cheapest-happywan/")}">cheapest HappyWan</a> · <a href="{root("/guides/cheapest-seedance-2-5/")}">cheapest Seedance 2.5</a> · <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Every MAGI-2 price, cheapest first</h2>
<p>Dollars per second of 1080p video, lowest first, with the cost of a 10-second clip. MAGI-2 makes 4 to 30 second clips. Plan rates assume every paid credit is used.</p>
{table}
<p>Who each option suits: the Batch API for large, non-urgent jobs; the {rate_money(rt['usd'])}/s APIs for developers who want a clip now with no subscription; YouArt if you will pay a membership anyway; a credit plan only if you will spend its credits.</p>

<h2>{e(faqs[1][0])}</h2>
<p>{e(hf_text)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_unlim)}</p>
{unlim_table}

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_free)}</p>

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> Sand.ai 0.08 USD/s real time and 0.05 USD/s batch at 1080p; Higgsfield API USD 0.08 per second; Atlas Cloud, WaveSpeed and Runware $0.08 per second; Segmind $0.0846560847 per second; fal and Krea $0.10 per second; YouArt membership price $0.075 per second; Higgsfield web app 10 credits for 4 s, 25 for 10 s and 75 for 30 s; Creaa MAGI-2 1080P 20 credits/s, MAX $69/month for 15,000 credits, and MAGI-2 unlimited up to 15 s on Ultra at $289 or $469 a month. loopling MAGI-2 was read Dec 28, 2026, 10:15 PM ET (7:15 PM PT): $0.0616/s at 1080p. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): $0.09/s at 1080p, and the with-audio rate matches the base rate.</p>
<p><b>Unknown:</b> when the YouArt Unlimited event ends; YouArt's free-plan allowance for MAGI-2; refund rules for failed generations outside Atlas Cloud; whether WaveSpeed, Runware or Segmind give sign-up credits. Invented figures are not shown for those gaps.</p>
<p><b>Checked, but MAGI-2 not ranked:</b></p>
<ul class="small">{"".join(f"<li>{x}</li>" for x in not_listed)}</ul>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
