"""Guide: The cheapest way to use Seedance 2.6.

Imported by scripts/build_site.py. Built on the layout of the cheapest Muse Video 2 guide.
Seedance 2.6 (and the cheaper Seedance 2.6 Flash) launched on Dreamina on December 18, 2026 and
is not in the VidFare catalog, so every figure below is a vendor-page fact typed in from the page
named next to it, with the date it was read. Prices differ by resolution, so each row is one
seller, one model and one resolution.

Launch promotions are deal records in data/deals.json: Dreamina's launch credit rate and its
unlimited window, Higgsfield's unlimited window (buy until Dec 20) and WaveSpeed's 10% off. Their
text drops off the page once the record says the deal may have ended. When Dreamina's launch rate
ends, its rows fall back to the regular credit rate the same page states.
"""
import contests_page
import magi2_guide
import timefmt

PATH = "/guides/cheapest-seedance-2-6/"
LABEL = "Cheapest Seedance 2.6"
PHRASE = "The cheapest way to use Seedance 2.6"
QUESTION = "What is the cheapest way to use Seedance 2.6?"

CHECKED = "2026-12-18"
CHECKED_AT = "Dec 18, 2026, 11:05 AM ET (8:05 AM PT)"
LAUNCHED = "December 18, 2026"
MIN_S, MAX_S = 4, 30
CLIP_S = 10  # the length each table prices besides a full clip

FULL, FLASH = "Seedance 2.6", "Seedance 2.6 Flash"

BYTEPLUS = "https://docs.byteplus.com/en/docs/ModelArk/1099320"
FAL = "https://fal.ai/models/bytedance/seedance-2.6/text-to-video"
WAVE = "https://wavespeed.ai/models/bytedance/seedance-2.6/text-to-video"
WAVE_FLASH = "https://wavespeed.ai/models/bytedance/seedance-2.6-flash/text-to-video"
WAVE_ALL = "https://wavespeed.ai/seedance-2-6-api"
DREAMINA = "https://dreamina.capcut.com/seedance/seedance-2-6"
HF_PLANS = "https://higgsfield.ai/pricing"
HF_PLANS_MD = "https://higgsfield.ai/pricing.md"
HF_API = "https://open.higgsfield.ai/pricing"
REPLICATE = "https://replicate.com/bytedance"
ATLAS = "https://www.atlascloud.ai/models/seedance-2.6"
KIE = "https://kie.ai/pricing"

DREAMINA_RATE_DEAL = "dreamina-seedance-26-launch-rate"
DREAMINA_UNLIMITED_DEAL = "dreamina-seedance-26-unlimited"
HF_UNLIMITED_DEAL = "hf-seedance-26-unlimited-dec20"
WAVE_DEAL = "wavespeed-seedance-26-5"

# fal bills Seedance 2.6 by output tokens: (height × width × seconds × 24) / 1024 per its page.
# One second at 16:9 is 1280×720, 1920×1080 or 3840×2160 pixels.
FAL_TOKEN_QUOTE = ("Your request will cost $0.0226 per 1,000 tokens for 720p, $0.0248 per 1,000 tokens for 1080p and "
                   "$0.0100 per 1,000 tokens for 4K video. The number of tokens is roughly given by (height of output "
                   "video * width of output video * output video duration * 24) / 1024.")
FAL_PER_1K = {"720p": (0.0226, 1280, 720), "1080p": (0.0248, 1920, 1080), "4K": (0.0100, 3840, 2160)}


def fal_rate(res):
    per_1k, w, h = FAL_PER_1K[res]
    return w * h * 24 / 1024 * per_1k / 1000


