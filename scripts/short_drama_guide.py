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
import timefmt

PATH = "/guides/ai-short-drama-generator-cost/"
LABEL = "AI short drama cost"
PHRASE = "Best AI short drama generators: cost per episode compared"
QUESTION = "What does a 1-minute AI short drama episode cost?"

CHECKED = "2026-12-13"
CHECKED_AT = "Dec 13, 2026, 1:45 PM ET (10:45 AM PT)"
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

# Plans, from higgsfield.ai/pricing.md ("Last updated: 2026-12-13").
# (name, billing, $ per month, credits per month, quote)
HF_PLANS = [
    ("Plus", "annual", 35, 1200, "Plus | 1,200 | $59/mo | $35/mo, billed $420 yearly"),
    ("Plus", "monthly", 59, 1200, "Plus | 1,200 | $59/mo"),
    ("Ultra 3,000", "annual", 59, 3000, "Ultra | 3,000 | $89 first month, then $129/mo | $59/mo, billed $708 yearly"),
    ("Ultra 3,000", "monthly", 129, 3000, "Ultra | 3,000 | $89 first month, then $129/mo"),
    ("Ultra 6,000", "annual", 110, 6000, "Ultra | 6,000 | $160 first month, then $250/mo | $110/mo, billed $1,320 yearly"),
    ("Ultra 9,000", "annual", 150, 9000, "Ultra | 9,000 | $229 first month, then $375/mo | $150/mo, billed $1,800 yearly"),
]
HF_MAIN = ("Ultra 3,000", "annual")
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

