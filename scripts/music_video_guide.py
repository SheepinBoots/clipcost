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

import timefmt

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

# Freebeat: monthly plans as listed (a limited-time discount), and its public credit table.
FREEBEAT_PLANS = [("Pro (monthly)", 26.99, 10000), ("Ultimate (monthly)", 39.99, 19000)]
FREEBEAT_LIPSYNC_CPS = 8
FREEBEAT_QUOTE = ("Pro $26.99 Limited: 23% OFF $34.99 /month · 10,000 credits/mo. · Ultimate $39.99 Limited: 20% OFF "
                  "$49.99 /month · 19,000 credits/mo. · Lip Sync Video 8 Per second of video")

TRIES = [1, 2, 3, 5]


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


def freebeat_lipsync(row):
    _, usd, credits = row
    return float(Decimal(FREEBEAT_LIPSYNC_CPS * SONG_S) * Decimal(str(usd)) / Decimal(credits))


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
        f"One pass of a 3-minute music video costs {cm(hf_pass(g, 'sd25-720p'))} with Seedance 2.5 at 720p on Higgsfield "
        f"{plan_label(plan(g, HF_MAIN))}, {cm(api_pass('sd25-720p'))} on Higgsfield's API, and "
        f"{cm(hf_pass(g, 'k4-1080p'))} with Kling 4.0 at 1080p. Most songs take more than one try."
    )