BYTEPLUS_QUOTE = {
    (FULL, "720p"): "Dreamina-Seedance-2.6 · 720p · 16:9 · 5 s: $1.264 per video, $0.253 per second",
    (FULL, "1080p"): "Dreamina-Seedance-2.6 · 1080p · 16:9 · 5 s: $3.110 per video, $0.622 per second",
    (FULL, "4K"): "Dreamina-Seedance-2.6 · 4K · 16:9 · 5 s: $5.054 per video, $1.011 per second",
    (FLASH, "720p"): "Dreamina-Seedance-2.6-flash · 720p · 16:9 · 5 s: $0.508 per video, $0.102 per second",
    (FLASH, "1080p"): "Dreamina-Seedance-2.6-flash · 1080p · 16:9 · 5 s: $1.021 per video, $0.204 per second",
}
WAVE_QUOTE = {
    FULL: "Resolution · Per second: 720p $0.38 $0.342 · 1080p $0.95 $0.855 · 4K $1.52 $1.368 (10% OFF)",
    FLASH: "Resolution · Per second: 720p $0.16 $0.144 · 1080p $0.32 $0.288 (10% OFF)",
}

# Pay-as-you-go rows: dollars per second of output, text to video, no video input.
# "sale" is the rate the page shows while its deal record (WAVE_DEAL) is live.
ROWS = [
    {"platform": "BytePlus ModelArk", "url": BYTEPLUS, "model": FULL, "res": "720p", "usd": 0.253,
     "audio": "official ByteDance API · audio not priced separately", "quote": BYTEPLUS_QUOTE[(FULL, "720p")]},
    {"platform": "BytePlus ModelArk", "url": BYTEPLUS, "model": FULL, "res": "1080p", "usd": 0.622,
     "audio": "official ByteDance API · audio not priced separately", "quote": BYTEPLUS_QUOTE[(FULL, "1080p")]},
    {"platform": "BytePlus ModelArk", "url": BYTEPLUS, "model": FULL, "res": "4K", "usd": 1.011,
     "audio": "official ByteDance API · audio not priced separately", "quote": BYTEPLUS_QUOTE[(FULL, "4K")]},
    {"platform": "BytePlus ModelArk", "url": BYTEPLUS, "model": FLASH, "res": "720p", "usd": 0.102,
     "audio": "official ByteDance API · audio not priced separately", "quote": BYTEPLUS_QUOTE[(FLASH, "720p")]},
    {"platform": "BytePlus ModelArk", "url": BYTEPLUS, "model": FLASH, "res": "1080p", "usd": 0.204,
     "audio": "official ByteDance API · audio not priced separately", "quote": BYTEPLUS_QUOTE[(FLASH, "1080p")]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE, "model": FULL, "res": "720p", "usd": 0.38, "sale": 0.342,
     "audio": "sound on or off, same price", "quote": WAVE_QUOTE[FULL]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE, "model": FULL, "res": "1080p", "usd": 0.95, "sale": 0.855,
     "audio": "sound on or off, same price", "quote": WAVE_QUOTE[FULL]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE, "model": FULL, "res": "4K", "usd": 1.52, "sale": 1.368,
     "audio": "sound on or off, same price", "quote": WAVE_QUOTE[FULL]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE_FLASH, "model": FLASH, "res": "720p", "usd": 0.16, "sale": 0.144,
     "audio": "sound on or off, same price", "quote": WAVE_QUOTE[FLASH]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE_FLASH, "model": FLASH, "res": "1080p", "usd": 0.32, "sale": 0.288,
     "audio": "sound on or off, same price", "quote": WAVE_QUOTE[FLASH]},
] + [
    {"platform": "fal", "url": FAL, "model": FULL, "res": res, "usd": fal_rate(res), "estimated": True,
     "audio": "native audio", "quote": FAL_TOKEN_QUOTE}
    for res in ("720p", "1080p", "4K")
] + [
    {"platform": "KreatorFlow", "checked": "2026-12-28", "url": "https://kreatorflow.ai/ai-video-api-pricing", "model": FULL, "res": res, "usd": usd,
     "audio": "generated audio, same price",
     "quote": "Seedance 2.6 $0.199/s $0.499/s $0.849/s"}
    for res, usd in (("720p", 0.199), ("1080p", 0.499), ("4K", 0.849))
] + [
    {"platform": "KreatorFlow", "checked": "2026-12-28", "url": "https://kreatorflow.ai/seedance-api", "model": FLASH, "res": res, "usd": usd,
     "audio": "generated audio, same price",
     "quote": quote}
    for res, usd, quote in (
        ("720p", 0.0760, "Seedance 2.6 Flash, 720p $0.0760"),
        ("1080p", 0.134, "Seedance 2.6 Flash, 1080p $0.134"),
    )
] + [
    {"platform": "loopling", "checked": "2026-12-28", "url": "https://loopling.ai/developers/pricing", "model": FULL, "res": res, "usd": usd,
     "audio": "audio included",
     "quote": "Seedance 2.6 · Text · Frames · References · Edit · Extend 4–30 s Not offered $0.1690/s $0.4790/s Not offered $0.7783/s"}
    for res, usd in (("720p", 0.1690), ("1080p", 0.4790), ("4K", 0.7783))
] + [
    {"platform": "loopling", "checked": "2026-12-28", "url": "https://loopling.ai/developers/pricing", "model": FLASH, "res": res, "usd": usd,
     "audio": "audio included",
     "quote": "Seedance 2.6 Flash · Text · Frames · References · Edit · Extend 4–30 s $0.0384/s $0.0781/s $0.1571/s"}
    for res, usd in (("720p", 0.0781), ("1080p", 0.1571))
] + [
    {"platform": "MuAPI", "checked": "2026-12-28", "url": "https://muapi.ai/playground/seedance-2.6-text-to-video", "model": FULL, "res": res, "usd": usd,
     "audio": "native audio",
     "quote": "$0.38/s at 720p, $0.95/s at 1080p and $1.52/s at 4K of output video"}
    for res, usd in (("720p", 0.38), ("1080p", 0.95), ("4K", 1.52))
] + [
    {"platform": "GenMagic", "checked": "2026-12-29", "url": "https://genmagic.co/api/v1/models?category=video", "model": FULL, "res": res, "usd": usd,
     "audio": "with audio, same price",
     "quote": quote}
    for res, usd, quote in (
        ("720p", 0.2463, "\"id\":\"bytedance/seedance-2.6\" … \"usd_per_second\":{\"720p\":0.2463,\"1080p\":0.60645,\"4K\":0.9855}"),
        ("1080p", 0.60645, "\"id\":\"bytedance/seedance-2.6\" … \"usd_per_second\":{\"720p\":0.2463,\"1080p\":0.60645,\"4K\":0.9855}"),
        ("4K", 0.9855, "\"id\":\"bytedance/seedance-2.6\" … \"usd_per_second\":{\"720p\":0.2463,\"1080p\":0.60645,\"4K\":0.9855}"),
    )
] + [
    {"platform": "GenMagic", "checked": "2026-12-29", "url": "https://genmagic.co/api/v1/models?category=video", "model": FLASH, "res": res, "usd": usd,
     "audio": "with audio, same price",
     "quote": quote}
    for res, usd, quote in (
        ("720p", 0.09897, "\"id\":\"bytedance/seedance-2.6-flash\" … \"usd_per_second\":{\"720p\":0.09897,\"1080p\":0.1989}"),
        ("1080p", 0.1989, "\"id\":\"bytedance/seedance-2.6-flash\" … \"usd_per_second\":{\"720p\":0.09897,\"1080p\":0.1989}"),
    )
]