COMPETITORS = [
    {
        "seller": "Topview Ultra (annual)",
        "tool": "Drama Studio",
        "drama_url": TOPVIEW_DRAMA,
        "url": TOPVIEW_PRICING,
        "year_usd": 599.90,
        "credits_month": 500,
        "cps": {"480p": 2.24 / 4, "720p": 4.8 / 4, "1080p": 11.84 / 4},
        "approx": False,
        "quote": ("Ultra $150 $50/mo $599.9 billed annually · 500 credits/mo · Seedance 2.5 1080p 11.84 credits/4s · "
                  "720p 4.8 credits/4s · 480p 2.24 credits/4s · Seedance 2.5 -20% : 720P $3.60/30s"),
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


def hf_plan(name, billing):
    for p in HF_PLANS:
        if p[0] == name and p[1] == billing:
            return p
    raise KeyError((name, billing))


def per_credit(usd_month, credits):
    return usd_month / credits


def hf_credits(res, seconds=EPISODE_S):
    return HF_CPS[res] * seconds


def hf_pass(res, plan=HF_MAIN):
    p = hf_plan(*plan)
    return hf_credits(res) * per_credit(p[2], p[3])


def api_pass(res):
    return HF_API[res] * EPISODE_S


def comp_per_credit(c):
    return c["year_usd"] / (c["credits_month"] * 12)


def comp_pass(c, res):
    return c["cps"][res] * EPISODE_S * comp_per_credit(c)


def openart_per_min(plan_row, annual=True):
    _, a, m, minutes = plan_row
    return (a if annual else m) / minutes


def launch_passes():
    """Higgsfield's own $/finished-minute figure, as full 1080p passes on the main plan."""
    cost = hf_pass("1080p")
    return HF_LAUNCH_LOW / cost, HF_LAUNCH_HIGH / cost


def cheapest_pass(res):
    """(seller, $) for one 60 s pass at res, among sellers with a stated per-second credit rate."""
    rows = [("Higgsfield Ultra 3,000 (annual)", hf_pass(res))]
    rows += [(c["seller"], comp_pass(c, res)) for c in COMPETITORS]
    return sorted(rows, key=lambda r: r[1])[0]


def blurb(g):
    cm = g["cost_money"]
    return (
        f"One pass of a 60-second episode with Seedance 2.5 costs {cm(hf_pass('720p'))} at 720p on Higgsfield Ultra (annual), "
        f"{cm(api_pass('720p'))} on Higgsfield's API, and {cm(comp_pass(COMPETITORS[0], '720p'))} on Topview Ultra. "
        "Most episodes take more than one try."
    )


def description(g):
    cm = g["cost_money"]
    options = [
        f"A 1-minute AI short drama episode costs {cm(hf_pass('720p'))} per try at 720p on Higgsfield. "
        f"Tries, API cost, and Topview, invideo and OpenArt, checked {checked_label()}.",
        "What an AI short drama episode costs per try on Higgsfield, its API, Topview, invideo and OpenArt, and how many tries to expect.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root, rate_money, cost_money, outbound = g["e"], g["root"], g["rate_money"], g["cost_money"], g["outbound"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def usd4(v):
        return f"${v:.4f}"

    def details(text, url, label):
        return (f'<details class="src"><summary>source</summary><div class="math">'
                f'Page lists: {e(text)} {src(url, label)} · {e(CHECKED)}</div></details>')

    main = hf_plan(*HF_MAIN)
    main_pc = per_credit(main[2], main[3])
    hf_cta = src(HF_SHORT_DRAMA, "Open Higgsfield Short Drama")
    hf_plans_link = src(HF_PRICING, "Higgsfield pricing")
    lo, hi = launch_passes()
    cheap720 = cheapest_pass("720p")
    cheap1080 = cheapest_pass("1080p")

    # 1. Subscription first: credits and dollars per 60 s pass, every plan.
    plan_rows = ""
    for name, billing, usd, credits, quote in HF_PLANS:
        pc = per_credit(usd, credits)
        cells = "".join(f'<td class="num">{cost_money(hf_credits(r) * pc)}</td>' for r in RES)
        passes = credits / hf_credits("720p")
        plan_rows += (
            f"<tr><td>{e(name)}</td><td>{e(billing)}</td><td class=\"num\">{cost_money(usd)}/mo</td>"
            f"<td class=\"num\">{credits:,}</td><td class=\"num\">{rate_money(pc)}</td>{cells}"
            f"<td class=\"num\">{passes:.1f}</td>"
            f"<td>{details(quote, HF_PRICING_MD, 'Higgsfield pricing')}</td></tr>"
        )
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Plan</th><th>Billing</th><th>Price</th>'
        "<th>Credits / month</th><th>$ / credit</th><th>60 s at 480p</th><th>60 s at 720p</th><th>60 s at 1080p</th>"
        f"<th>720p episodes / month (1 try)</th><th>Source</th></tr></thead><tbody>{plan_rows}</tbody></table></div>"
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
            f"<td class=\"num\">{hf_credits('720p') * n:,}</td><td class=\"num\">{cost_money(hf_pass('720p') * n)}</td>"
            f"<td class=\"num\">{hf_credits('1080p') * n:,}</td><td class=\"num\">{cost_money(hf_pass('1080p') * n)}</td></tr>"
        )
    try_table = (
        '<div class="tblwrap fit"><table id="tries-table"><thead><tr><th>Full passes</th><th>Credits at 720p</th>'
        "<th>Cost at 720p</th><th>Credits at 1080p</th><th>Cost at 1080p</th></tr></thead>"
        f"<tbody>{try_rows}</tbody></table></div>"
    )
    draft_credits = {n: hf_credits("480p") * n for n in (2, 3, 4)}

    # 3. API.
    api_rows = ""
    for r in RES:
        api_rows += (
            f"<tr><td>{e(r)}</td><td class=\"num\">{usd4(HF_API[r])}</td><td class=\"num\">{cost_money(api_pass(r))}</td>"
            f"<td class=\"num\">{cost_money(hf_pass(r))}</td><td class=\"num\">{api_pass(r) / hf_pass(r):.1f}×</td></tr>"
        )
    api_table = (
        '<div class="tblwrap fit"><table id="api-table"><thead><tr><th>Resolution</th><th>Higgsfield API $/s</th>'
        "<th>API, 60 s</th><th>Ultra 3,000 (annual), 60 s</th><th>API costs</th></tr></thead>"
        f"<tbody>{api_rows}</tbody></table></div>"
        f'<p class="small">API page lists: {e(HF_API_QUOTE)} ({src(HF_API_SD25, "Higgsfield API, Seedance 2.5")}, read {e(CHECKED_AT)}).</p>'
    )
    api_3 = api_pass("720p") * 3
    api_draft = api_pass("480p") * 3 + api_pass("1080p")

    # 4. Competitors.
    comp_rows = (
        f"<tr><td>{g['plat_link']('Higgsfield', HF_SHORT_DRAMA)} Ultra 3,000 (annual)</td><td>Short Drama Studio</td>"
        f'<td class="num">{rate_money(main_pc)}</td>'
        + "".join(f'<td class="num">{cost_money(hf_pass(r))}</td>' for r in RES)
        + f"<td>{details(main[4] + ' · ' + HF_CPS_QUOTE, HF_PRICING_MD, 'Higgsfield pricing')}</td></tr>"
    )
    for c in COMPETITORS:
        pre = "~" if c["approx"] else ""
        comp_rows += (
            f"<tr><td>{src(c['url'], c['seller'])}</td><td>{src(c['drama_url'], c['tool'])}</td>"
            f'<td class="num">{rate_money(comp_per_credit(c))}</td>'
            + "".join(f'<td class="num">{pre}{cost_money(comp_pass(c, r))}</td>' for r in RES)
            + f"<td>{details(c['quote'] + (' ' + c['note'] if c.get('note') else ''), c['url'], c['seller'] + ' pricing')}</td></tr>"
        )
    oa_lo = min(openart_per_min(p) for p in OPENART["plans"])
    oa_hi = max(openart_per_min(p) for p in OPENART["plans"])
    comp_rows += (
        f"<tr><td>{src(OPENART['url'], OPENART['seller'])}</td><td>{src(OPENART['drama_url'], 'AI Drama Generator')}</td>"
        f'<td class="num">not stated</td><td colspan="3">~{cost_money(oa_lo)} to ~{cost_money(oa_hi)} per Director minute; resolution and model not stated</td>'
        f"<td>{details(OPENART['quote'], OPENART['url'], 'OpenArt pricing')}</td></tr>"
        f"<tr><td>{src(PICSART_DRAMA, 'Picsart')}</td><td>AI Microdrama agent</td>"
        '<td class="num">not stated</td><td colspan="3">not published per episode (not verified)</td><td></td></tr>'
    )
    comp_table = (
        '<div class="tblwrap fit"><table id="drama-tools-table"><thead><tr><th>Seller and plan</th><th>Drama tool</th>'
        "<th>$ / credit</th><th>60 s at 480p</th><th>60 s at 720p</th><th>60 s at 1080p</th><th>Source</th></tr></thead>"
        f"<tbody>{comp_rows}</tbody></table></div>"
    )

    lead = (
        f"On a Higgsfield subscription, one pass of a 60-second episode with Seedance 2.5 costs {hf_credits('480p')} credits at 480p, "
        f"{hf_credits('720p')} at 720p and {hf_credits('1080p')} at 1080p. On Ultra 3,000 (annual), that is "
        f"{cost_money(hf_pass('480p'))}, {cost_money(hf_pass('720p'))} and {cost_money(hf_pass('1080p'))}. "
        f"Few episodes come out right on the first pass. Expect 2 to 5 passes, so {cost_money(hf_pass('720p') * 2)} to "
        f"{cost_money(hf_pass('720p') * 5)} an episode at 720p. The same 720p pass on Higgsfield's pay-as-you-go API is {cost_money(api_pass('720p'))}. "
        f"Higgsfield is not the cheapest per pass: {cheap720[0]} is {cost_money(cheap720[1])} at 720p."
    )

    a1 = (
        f"{cost_money(hf_pass('720p'))} per pass at 720p and {cost_money(hf_pass('1080p'))} at 1080p on Higgsfield Ultra 3,000 (annual), "
        f"if you use every credit. With 2 to 5 passes, a 720p episode costs {cost_money(hf_pass('720p') * 2)} to "
        f"{cost_money(hf_pass('720p') * 5)}. On Higgsfield's API the same pass is {cost_money(api_pass('720p'))} at 720p and "
        f"{cost_money(api_pass('1080p'))} at 1080p."
    )
    a_tries = (
        "There is no published average, so treat this as a range. One pass is the best case and rarely the real one. "
        "Plan on at least two for a 1-minute episode, and a scene that fights you can push it to five. "
        f"Higgsfield's own launch post gives a cost of {HF_LAUNCH_QUOTE}. On Ultra 3,000 (annual), "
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
        f"More. Higgsfield's API bills Seedance 2.5 per second with no plan: {usd4(HF_API['480p'])} at 480p, "
        f"{usd4(HF_API['720p'])} at 720p and {usd4(HF_API['1080p'])} at 1080p. A 60-second 720p pass is "
        f"{cost_money(api_pass('720p'))}, {api_pass('720p') / hf_pass('720p'):.1f}× the Ultra 3,000 (annual) credit cost. "
        "The API makes sense for automation, not for one person making a series by hand."
    )
    a_comp = (
        f"Yes. Topview has Drama Studio, invideo has an AI Microdrama agent, OpenArt has an AI Drama Generator built on Director, "
        f"and Picsart has an AI Microdrama agent. Per 60-second pass with Seedance 2.5, Topview Ultra (annual) is "
        f"{cost_money(comp_pass(COMPETITORS[0], '720p'))} at 720p and invideo (annual) is about {cost_money(comp_pass(COMPETITORS[1], '720p'))}, "
        f"against {cost_money(hf_pass('720p'))} on Higgsfield. At 1080p the cheapest is {cheap1080[0]} at about {cost_money(cheap1080[1])}. "
        "OpenArt sells Director by the minute without stating the model or resolution, and Picsart publishes no per-episode price."
    )
    a_unlim = (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield website, "
        "one generation at a time. That makes extra 480p tries free in Higgsfield's regular video generator. Higgsfield does not say whether "
        "Short Drama Studio's 480p drafts count as unlimited, so this page does not price them at $0 (not verified)."
    )
    a_how = (
        f"An episode is {EPISODE_S} seconds of finished vertical video, and a pass is generating all of it once with Seedance 2.5. "
        "A plan's cost per credit is its monthly price ÷ its monthly credits, so it assumes you use every credit you pay for. "
        "Script analysis, casting and planning cost extra on Higgsfield and are not in the per-pass figures. Competitor figures use each "
        "seller's own credits per second for Seedance 2.5 on its pricing page; their drama tools publish no separate episode price. "
        f"Pages were read {CHECKED_AT}. The full method is on the about page."
    )

    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI short drama episode take?", a_tries),
        ("What is Higgsfield Short Drama Studio?", a_studio),
        ("Does the Higgsfield API cost more than a subscription?", a_api),
        ("Do other tools have a short drama studio?", a_comp),
        ("Does unlimited Seedance 2.5 Draft make tries free?", a_unlim),
        ("How do we calculate this?", a_how),
    ]

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>One pass of a 1-minute episode on Higgsfield</b> is {hf_credits('720p')} credits at 720p ({cost_money(hf_pass('720p'))} on Ultra 3,000, annual) and {hf_credits('1080p')} credits at 1080p ({cost_money(hf_pass('1080p'))}).</li>
<li><b>Expect 2 to 5 passes.</b> At 720p that is {cost_money(hf_pass('720p') * 2)} to {cost_money(hf_pass('720p') * 5)} an episode. Draft at 480p ({hf_credits('480p')} credits a pass) and go to 1080p once.</li>
<li><b>The API costs more.</b> {cost_money(api_pass('720p'))} for the same 720p pass, {api_pass('720p') / hf_pass('720p'):.1f}× the plan cost.</li>
<li><b>Higgsfield is not the cheapest per pass.</b> {e(cheap720[0])} is {cost_money(cheap720[1])} at 720p. Higgsfield's case is the Short Drama Studio workflow and unlimited 480p Seedance 2.5 Draft on annual plans.</li>
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Try it.</b> {hf_cta}, upload a script and check the cost on each button before you spend.</li>
<li><b>Pick a plan.</b> Current plans are on {hf_plans_link}. Ultra on annual billing has the lowest cost per credit.</li>
<li><b>Skip Starter for this.</b> Higgsfield's Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>Compare Seedance 2.5 sellers.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> lists every per-second price we track.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seller pages checked {e(CHECKED_AT)}. Higgsfield lists these as its best prices right now, so check {hf_plans_link} before you buy. Affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/cheapest-seedance-2-5/")}">cheapest Seedance 2.5</a> · <a href="{root("/guides/seedance-2-5-unlimited/")}">unlimited Seedance 2.5</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Higgsfield subscription: cost per 60-second pass</h2>
<p>Seedance 2.5 bills the same credits per second whether audio is on or off, and the price grows in a straight line with length.</p>
{credit_table}
<p>Each plan's cost per credit, and what one 60-second pass costs on it. The last column is how many 720p passes the plan's monthly credits cover.</p>
{plan_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)} <span class="small">Sources: {src(HF_LAUNCH, "Higgsfield launch post")}, quote “{e(HF_LAUNCH_QUOTE)}”; {src(PELTON, "James Pelton")}, quote “{e(PELTON_QUOTE)}”.</span></p>
<p>Full passes on Higgsfield Ultra 3,000 (annual), at {rate_money(main_pc)} a credit:</p>
{try_table}
<p>A cheaper way to spend the tries: draft at 480p and finish once. Three 480p drafts are {draft_credits[3]:,} credits, so three drafts plus one 1080p pass is {draft_credits[3] + hf_credits('1080p'):,} credits ({cost_money((draft_credits[3] + hf_credits('1080p')) * main_pc)}), against {hf_credits('1080p') * 3:,} credits for three 1080p passes. Fix one scene at a time when you can: regenerating a 10-second clip at 720p is {HF_CPS['720p'] * 10} credits, not {hf_credits('720p')}.</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_studio)} {hf_cta}.</p>
<p class="small">Sources: {src(HF_SD_BLOG, "Short Drama Studio walkthrough")} (Nov 15, 2026), {src(HF_SD_HOWTO, "how to make an AI short drama series")} (Nov 17, 2026). One creator's 720p episode had its clips “quoted at {PELTON_720_CLIPS} credits” before anything was charged ({src(PELTON, "James Pelton")}); at {HF_CPS['720p']} credits a second that is {PELTON_720_CLIPS // HF_CPS['720p']} seconds of clips, our arithmetic.</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_api)}</p>
{api_table}
<p>With 3 passes at 720p, the API is {cost_money(api_3)} an episode. Three 480p drafts plus one 1080p pass on the API is {cost_money(api_draft)}.</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_comp)}</p>
<p>One 60-second pass with Seedance 2.5, on each seller's cheapest annual tier that includes it. “~” marks figures the seller labels approximate.</p>
{comp_table}
<p class="small">Topview and invideo publish credits per second for Seedance 2.5, but not which model their drama tools use for each clip. OpenArt figures are its own “~” minutes of Director per month.</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>What this page does not cover</h2>
<p>Picture quality, voice and music. Script analysis, casting and planning add credits on Higgsfield (one creator's came to {sum(v for _, v in PELTON_STEPS[:3])} credits for one episode). Monthly billing costs more per credit: Higgsfield Ultra 3,000 monthly is {rate_money(per_credit(129, 3000))} a credit, so a 720p pass is {cost_money(hf_credits('720p') * per_credit(129, 3000))}.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