def description(g):
    cm = g["cost_money"]
    options = [
        f"A 3-minute AI music video costs {cm(hf_pass(g, 'sd25-720p'))} per try at 720p on Higgsfield. "
        f"Tries, API cost, Neural Frames and Freebeat, checked {checked_label()}.",
        "What a 3-minute AI music video costs per try on Higgsfield, its API, Neural Frames and Freebeat, and how many tries to expect.",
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
        f"<th>Credits for 180 s</th><th>180 s on {e(main_name)}</th></tr></thead><tbody>{credit_rows}</tbody></table></div>"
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
            f"<td>{details(quote, p.get('source_url') or HF_PRICING, 'Higgsfield pricing', p.get('checked') or CHECKED, 'Price catalog row')}</td></tr>"
        )
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Plan</th><th>Price</th>'
        "<th>Credits / month</th><th>$ / credit</th><th>Seedance 2.5 720p, 180 s</th><th>Seedance 2.5 1080p, 180 s</th>"
        "<th>Kling 4.0 1080p, 180 s</th><th>Seedance 720p songs / month (1 try)</th><th>Source</th></tr></thead>"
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
        + "".join(f"<th>Credits, {e(HF_LABEL[k])}</th><th>Cost, {e(HF_LABEL[k])}</th>" for k in try_keys)
        + f"</tr></thead><tbody>{try_rows}</tbody></table></div>"
    )
    drafts3 = hf_credits("sd25-480p") * 3
    draft_plan = drafts3 + hf_credits("sd25-1080p")
    shot10 = HF_CPS["sd25-720p"] * 10

    # 3. API.
    api_rows = ""
    for k, label, _ in HF_FOOTAGE:
        api_rows += (
            f"<tr><td>{e(label)}</td><td class=\"num\">{usd4(HF_API[k])}</td><td class=\"num\">{cost_money(api_pass(k))}</td>"
            f"<td class=\"num\">{cost_money(hf_pass(g, k))}</td><td class=\"num\">{api_pass(k) / hf_pass(g, k):.1f}×</td></tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table id="api-table"><thead><tr><th>Model and resolution</th><th>Higgsfield API $/s</th>'
        f"<th>API, 180 s</th><th>{e(main_name)}, 180 s</th><th>API costs</th></tr></thead>"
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
        f"<td>{details(HF_CPS_QUOTE + ' · ' + HF_LIPSYNC_QUOTE, HF_MV_BLOG, 'Higgsfield', prefix='Higgsfield estimator and blog')}</td></tr>"
    )
    for row in NF_PLANS:
        comp_rows += (
            f"<tr><td>{src(NF_PRICING, 'Neural Frames ' + row[0])}</td><td>Autopilot</td>"
            f'<td class="num">{rate_money(nf_per_credit(row))}</td>'
            f'<td class="num">{cost_money(nf_song("Seedance 2.5", row))} (resolution not stated)</td>'
            f'<td class="num">{cost_money(nf_song("Kling 4.0", row))} (resolution not stated)</td>'
            '<td class="num">not stated</td>'
            f"<td>{details(NF_QUOTE, NF_PRICING, 'Neural Frames pricing')}</td></tr>"
        )
    for row in FREEBEAT_PLANS:
        comp_rows += (
            f"<tr><td>{src(FREEBEAT_PRICING, 'Freebeat ' + row[0])}</td><td>AI music video generator</td>"
            f'<td class="num">{rate_money(row[1] / row[2])}</td>'
            '<td class="num">not in its public credit table (not verified)</td><td class="num">not in its public credit table (not verified)</td>'
            f'<td class="num">{cost_money(freebeat_lipsync(row))}</td>'
            f"<td>{details(FREEBEAT_QUOTE, FREEBEAT_PRICING, 'Freebeat pricing')}</td></tr>"
        )
    comp_table = (
        '<div class="tblwrap fit"><table id="music-video-tools-table"><thead><tr><th>Seller and plan</th><th>Music video tool</th>'
        "<th>$ / credit</th><th>Seedance 2.5, 180 s</th><th>Kling 4.0, 180 s</th><th>Lip sync, 180 s</th><th>Source</th></tr></thead>"
        f"<tbody>{comp_rows}</tbody></table></div>"
    )
    nf_sd_ninja = nf_song("Seedance 2.5", ninja)
    nf_k4_ninja = nf_song("Kling 4.0", ninja)

    lead = (
        f"On a Higgsfield subscription, one pass of a 3-minute music video costs {num(hf_credits('sd25-720p'))} credits with "
        f"Seedance 2.5 at 720p, {num(hf_credits('sd25-1080p'))} at 1080p, or {num(hf_credits('k4-1080p'))} with Kling 4.0 at 1080p. "
        f"On {main_name}, that is {cost_money(hf_pass(g, 'sd25-720p'))}, {cost_money(hf_pass(g, 'sd25-1080p'))} and "
        f"{cost_money(hf_pass(g, 'k4-1080p'))}. Lip-syncing the whole song adds {num(lipsync_credits())} credits "
        f"({cost_money(credits_usd(g, lipsync_credits()))}). Few songs come out right in one pass: plan on 2 to 3, so "
        f"{cost_money(hf_pass(g, 'sd25-720p', n=2))} to {cost_money(hf_pass(g, 'sd25-720p', n=3))} at 720p with Seedance 2.5. "
        f"The same 720p pass on Higgsfield's pay-as-you-go API is {cost_money(api_pass('sd25-720p'))}."
    )

    a1 = (
        f"{cost_money(hf_pass(g, 'sd25-720p'))} per pass with Seedance 2.5 at 720p, {cost_money(hf_pass(g, 'sd25-1080p'))} at 1080p, "
        f"and {cost_money(hf_pass(g, 'k4-1080p'))} with Kling 4.0 at 1080p, on Higgsfield {main_name}, if you use every credit. "
        f"Lip sync for the full 180 seconds adds {cost_money(credits_usd(g, lipsync_credits()))}. With 2 to 3 passes, a 720p Seedance 2.5 "
        f"video costs {cost_money(hf_pass(g, 'sd25-720p', n=2))} to {cost_money(hf_pass(g, 'sd25-720p', n=3))}. "
        f"On Higgsfield's API the same 720p pass is {cost_money(api_pass('sd25-720p'))}."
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
        f"More. Higgsfield's API bills per second with no plan: Seedance 2.5 is {usd4(HF_API['sd25-720p'])} at 720p and "
        f"{usd4(HF_API['sd25-1080p'])} at 1080p, Kling 4.0 is {usd4(HF_API['k4-1080p'])} at 1080p. A 180-second 720p Seedance 2.5 "
        f"pass is {cost_money(api_pass('sd25-720p'))}, {api_pass('sd25-720p') / hf_pass(g, 'sd25-720p'):.1f}× the {main_name} credit cost. "
        "The API pricing page lists no lip-sync model, so a full music video with singing needs the web app or another tool. "
        "The API makes sense for automation, not for one artist making one video."
    )
    a_comp = (
        "Yes. Neural Frames has Autopilot, which builds a full music video from your song, and Freebeat sells an AI music video "
        "generator. Neural Frames publishes a cost for a 3-minute song: "
        f"{NF_SONG['Seedance 2.5'][0]:,} credits with Seedance 2.5 and {NF_SONG['Kling 4.0'][0]:,} with Kling 4.0. On Neural Ninja (yearly) "
        f"that is {cost_money(nf_sd_ninja)} and {cost_money(nf_k4_ninja)}, against {cost_money(hf_pass(g, 'sd25-720p'))} (720p) and "
        f"{cost_money(hf_pass(g, 'k4-1080p'))} (1080p) on Higgsfield {main_name}. Neural Frames does not state the resolution, and its "
        "price includes the automatic edit. Freebeat lists lip sync at "
        f"{FREEBEAT_LIPSYNC_CPS} credits a second ({cost_money(freebeat_lipsync(fb_ult))} for 180 s on Ultimate, monthly), but its public "
        "credit table has no Seedance 2.5 or Kling 4.0 rate and no price per music video."
    )
    a_unlim = (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield website, "
        "one generation at a time. That makes extra 480p test shots free in the regular video generator. Higgsfield says unlimited "
        "and free generations do not work in MCP, Canvas or Supercomputer, and it does not say whether MV Director counts, so this "
        "page does not price drafts at $0 there (not verified)."
    )
    a_how = (
        f"A music video here is {SONG_S} seconds of finished footage, and a pass is generating all of it once. "
        "A plan's cost per credit is its monthly price ÷ its monthly credits, so it assumes you use every credit you pay for. "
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
        ("Do other tools have an AI music video generator?", a_comp),
        ("Does unlimited Seedance 2.5 Draft make tries free?", a_unlim),
        ("How do we calculate this?", a_how),
    ]

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>One pass of a 3-minute song on Higgsfield</b> is {num(hf_credits('sd25-720p'))} credits with Seedance 2.5 at 720p ({cost_money(hf_pass(g, 'sd25-720p'))} on {e(main_name)}) or {num(hf_credits('k4-1080p'))} credits with Kling 4.0 at 1080p ({cost_money(hf_pass(g, 'k4-1080p'))}).</li>
<li><b>Expect 2 to 3 passes.</b> At 720p with Seedance 2.5 that is {cost_money(hf_pass(g, 'sd25-720p', n=2))} to {cost_money(hf_pass(g, 'sd25-720p', n=3))}. Test shots at 480p ({num(hf_credits('sd25-480p'))} credits a song) and finish once.</li>
<li><b>Lip sync is cheap next to the footage.</b> {num(lipsync_credits())} credits ({cost_money(credits_usd(g, lipsync_credits()))}) for the whole song with Kling Avatars 2.0.</li>
<li><b>The API costs more.</b> {cost_money(api_pass('sd25-720p'))} for the same 720p Seedance 2.5 pass, {api_pass('sd25-720p') / hf_pass(g, 'sd25-720p'):.1f}× the plan cost, and it lists no lip-sync model.</li>
<li><b>Neural Frames costs more per pass but edits for you.</b> Its Autopilot prices a 3-minute Seedance 2.5 video at {NF_SONG['Seedance 2.5'][0]:,} credits ({cost_money(nf_sd_ninja)} on Neural Ninja, yearly).</li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Pick a plan.</b> {hf_cta}. Ultra on annual billing has the lowest cost per credit.</li>
<li><b>Sync the vocals.</b> {hf_lipsync} shows each model's cost on the Generate button before you spend.</li>
<li><b>Skip Starter for this.</b> Higgsfield's Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>Compare per-second prices.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> and <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> list every seller we track.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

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
<p>Each plan's cost per credit, and what one 180-second pass costs on it. The second-to-last column is how many full 720p Seedance 2.5 passes the plan's monthly credits cover.</p>
{plan_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)}</p>
<p>Full passes on Higgsfield {e(main_name)}, at {rate_money(main_pc)} a credit:</p>
{try_table}
<p>A cheaper way to spend the tries: test at 480p and finish once. Three 480p Seedance 2.5 drafts of the song are {num(drafts3)} credits, so three drafts plus one 1080p pass is {num(draft_plan)} credits ({cost_money(credits_usd(g, draft_plan))}), against {num(hf_credits('sd25-1080p') * 3)} credits for three 1080p passes. Redo one shot at a time: a 10-second clip at 720p is {num(shot10)} credits, not {num(hf_credits('sd25-720p'))}.</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_studio)} {src(HF_MV_DIRECTOR, "Open MV Director")} · {hf_lipsync}.</p>
<p class="small">Sources: {src(HF_MV_DIRECTOR, "MV Director")} (its FAQ: generating “consumes Higgsfield credits”, no amount given), {src(HF_MV_BLOG, "Higgsfield: best AI music video generators")} (Dec 5, 2026), {src(HF_ARTIST_BLOG, "Higgsfield: AI music video with a real artist")} (Oct 1, 2026). Read {e(CHECKED_AT)}.</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_api)}</p>
{api_table}
<p>With 3 passes at 720p, Seedance 2.5 on the API is {cost_money(api_3)} a song. Three 480p drafts plus one 1080p pass on the API is {cost_money(api_draft)}. Model list: {src(HF_API_PRICING, "Higgsfield API pricing")}.</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_comp)}</p>
<p>One 180-second pass on each seller, at its own published rate. Higgsfield is {e(main_name)}; Neural Frames is its yearly plans; Freebeat lists monthly plans at a limited-time discount.</p>
{comp_table}
<p class="small">Neural Frames' own table shows {cost_money(NF_SONG['Seedance 2.5'][1])} (Ninja) and {cost_money(NF_SONG['Seedance 2.5'][2])} (Nirvana) for Seedance 2.5, and {cost_money(NF_SONG['Kling 4.0'][1])} and {cost_money(NF_SONG['Kling 4.0'][2])} for Kling 4.0, for “video duration only”; the figures above price every credit it lists, scene images included. Its calculator prices one render of the song and does not mention retries.</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>What this page does not cover</h2>
<p>Picture quality, making the song, editing and upscaling. Monthly billing costs more per credit: Higgsfield {e(plan_label(plan(g, 'hf-ultra-monthly')))} is {rate_money(per_credit(plan(g, 'hf-ultra-monthly')))} a credit, so a 720p Seedance 2.5 pass is {cost_money(hf_pass(g, 'sd25-720p', 'hf-ultra-monthly'))}.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