# Dreamina (web app) credits per second at 720p, from its Seedance 2.6 page.
DREAMINA_CPS = {FULL: {"launch": 29, "regular": 37}, FLASH: {"launch": 10, "regular": 14}}
DREAMINA_CPS_QUOTE = ("At 720p, Seedance 2.6 normally uses 37 credits per second and Flash uses 14. During the launch "
                      "offer, eligible members use 29 and 10 credits per second, respectively.")
DREAMINA_FROM_QUOTE = "29 credits/sec (regularly 37) · From $0.053/sec; 10 credits/sec (regularly 14) · From $0.018/sec"
# Dreamina yearly plans as listed on the same page: (name, first-year price, renewal price, credits a month).
# Only the plans its page names for Seedance 2.6 unlimited are priced; Team plans list no price there.
DREAMINA_PLANS = [("Advanced yearly", 526, 1825, 17600), ("Ultra yearly", 1300, 5999, 59000)]

# Checked, but no Seedance 2.6 price shown.
NOT_LISTED = [
    ("Higgsfield API", HF_API, "its API price list (41 models) has Seedance 2.5 and 2.0, not 2.6"),
    ("Replicate", REPLICATE, "ByteDance's Replicate page lists Seedance 2.5 and older, not 2.6"),
    ("Atlas Cloud", ATLAS, "its Seedance 2.6 page says “COMING SOON”"),
    ("Kie.ai", KIE, "its pricing table lists no Seedance model"),
]


def join(names):
    names = list(names)
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def checked_label():
    return timefmt.day_label(CHECKED)


def _deal(g, deal_id):
    """The deal record while it is live, else None. A date-only end is treated as the start of that
    day, so the page never says a promotion is running after it may have ended."""
    d = g["DEAL_BY_ID"].get(deal_id)
    if not d or not g["dealmod"].is_current(d, g["TODAY"]):
        return None
    if not d.get("ends_at") and d.get("end") and d["end"] <= g["TODAY"]:
        return None
    return d


def pay_rate(g, r):
    """What a pay-as-you-go row costs today: the page's sale rate while its deal is live."""
    if r.get("sale") is not None and _deal(g, WAVE_DEAL):
        return r["sale"]
    return r["usd"]


def api_rows(g, model=None, res=None):
    out = [dict(r, now=pay_rate(g, r)) for r in ROWS
           if (model is None or r["model"] == model) and (res is None or r["res"] == res)]
    return sorted(out, key=lambda r: (r["now"], r["platform"].lower()))


def cheapest(g, model, res):
    rows = api_rows(g, model, res)
    return rows[0] if rows else None


def dreamina_rows(g, model=FULL):
    """Dreamina yearly plans at 720p: launch credit rate while its deal is live, else the regular rate."""
    launch = _deal(g, DREAMINA_RATE_DEAL) is not None
    cps = DREAMINA_CPS[model]["launch" if launch else "regular"]
    out = []
    for name, first, renew, credits in DREAMINA_PLANS:
        per_credit = first / 12 / credits
        out.append({"platform": "Dreamina", "plan": name, "url": DREAMINA, "model": model, "res": "720p",
                    "cps": cps, "launch": launch, "first": first, "renew": renew, "credits": credits,
                    "now": per_credit * cps, "renew_usd": renew / 12 / credits * cps})
    return sorted(out, key=lambda r: r["now"])


def hf_unlimited_plans(g):
    """Higgsfield catalog plans that carry the Seedance 2.6 unlimited window, with their days."""
    days = {"hf-plus-annual": 14, "hf-ultra-annual": 21, "hf-ultra-monthly": 7}
    return [dict(p, days=days[p["id"]]) for p in magi2_guide.hf_plans(g) if p["id"] in days]


def blurb(g):
    rm = g["rate_money"]
    flash, full = cheapest(g, FLASH, "720p"), cheapest(g, FULL, "720p")
    d = dreamina_rows(g)[0]
    if d["now"] < full["now"]:
        text = (f"Seedance 2.6 costs from {rm(d['now'])}/s at 720p on Dreamina {d['plan']} if every credit is used. "
                f"Pay as you go from {rm(full['now'])}/s ({full['platform']}), and Flash from {rm(flash['now'])}/s. ")
    else:
        text = (f"Seedance 2.6 costs from {rm(full['now'])}/s at 720p pay as you go ({full['platform']}), "
                f"and Seedance 2.6 Flash from {rm(flash['now'])}/s. ")
    text += (f"Dreamina's {'launch ' if d['launch'] else ''}credit rate works out to {rm(d['now'])}/s on {d['plan']}, "
             "if every credit is used")
    text += ("; Higgsfield adds unlimited Seedance 2.6 windows to plans bought by Dec 20." if _deal(g, HF_UNLIMITED_DEAL) else ".")
    return text


def description(g):
    rm = g["rate_money"]
    flash, full = cheapest(g, FLASH, "720p"), cheapest(g, FULL, "720p")
    d = dreamina_rows(g)[0]
    options = [
        (f"Seedance 2.6 from {rm(d['now'])}/s at 720p on Dreamina if every credit is used; pay as you go from {rm(full['now'])}/s. "
         f"Checked {timefmt.day_label(full.get('checked') or CHECKED)}."
         if d["now"] < full["now"] else
         f"Seedance 2.6 from {rm(full['now'])}/s and Flash from {rm(flash['now'])}/s at 720p pay as you go; "
         f"Dreamina credits from {rm(d['now'])}/s. Every seller and deal, checked {timefmt.day_label(full.get('checked') or CHECKED)}."),
        f"Seedance 2.6 from {rm(full['now'])}/s and Flash from {rm(flash['now'])}/s at 720p, Dreamina credits from "
        f"{rm(d['now'])}/s: every seller and launch deal compared.",
        f"Seedance 2.6 and 2.6 Flash prices at 720p, 1080p and 4K from every seller, plus Dreamina and Higgsfield "
        f"launch deals. Checked {timefmt.day_label(full.get('checked') or CHECKED)}.",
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

    rate_deal, dre_unl, hf_unl, wave_deal = (_deal(g, DREAMINA_RATE_DEAL), _deal(g, DREAMINA_UNLIMITED_DEAL),
                                             _deal(g, HF_UNLIMITED_DEAL), _deal(g, WAVE_DEAL))

    head = (f"<thead><tr><th>Where</th><th>Model</th><th>$/s</th><th>{CLIP_S} s clip</th>"
            f"<th>{MAX_S} s clip</th><th>Status</th><th>Source</th></tr></thead>")

    def api_status(r):
        if r.get("sale") is not None and wave_deal:
            return f"{wave_deal['percent']}% off now; list {rate_money(r['usd'])}/s, no end date stated"
        if r.get("estimated"):
            return "estimated from fal's token formula"
        return "list price"

    def api_tr(r):
        math = ""
        if r.get("estimated"):
            per_1k, w, h = FAL_PER_1K[r["res"]]
            math = (f" Math: {h}×{w}×24÷1024 = {w * h * 24 / 1024:,.0f} tokens per second × ${per_1k:g} per 1,000 "
                    f"= {rate_money(r['usd'])}/s at 16:9.")
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}<div class=\"small\">pay-as-you-go API · {e(r['res'])} · {e(r['audio'])}</div></td>"
            f"<td>{e(r['model'])}</td>"
            f'<td class="num">{rate_money(r["now"])}</td>'
            f'<td class="num">{cost_money(r["now"] * CLIP_S)}</td><td class="num">{cost_money(r["now"] * MAX_S)}</td>'
            f"<td>{e(api_status(r))}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">Page lists: {e(r["quote"])}{e(math)} '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    def dre_tr(r):
        status = ("launch credit rate, no end date stated" if r["launch"] else "regular credit rate")
        note = (f"${r['first']:,}/year ÷ 12 ÷ {r['credits']:,} credits × {r['cps']} credits per second. "
                f"Renews at ${r['renew']:,}/year, {rate_money(r['renew_usd'])}/s. Dreamina: “{DREAMINA_CPS_QUOTE}”")
        return (
            "<tr>"
            f"<td>{plat_link('Dreamina', r['url'])} · {e(r['plan'])}<div class=\"small\">credit plan, first year · 720p · synced audio</div></td>"
            f"<td>{e(r['model'])}</td>"
            f'<td class="num">{rate_money(r["now"])}<div class="small">every credit used</div></td>'
            f'<td class="num">{cost_money(r["now"] * CLIP_S)}</td><td class="num">{cost_money(r["now"] * MAX_S)}</td>'
            f"<td>{e(status)}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(note)} '
            f'{src(r["url"], "Dreamina Seedance 2.6")} · {e(CHECKED)}</div></details></td>'
            "</tr>"
        )

    def table(res):
        items = [("a", r) for r in api_rows(g, res=res)]
        if res == "720p":
            items += [("d", r) for r in dreamina_rows(g, FULL) + dreamina_rows(g, FLASH)]
        items.sort(key=lambda x: (x[1]["now"], x[0], x[1]["platform"].lower(), x[1].get("plan", "")))
        body_rows = "".join(api_tr(r) if k == "a" else dre_tr(r) for k, r in items)
        return f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    full720, flash720 = cheapest(g, FULL, "720p"), cheapest(g, FLASH, "720p")
    full1080, flash1080, full4k = cheapest(g, FULL, "1080p"), cheapest(g, FLASH, "1080p"), cheapest(g, FULL, "4K")
    dre_full, dre_flash = dreamina_rows(g, FULL)[0], dreamina_rows(g, FLASH)[0]
    hf_plans = hf_unlimited_plans(g)
    hf_text = ""
    if hf_unl:
        parts = [f"{p['name']} ({p['days']} days, {p['bill']})" for p in sorted(hf_plans, key=lambda p: p['days'])]
        hf_text = (f"Higgsfield adds unlimited Seedance 2.6 and 2.6 Flash, up to 1080p and {MAX_S} seconds, one generation "
                   f"at a time, on {join(parts)}, if you buy by {timefmt.day_label(hf_unl['end'])}. ")

    lead = (
        f"ByteDance's Seedance 2.6 and the cheaper Seedance 2.6 Flash are live; Dreamina announced their global launch on {LAUNCHED}. Both make "
        f"{MIN_S} to {MAX_S} second clips with sound; Seedance 2.6 goes up to 4K, Flash up to 1080p. "
        + (f"The cheapest Seedance 2.6 rate at 720p is {rate_money(dre_full['now'])}/s on Dreamina {dre_full['plan']} "
           f"if every credit is used. That rate needs the subscription. " if dre_full["now"] < full720["now"] else "")
        + f"On {timefmt.day_label(full720.get('checked') or CHECKED)} the lowest pay-as-you-go price at 720p was {rate_money(full720['now'])}/s for Seedance 2.6 "
        f"({full720['platform']}) and {rate_money(flash720['now'])}/s for Flash ({flash720['platform']}). "
        f"Dreamina's {'launch ' if dre_full['launch'] else ''}credit rate goes lower if you use every credit: "
        f"{rate_money(dre_full['now'])}/s for Seedance 2.6 and {rate_money(dre_flash['now'])}/s for Flash on its "
        f"{dre_full['plan']} plan (${dre_full['first']:,} for the first year). "
        + hf_text + "Affiliate links never change this price order."
    )

    a1 = (
        (f"The cheapest Seedance 2.6 rate at 720p is {rate_money(dre_full['now'])}/s on Dreamina {dre_full['plan']} "
         f"if every credit is used. That rate needs the subscription. " if dre_full["now"] < full720["now"] else "")
        + f"For a few clips, pay as you go: Seedance 2.6 Flash at 720p is {rate_money(flash720['now'])}/s on {flash720['platform']} "
        f"({cost_money(flash720['now'] * CLIP_S)} for {CLIP_S} seconds), and full Seedance 2.6 is {rate_money(full720['now'])}/s "
        f"({cost_money(full720['now'] * CLIP_S)} for {CLIP_S} seconds). "
        f"For steady use, a Dreamina yearly plan is cheaper per second if you spend its credits: "
        + "; ".join(f"{r['plan']} {rate_money(r['now'])}/s for Seedance 2.6, {rate_money(f['now'])}/s for Flash"
                    for r, f in zip(dreamina_rows(g, FULL), dreamina_rows(g, FLASH)))
        + f" at 720p{', at the launch credit rate' if dre_full['launch'] else ''}. Dreamina's page states credit rates for 720p only, "
        "not 1080p or 4K. "
        + (f"For a burst of heavy use, an unlimited window costs nothing per clip: {hf_text}" if hf_unl else "")
        + (f"Dreamina also lists “{dre_unl['source_quote']}” " if dre_unl else "")
    ).strip()

    a_res = (
        f"Resolution changes the price more than the seller does. At 1080p the cheapest is {rate_money(full1080['now'])}/s "
        f"for Seedance 2.6 and {rate_money(flash1080['now'])}/s for Flash ({flash1080['platform']}); at 4K, "
        f"{rate_money(full4k['now'])}/s ({full4k['platform']}). A {MAX_S}-second 4K clip is {cost_money(full4k['now'] * MAX_S)}. "
        f"Flash has no 4K. Test at 720p or with Flash, then render the keeper at the resolution you need."
    )

    n_unl = (hf_unl is not None) + (dre_unl is not None)
    a_unl = ("For a limited time, on " + ("two apps. " if n_unl == 2 else "one app. ")) if n_unl else ""
    if hf_unl:
        a_unl += (f"Higgsfield's pricing page: “{hf_unl['source_quote']}” That line is for Plus annual; Ultra monthly gets 7 days "
                  "and Ultra annual 21. Starter has no unlimited Seedance 2.6, and Plus monthly lists it “On annual plan only”. "
                  "Unlimited works only on higgsfield.ai, not in its API, MCP or CLI. ")
    if dre_unl:
        a_unl += (f"Dreamina: “{dre_unl['source_quote']}” It says to check your account for exact eligibility and access "
                  "dates; signed out, its plan cards still list Seedance 2.5 unlimited days, so the days per plan are not verified. ")
    if not (hf_unl or dre_unl):
        a_unl += "No unlimited Seedance 2.6 window was live when we last checked. "
    a_unl += "None of the pay-as-you-go APIs we checked offers free Seedance 2.6 generations."

    faqs = [
        (QUESTION, a1),
        ("What does Seedance 2.6 cost at 1080p and 4K?", a_res),
        ("Is there unlimited Seedance 2.6?", a_unl),
        ("How do we calculate this?", (
            "Pay-as-you-go rates are the dollars per second each seller's own page states for Seedance 2.6 or Seedance 2.6 "
            "Flash output from text or an image, with no video input. BytePlus's figures are its own 5-second, 16:9 examples. "
            "fal states a price per 1,000 output tokens, so its rate is computed with fal's token formula at 16:9 and marked "
            "estimated. WaveSpeed's 10% off price is used while that offer is live. A Dreamina figure is the first-year plan "
            "price ÷ 12 ÷ monthly credits × credits per second at 720p, and it assumes every credit is used. Clip costs are "
            f"the rate times {CLIP_S} or {MAX_S} seconds. Video input (edits, extensions, video references) is billed extra "
            f"and is not priced here. Earlier seller pages were read on {CHECKED_AT}; WaveSpeed was read on Dec 30, 2026, 9:57 PM ET (6:57 PM PT); KreatorFlow, loopling and MuAPI were read on Dec 28, 2026, 10:15 PM ET (7:15 PM PT); GenMagic was read on Dec 29, 2026, 8:17 PM ET (5:17 PM PT). Seedance 2.6 (not Flash) "
            "is also on its model page and in the credit calculator. The full method is on the about page."
        )),
    ]

    deals = []
    if rate_deal:
        deals.append(f"Dreamina launch rate: “{e(DREAMINA_FROM_QUOTE)}”. The from-prices match its cheapest credit, "
                     f"the Ultra yearly plan. No end date is stated ({src(DREAMINA, 'Dreamina Seedance 2.6')}).")
    if dre_unl:
        deals.append(f"Dreamina unlimited: up to 30 days of unlimited 720p Seedance 2.6 and Flash on Advanced, Ultra and Team "
                     f"annual plans. Dreamina's launch post said up to 14 days; its page says 30, and we follow the page.")
    if hf_unl:
        deals.append(f"Higgsfield unlimited: buy by {timefmt.day_label(hf_unl['end'])} ({src(HF_PLANS_MD, 'Higgsfield pricing')}).")
    if wave_deal:
        deals.append(f"WaveSpeed: {wave_deal['percent']}% off every Seedance 2.6 endpoint, no end date stated "
                     f"({src(WAVE_ALL, 'WaveSpeed Seedance 2.6')}).")

    hidden = [
        ("Video input costs extra",
         f"Editing, extending or using a video reference bills the input video too. BytePlus counts input plus output "
         f"seconds in its token formula ({src(BYTEPLUS, 'BytePlus')}), and WaveSpeed lists reference + output prices "
         f"({src(WAVE, 'WaveSpeed')}). The table prices text or image to video only."),
        ("Clip length is what you pay for",
         f"You pick {MIN_S} to {MAX_S} seconds and pay for all of it. A {MIN_S}-second Flash test at 720p is "
         f"{cost_money(flash720['now'] * MIN_S)}; a {MAX_S}-second 4K take you throw away is {cost_money(full4k['now'] * MAX_S)}."),
        ("Promotions", " ".join(deals) if deals else "No Seedance 2.6 promotion was live when we last checked."),
        ("Credit plans",
         "Dreamina's yearly prices are first-year prices; each renews higher. Plan rates assume every credit is used on "
         "Seedance 2.6, and the launch rate is for “eligible members”."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{body}</p>" for t, body in hidden)
    not_listed = "".join(f"<li>{e(name)}: {e(why)} ({src(url, name)}).</li>" for name, url, why in NOT_LISTED)

    unknown = ["Higgsfield's credit cost for Seedance 2.6, which its pricing page does not list yet",
               "Dreamina's 1080p and 4K credit rates, and which accounts count as “eligible”"]
    if rate_deal:
        unknown.append("when Dreamina's launch credit rate ends")
    if dre_unl:
        unknown.append("how many unlimited days each Dreamina plan gets")
    unknown_text = "; ".join(unknown) + ". Invented figures are not shown for those gaps."

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seedance 2.6 seller pages checked {e(CHECKED_AT)}. WaveSpeed checked Dec 30, 2026, 9:57 PM ET (6:57 PM PT). KreatorFlow, loopling and MuAPI checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
{contests_page.for_model(g, "seedance-2-6")}
<p>Related: <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> · <a href="{root("/guides/seedance-2-5-unlimited/")}">unlimited Seedance 2.5 plans</a> · <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing</a> · <a href="{root("/guides/fal-ai-pricing/")}">fal pricing</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Every Seedance 2.6 price at 720p, cheapest first</h2>
<p>Dollars per second of 720p output, lowest first, with the cost of a {CLIP_S}-second clip and a full {MAX_S}-second clip. Dreamina plan rates assume every paid credit is used.</p>
{table("720p")}

<h2>1080p prices</h2>
{table("1080p")}

<h2>4K prices (Seedance 2.6 only)</h2>
{table("4K")}
<p>Who each option suits: {e(cheapest(g, FULL, "720p")["platform"])} for the lowest pay-as-you-go 720p price in this table; BytePlus if you want the rate straight from ByteDance; WaveSpeed or fal if you already use them for other models; a Dreamina yearly plan if you will spend its credits on Seedance; a Higgsfield plan if you want a short burst of unlimited clips up to 1080p.</p>

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_res)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_unl)} <span class="small">({src(HF_PLANS_MD, "Higgsfield pricing")}, {src(DREAMINA, "Dreamina Seedance 2.6")})</span></p>

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> the rates in the price tables, with the page's wording under each row's source link. WaveSpeed was read Dec 30, 2026, 9:57 PM ET (6:57 PM PT). KreatorFlow, loopling and MuAPI were read Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): Seedance 2.6 $0.2463 / $0.60645 / $0.9855 per second at 720p / 1080p / 4K, and Seedance 2.6 Flash $0.09897 / $0.1989 at 720p / 1080p. Audio does not change those rates.</p>
<p><b>Checked, but no Seedance 2.6 price shown:</b></p>
<ul class="small">{not_listed}</ul>
<p><b>Unknown:</b> {e(unknown_text)}</p>
{g["how_block"](faqs[3][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
