"""Guide: Best AI short drama generators, cost per episode compared.

Imported by scripts/build_site.py. Prices a 1-minute vertical short drama (micro drama) episode as a
whole project with project_cost: shots x tries, at every seller of every model we track, as what a
buyer actually pays (pay-as-you-go per second; plans as whole bills, no rollover). Then a series
(several episodes a month), the ways to spend less, Higgsfield Short Drama Studio, and the other
tools that sell a drama workflow.

The typed figures below (Higgsfield's launch figure, one creator's episode, Topview, invideo,
OpenArt, Picsart) were read on each seller's own page at CHECKED_AT and carry their quotes. A tool
that publishes no price is listed as "not published", never guessed. Tries are planning scenarios,
not a measured rate. The page makes no claim about output quality.
"""
from decimal import Decimal

import deal_copy
import project_cost as pc
import project_page as pp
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
HF_PRICING = "https://higgsfield.ai/pricing"
HF_SHORT_DRAMA = "https://higgsfield.ai/short-drama"
HF_SD_BLOG = "https://higgsfield.ai/blog/higgsfield-short-drama-studio"
HF_SD_HOWTO = "https://higgsfield.ai/blog/how-to-make-ai-short-drama-series"
HF_LAUNCH = "https://higgsfield.ai/blog/higgsfield-opens-14b-microdrama-market"
PELTON = "https://jamespelton.me/articles/ai-short-drama-higgsfield/"

HF_PLAN_IDS = ["hf-plus-annual", "hf-plus-monthly", "hf-ultra-annual", "hf-ultra-monthly"]
HF_MAIN = "hf-ultra-annual"
# Starter ($19/mo, 270 credits) lists "Seedance 2.0 Fast & 2.0 Mini access" only, so it is left out.
HF_STARTER_QUOTE = "Seedance 2.0 Fast & 2.0 Mini access"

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
# Script analysis, casting and planning: the Studio steps before any clip, from that episode.
SETUP_CREDITS = sum(v for _, v in PELTON_STEPS[:3])

# -------------------------------------------------------------- Drama tools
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

# Each tool's annual tiers that include Seedance 2.5: (tier, $ a year, credits a month).
# Credits per second are each seller's own Seedance 2.5 rate.
DRAMA_TOOLS = [
    {
        "seller": "Topview",
        "tool": "Drama Studio",
        "drama_url": TOPVIEW_DRAMA,
        "url": TOPVIEW_PRICING,
        "tiers": [("Ultra (annual)", _TOPVIEW["year_usd"], 500)],
        "cps": {res: Decimal(str(c)) / 4 for res, c in _TOPVIEW["credits_4s"].items()},
        "approx": False,
        "quote": typed_sales.get("topview-ultra-annual")["quote"],
    },
    {
        "seller": "invideo",
        "tool": "AI Microdrama agent",
        "drama_url": INVIDEO_PRICING,
        "url": INVIDEO_PRICING,
        "tiers": [("Plus (annual)", 288, 2000), ("Max (annual)", 720, 5000)],
        "cps": {"480p": Decimal("24.5") / 5, "720p": Decimal(56) / 5, "1080p": Decimal(96) / 5},
        "approx": True,
        "quote": ("Plus: 2,000 credits/mo · $24 per seat/mo, billed annually · $288 billed annually; "
                  "Max: 5,000 credits/mo · $60 per seat/mo · $720 billed annually; "
                  "Seedance 2.5 720p ~56 credits/5s · Seedance 2.5 1080p ~96 credits/5s · Seedance 2.5 Draft ~24.5 credits/5s"),
        "note": "invideo's 480p figure is its Seedance 2.5 Draft rate.",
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

# ===================================================================== the project
# Dialogue scenes are mostly close-ups of people talking, so more shots are hard than in a music video.
PROJECT = pc.Project("short-drama", "1-minute episode", EPISODE_S, hard_share="0.6", audio=True,
                     window_months=1, unit="episode")
TABLE_RES = [("1080p", ["1080p"], "1080p"), ("720p", ["720p", "768p"], "720p (768p for Hailuo and MiniMax)")]
HEADLINE_LINES = ["Seedance 2.5", "Kling 4.0", "Veo 3.1"]
# Episodes made in one month, for the series table.
SERIES = [1, 4, 10]
HARD_SHOTS = "close-ups, dialogue, hands and fast action"
EASY_SHOTS = "wide and establishing shots, B-roll and cutaways"
OLD_PASSES = "2 to 5"  # what earlier versions of this page planned for: whole-episode passes

INVIDEO_FAQ = "https://invideo.io/faq/how-many-ai-video-generations-do-you-need-to-budget-for/"
INVIDEO_CHECKED = "2026-12-14"


def checked_label():
    return timefmt.day_label(CHECKED)


def plan(g, pid):
    return g["plans"][pid]


def plan_label(p):
    import music_video_guide
    return music_video_guide.plan_label(p)


def sale_note(g, pid=HF_MAIN):
    import music_video_guide
    return music_video_guide.sale_note(plan(g, pid))


def _table(g, count=1, promos=True):
    """Priced rows for count episodes in a month, cached per build (g is the build's globals).

    promos=False drops first-month prices: a series runs month after month at the regular price.
    """
    key = f"_short_drama_rows_{count}_{promos}"
    if key not in g:
        g[key] = pc.table(g, PROJECT if count == 1 and promos else PROJECT.times(count, promos=promos))
    return g[key]


def page_date(g):
    dates = [CHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS]
    dates += [d for _, d in pc.typed_sources()]
    return max(dates)


def hf_studio_offer(g, res):
    """Higgsfield's Seedance 2.5 web-app offer at res: the footage Short Drama Studio generates."""
    for o in pc.all_offers(g):
        if o["line"] == "Seedance 2.5" and o["seller"] == "Higgsfield" and o["kind"] == "plan" and o["res"] == res:
            return o
    return None


def hf_studio(g, res, scenario, project=PROJECT, draft=False):
    """Least you pay Higgsfield for one episode in Short Drama Studio: its clips plus the setup steps.

    draft=True: every try at 480p, then one pass of every shot at res.
    """
    o = hf_studio_offer(g, res)
    if not o:
        return None
    if draft:
        d = hf_studio_offer(g, "480p")
        credits = (d["cps"] * project.generations(scenario) * pc.billed_seconds(d)
                   + o["cps"] * project.shots * pc.billed_seconds(o))
    else:
        credits = o["cps"] * project.generations(scenario) * pc.billed_seconds(o)
    return pc.plan_price(g, o, credits + SETUP_CREDITS, project.window)


def tool_cost(tool, res, scenario, project=PROJECT):
    """(credits, tier, $ billed for the year) on the cheapest tier whose monthly credits cover it, or (credits, None, None)."""
    credits = tool["cps"][res] * project.generations(scenario) * pc.CLIP_S
    fits = [(Decimal(str(year)), name) for name, year, cmon in tool["tiers"] if credits <= cmon]
    if not fits:
        return credits, None, None
    year, name = min(fits)
    return credits, name, year


def blurb(g):
    cm = g["cost_money"]
    lo, hi = pp.range_at(_table(g))
    return (f"A 1-minute AI short drama episode, with the retries dialogue usually takes, costs {cm(pp.usd(lo, 'usual'))} to "
            f"{cm(pp.usd(hi, 'usual'))} in generation fees at 1080p, depending on the model. Every model and seller we track, "
            "priced as what you pay.")


def description(g):
    cm = g["cost_money"]
    lo, hi = pp.range_at(_table(g))
    options = [
        f"A 1-minute AI short drama episode costs {cm(pp.usd(lo, 'usual'))} to {cm(pp.usd(hi, 'usual'))} at 1080p with usual "
        f"retries, by model. Drama tools and every seller compared, checked {checked_label()}.",
        f"A 1-minute AI short drama episode costs {cm(pp.usd(lo, 'usual'))} to {cm(pp.usd(hi, 'usual'))} at 1080p with usual "
        "retries, by model. Drama tools and every seller compared.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root, cost_money = g["e"], g["root"], g["cost_money"]
    g["SITEMAP_LASTMOD"][PATH] = page_date(g)
    P = PROJECT
    rows = _table(g)
    raw_offers = pc.all_offers(g)
    C = pp.Ctx(g, P, rows, CHECKED)
    cm, src, details, num, W, fig, ht, gens = C.cm, C.src, C.details, pp.num, C.W, C.fig, C.ht, C.gens
    cell = lambda r, k="usual": pp.cell_money(r, k, cm)  # noqa: E731
    hf_cta = src(HF_SHORT_DRAMA, "Open Higgsfield Short Drama")
    sale_text = pp.sale_text(g, sale_note(g))

    # ---------------------------------------------------------- headline figures
    lo = {res: {k: pc.cheapest(rows, k, rs) for k in pc.SCENARIO_KEYS} for res, rs, _ in TABLE_RES}
    lo1080, hi1080 = pp.range_at(rows)
    u720 = lo["720p"]["usual"]
    pop = pp.popular(rows, HEADLINE_LINES)
    studio = {res: {k: hf_studio(g, res, k) for k in pc.SCENARIO_KEYS} for res in ("720p", "1080p")}
    studio_draft = {k: hf_studio(g, "720p", k, draft=True) for k in pc.SCENARIO_KEYS}

    def plan_tail(s):
        if s.get("first") is not None:
            return f", 1st month on sale, then {cm(s['regular'])}/mo"
        if s.get("annual"):
            return ", billed for the year"
        return ", sale price" if s.get("sale") else ""

    def studio_text(res, k="usual"):
        s = studio[res][k]
        if not s:
            return None
        return f"{cm(s['usd'])} ({num(s['credits'])} credits, Higgsfield {s['plan_label']}{plan_tail(s)})"

    def pop_text(ln):
        r1, r7 = pop[ln]
        bits = []
        if r7:
            bits.append(f"{cell(r7)} at {r7['offer']['res_label']} ({W(r7, 'usual')})")
        if r1:
            bits.append(f"{cell(r1)} at 1080p ({W(r1, 'usual')})")
        return f"{ln} " + " or ".join(bits) if bits else ""

    pop_all = "; ".join(t for t in (pop_text(ln) for ln in HEADLINE_LINES) if t)
    st720 = studio_text("720p")
    lead = (
        f"A 1-minute AI short drama episode costs {cell(lo1080)} to {cell(hi1080)} in generation fees at 1080p, depending on "
        f"the model, at the cheapest seller of each. That is our usual case: {gens['usual']} generations for {P.shots} shots. "
        + (f"In Higgsfield Short Drama Studio, which plans the episode and keeps the cast's faces for you, it is {st720} at "
           "720p. " if st720 else "")
        + "Most of the cheapest prices are pay-as-you-go APIs, which give you clips, not an episode: you keep faces "
        f"consistent and cut it yourself. Prices checked {checked_label()}."
    )
    pop_table = (
        '<div class="tblwrap fit"><table id="popular-models"><thead><tr><th>Model</th><th>720p, usual case</th>'
        "<th>1080p, usual case</th></tr></thead><tbody>"
        + "".join(f"<tr><td>{e(ln)}</td>"
                  + "".join((f'<td class="num">{cell(r)}<span class="assume">{e(W(r, "usual"))}</span></td>' if r
                             else '<td class="num">not sold</td>') for r in (pop[ln][1], pop[ln][0]))
                  + "</tr>" for ln in HEADLINE_LINES)
        + "</tbody></table></div>"
    )

    tables_html = "".join(f"<h3>At {e(label)}</h3>" + C.scen_table(res_key, rs) for res_key, rs, label in TABLE_RES)

    # ---------------------------------------------------------- assumptions and tries
    assume_rows = C.assume_rows(
        f"{EPISODE_S} seconds of vertical (9:16) video",
        "<tr><td>Sound</td><td>Characters speak, so we use the price with sound where a seller lists one. Most sellers do "
        "not say whether a clip speaks; voice and lip sync are not priced</td></tr>",
        "<tr><td>Subscriptions</td><td>The credits must come within one month of billing; annual plans are billed for the "
        "whole year</td></tr>", hard_text=HARD_SHOTS, easy_text=EASY_SHOTS)
    assume_table = f'<div class="tblwrap fit"><table id="assumptions"><tbody>{assume_rows}</tbody></table></div>'
    cps720 = hf_studio_offer(g, "720p")["cps"]
    cps720 = hf_studio_offer(g, "720p")["cps"]
    studio_best = studio["720p"]["best"]
    a_tries = (
        f"We plan on {gens['best']}, {gens['usual']} or {gens['expensive']} generations for the {P.shots} shots of an "
        "episode. No seller publishes a retry rate, so these are planning scenarios, not measurements. A drama episode is "
        f"mostly people talking, so we count {int(P.hard_share * 100)}% of its shots as hard ({HARD_SHOTS}) and the rest as "
        f"easy ({EASY_SHOTS}). The best case is {ht['best'][2]} tries per hard shot and {ht['best'][3]} per easy shot, the "
        f"usual case {ht['usual'][2]} and {ht['usual'][3]}, the expensive case {ht['expensive'][2]} and {ht['expensive'][3]}; "
        "a shot that takes more than 8 tries costs more again. Earlier versions of this page planned on "
        f"{OLD_PASSES} passes of the whole episode; counting tries per shot, and the footage you trim away, comes out higher. "
        f"A short, simple episode can come in below our best case. The one real episode we found used {PELTON_TOTAL} credits "
        "in Higgsfield Short Drama Studio, drafts at 480p, one scene fix and an upscale included; its 720p clips were quoted "
        f"at {PELTON_720_CLIPS} credits before anything was charged (about {int(PELTON_720_CLIPS // cps720)} seconds). Our "
        + (f"best case there is {num(studio_best['credits'])} credits. " if studio_best else "best case is more. ")
        + f"Higgsfield's own launch post puts the cost at {HF_LAUNCH_QUOTE}, without stating a plan, a resolution or a "
        "number of tries."
    )

    # ---------------------------------------------------------- a series
    # Month after month, so regular prices: a first-month offer applies once.
    def ser(n):
        return _table(g, n, promos=False)

    series_rows = ""
    series_cheap = {(res_key, n): pc.cheapest(ser(n), "usual", rs) for res_key, rs, _ in TABLE_RES for n in SERIES}
    plan_wins = []
    for ln in HEADLINE_LINES:
        for res_key, rs, label in TABLE_RES:
            tds = ""
            for n in SERIES:
                r = pc.cheapest(ser(n), "usual", rs, ln)
                tds += (f'<td class="num">{cm(r["usual"]["usd"] / n)}<span class="assume">{e(W(r, "usual"))}</span></td>'
                        if r else '<td class="num">no seller we track within a month</td>')
            last = pc.cheapest(ser(SERIES[-1]), "usual", rs, ln)
            if last and last["offer"]["kind"] == "plan":
                plan_wins.append(f"{ln} at {res_key}")
            series_rows += f"<tr><td>{e(ln)}, {e(res_key)}</td>{tds}</tr>"
    for res_key, rs, label in TABLE_RES:
        tds = "".join(f'<td class="num">{cm(series_cheap[(res_key, n)]["usual"]["usd"] / n)}<span class="assume">'
                      f'{e(series_cheap[(res_key, n)]["offer"]["line"])} on {e(W(series_cheap[(res_key, n)], "usual"))}</span></td>'
                      for n in SERIES)
        series_rows += f"<tr><td>Cheapest of any model, {e(res_key)}</td>{tds}</tr>"
    series_table = (
        '<div class="tblwrap"><table id="series-table"><thead><tr><th>Model</th>'
        + "".join(f"<th>{n} episode{'s' if n > 1 else ''} a month</th>" for n in SERIES)
        + f"</tr></thead><tbody>{series_rows}</tbody></table></div>"
    )
    hf_month = max(int(ch["plan"]["credits_month"]) for ch in pc.plan_choices(g, hf_studio_offer(g, "720p"), promos=False))
    ep_credits_720 = int(gens["usual"] * pc.CLIP_S * cps720) + SETUP_CREDITS
    n_cheap = SERIES[-1]
    a_series = (
        f"At regular prices, making {n_cheap} episodes a month, the cheapest 720p episode of any model is "
        f"{cm(series_cheap[('720p', n_cheap)]['usual']['usd'] / n_cheap)} and the cheapest 1080p episode "
        f"{cm(series_cheap[('1080p', n_cheap)]['usual']['usd'] / n_cheap)}, against "
        f"{cm(series_cheap[('720p', 1)]['usual']['usd'])} and {cm(series_cheap[('1080p', 1)]['usual']['usd'])} for one episode a month. "
        + (f"At {n_cheap} a month a plan is the cheapest way to make {', '.join(plan_wins)}; for the rest, pay as you go "
           "stays cheapest. " if plan_wins else f"At {n_cheap} a month pay as you go stays cheapest for every popular model. ")
        + f"A plan's credits run out fast: one usual 720p episode in Short Drama Studio is about {ep_credits_720:,} Higgsfield "
        f"credits, and the largest Higgsfield plan we price gives {hf_month:,} a month, enough for {hf_month // ep_credits_720}. "
        "We price each month on one seller; topping up a plan with pay as you go can cost less, and is not priced here."
    )

    # ---------------------------------------------------------- plan vs pay as you go
    lo_plan = pc.cheapest(rows, "usual", ["1080p"], kind="plan")
    payg_u = pc.cheapest(rows, "usual", ["1080p"], kind="payg")
    ultra_a, ultra_m, annual_bill, monthly, breakeven, reg_bill, be_reg = C.breakeven(plan)
    be_regular = f" At the regular annual price ({cm(reg_bill)} a year) it is about {be_reg} months of use." if reg_bill else ""
    a_plan = (
        "For one episode, usually pay as you go. A subscription bills whole months, annual plans bill the whole year up front, "
        "and unused Higgsfield and Krea credits do not roll over. "
        + (f"In the usual case at 1080p, the cheapest pay-as-you-go route is {fig(payg_u)}, and the cheapest subscription route "
           f"is {fig(lo_plan)}. " if payg_u and lo_plan else "")
        + f"An annual plan pays off only if you use it for months: Higgsfield {plan_label(ultra_a)} is billed {cm(annual_bill)} "
        f"for the year, against {cm(monthly)} for one month of {plan_label(ultra_m)}, so annual is cheaper from about "
        f"{breakeven} months of use a year.{be_regular}"
    )

    # ---------------------------------------------------------- ways to spend less
    tactics = []
    savings = C.audio_savings(raw_offers, limit=0)
    easy_s = (P.easy * ht["usual"][3]) * pc.CLIP_S
    quiet = []
    for ln, seller, res, off_o, on_o, _, _ in savings:
        saved = Decimal(easy_s) * (on_o["rate"] - off_o["rate"])
        if saved > 0:
            quiet.append((saved, ln, seller, res))
    quiet.sort(key=lambda t: (t[1] not in HEADLINE_LINES, -t[0]))
    if quiet:
        tactics.append(("Turn sound off on shots nobody speaks in",
                        f"Establishing shots and other shots with no lines can be generated silent and laid under the scene's sound "
                        f"in the edit. In the usual case that is {easy_s} seconds of easy shots; where a seller charges less "
                        "without sound, it saves: " + "; ".join(f"{ln} on {seller} ({res}): {cm(v)}" for v, ln, seller, res in quiet[:4])
                        + ". Seedance 2.5 on Higgsfield costs the same either way."))
    low_lines, tests = C.low_res_tests(raw_offers, HEADLINE_LINES, sound=(None, True))
    if low_lines:
        tactics.append(("Test dialogue shots at 480p, then make the final takes at 1080p",
                        f"In the usual case each hard shot takes {ht['usual'][2]} tries. If the first {tests} are 480p tests of where "
                        "the actors stand and how the line plays, and only the last 2 are at 1080p, the usual case costs, at the "
                        "same seller: "
                        + "; ".join(f"{ln} on {seller}: {cm(mixed)} instead of {cm(full)}" for _, ln, seller, full, mixed in low_lines)
                        + ". On a plan, the saving shows only if it moves you to a smaller plan. We compare price, not picture: "
                        "check that your 480p tests tell you what you need."))
    sd_u, sd_d = studio["720p"]["usual"], studio_draft["usual"]
    if sd_u and sd_d and sd_d["usd"] < sd_u["usd"]:
        tactics.append(("In Short Drama Studio, draft at 480p and finish once at 720p",
                        f"Making every try at 480p, then one 720p pass of all {P.shots} shots, takes the usual case from "
                        f"{num(sd_u['credits'])} to {num(sd_d['credits'])} credits: {cm(sd_d['usd'])} ({sd_d['plan_label']}"
                        f"{plan_tail(sd_d)}) instead of {cm(sd_u['usd'])}. This is close to how the one real episode we found was made."))
    swap = C.swap_saving("Seedance 2.5")
    if swap:
        sd_payg, per, saved = swap
        tactics.append(("Cover some lines with a wide shot or a voice-over",
                        f"Each hard shot you turn into an easy one saves {ht['usual'][2] - ht['usual'][3]} generations in the usual "
                        f"case, {per} seconds of footage: {cm(saved)} with Seedance 2.5 at 1080p on {sd_payg['offer']['seller']}."))
    tactics.append(("Redo one shot, not the whole scene",
                    f"Regenerate only the {pc.CLIP_S}-second clip that failed. Every figure on this page assumes you do; "
                    f"generating the whole episode again costs all {P.shots} shots, not one."))
    tactics.append(("Buy a year only if you will use it",
                    f"Higgsfield {plan_label(ultra_a)} is cheaper than {plan_label(ultra_m)} from about {breakeven} months of use "
                    f"a year.{be_regular} For one episode, a monthly plan or pay as you go costs less."))
    tactics_html = "".join(f"<h3>{e(t)}</h3><p>{e(b)}</p>" for t, b in tactics)

    # ---------------------------------------------------------- Higgsfield Short Drama Studio
    studio_rows = ""
    for res in ("720p", "1080p"):
        tds = ""
        for k in pc.SCENARIO_KEYS:
            s = studio[res][k]
            if not s:
                tds += '<td class="num">more than a month of any Higgsfield plan</td>'
                continue
            tail = f", 1st month on sale, then {cm(s['regular'])}/mo" if s.get("first") is not None else (
                ", billed for the year" if s.get("annual") else (", sale price" if s.get("sale") else ""))
            tds += (f'<td class="num">{cm(s["usd"])}<span class="assume">{num(s["credits"])} credits; '
                    f'{e(s["plan_label"] + tail)}</span></td>')
        studio_rows += f"<tr><td>Seedance 2.5, {e(res)}</td>{tds}</tr>"
    tds = ""
    for k in pc.SCENARIO_KEYS:
        s = studio_draft[k]
        tds += (f'<td class="num">{cm(s["usd"])}<span class="assume">{num(s["credits"])} credits; '
                f'{e(s["plan_label"] + plan_tail(s))}</span></td>' if s else
                '<td class="num">more than a month of any Higgsfield plan</td>')
    studio_rows += f"<tr><td>Tries at 480p, one final pass at 720p</td>{tds}</tr>"
    # Higgsfield plans that sell Seedance 2.5, and how many usual 720p Studio episodes a month's credits cover.
    o720 = hf_studio_offer(g, "720p")
    cps_txt = ", ".join(f"{num(hf_studio_offer(g, r)['cps'])} at {r}" for r in ("480p", "720p", "1080p"))
    per_ep = studio["720p"]["usual"]["credits"] if studio["720p"]["usual"] else None
    plan_trs = ""
    for ch in sorted(pc.plan_choices(g, o720), key=lambda c: (int(c["plan"]["credits_month"]), c["plan"].get("billing", ""))):
        pl = ch["plan"]
        price_txt = (f"{cm(ch['first'])} 1st month, then {cm(pl['usd_month'])}/mo" if ch["first"] is not None
                     else f"{cm(pl['usd_month'])}/mo" + (" billed for the year" if pc.plan_spend.is_annual(pl) else "")
                     + (", sale price" if pl.get("sale") or ch["deal"] else ""))
        covers = int(Decimal(str(pl["credits_month"])) // per_ep) if per_ep else 0
        plan_trs += (f"<tr><td>{e(pl['plan'])}</td><td class=\"num\">{e(price_txt)}</td>"
                     f"<td class=\"num\">{int(pl['credits_month']):,}</td><td class=\"num\">{covers}</td></tr>")
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Higgsfield plan</th><th>Price</th>'
        f"<th>Credits a month</th><th>Usual 720p episodes a month</th></tr></thead><tbody>{plan_trs}</tbody></table></div>"
        f'<p class="small">Seedance 2.5 uses {e(cps_txt)} credits a second on Higgsfield, with sound on or off. Credits do not '
        "roll over. Starter is left out: it lists Seedance 2.0 models only.</p>"
    )
    studio_table = (
        '<div class="tblwrap"><table id="studio-table"><thead><tr><th>Footage</th>'
        + "".join(f"<th>{e(pc.SCENARIO_LABEL[k])}</th>" for k in pc.SCENARIO_KEYS)
        + f"</tr></thead><tbody>{studio_rows}</tbody></table></div>"
    )
    a_studio = (
        "Higgsfield Short Drama Studio turns a script into a series: it analyses the script, builds a cast with the same faces in "
        "every episode, plans each episode into clips and generates them with Seedance 2.5. Face options are free, every other step "
        "shows its credit cost on the button before you spend, and a Usage counter shows what the project has used. Quality is "
        "480p draft, 720p or 1080p. Higgsfield does not publish a fixed price per episode. Priced with our scenarios, plus "
        f"{SETUP_CREDITS} credits for script analysis, casting and planning (what one creator's episode used), the least you pay "
        "for one episode is in the table below, followed by what each Higgsfield plan gives."
    )
    a_unlim = deal_copy.hf_draft_unlimited_ended_sentence("the regular video generator and Short Drama Studio") if not deal_copy.hf_draft_unlimited_live(g) else (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield "
        "website, one generation at a time. That makes extra 480p tries free in Higgsfield's regular video generator. Higgsfield "
        "does not say whether Short Drama Studio's 480p drafts count as unlimited, so this page does not price them at $0 (not verified)."
    )

    # ---------------------------------------------------------- other drama tools
    tool_rows = ""
    near = []
    for t in DRAMA_TOOLS:
        pre = "~" if t["approx"] else ""
        for res in ("720p", "1080p"):
            tds = ""
            for k in pc.SCENARIO_KEYS:
                credits, tier, year = tool_cost(t, res, k)
                if tier is None:
                    tds += (f'<td>over a month of the plans we typed<br><span class="small">'
                            f'{pre}{num(round(credits))} credits</span></td>')
                    continue
                tds += (f'<td>{cost_money(float(year))}<br><span class="small">{pre}{num(round(credits))} credits; '
                        f'{e(tier)}, billed for the year</span></td>')
                smaller = [(name, cmon) for name, _, cmon in t["tiers"] if cmon < credits <= cmon * Decimal("1.05")]
                if t["approx"] and smaller:
                    near.append(f"{t['seller']} at {res}, {pc.SCENARIO_LABEL[k].lower()}: {pre}{num(round(credits))} credits, "
                                f"within 5% of {smaller[0][0]}'s {smaller[0][1]:,}")
            tool_rows += (f"<tr><td>Seedance 2.5 on {src(t['url'], t['seller'])}, {e(res)}"
                          f"<br><span class=\"small\">{src(t['drama_url'], t['tool'])} "
                          f"{details(t['quote'] + (' ' + t['note'] if t.get('note') else ''), t['url'], t['seller'] + ' pricing')}"
                          f"</span></td>{tds}</tr>")
    oa_small = min(OPENART["plans"], key=lambda pl: pl[2])
    tool_rows += (
        f"<tr><td>{src(OPENART['url'], 'OpenArt')}<br><span class=\"small\">{src(OPENART['drama_url'], 'AI Drama Generator')} "
        f"{details(OPENART['quote'], OPENART['url'], 'OpenArt pricing')}</span></td>"
        f'<td colspan="3">{cost_money(oa_small[2])} for a month of {e(oa_small[0])} on monthly billing, about '
        f"{oa_small[3]} minutes of Director; it does not state the model, the resolution or how retries count</td></tr>"
        f"<tr><td>{src(PICSART_DRAMA, 'Picsart')}<br><span class=\"small\">AI Microdrama agent</span></td>"
        '<td colspan="3">no price per episode published</td></tr>'
    )
    tools_table = (
        '<div class="tblwrap"><table id="drama-tools-table"><thead><tr><th>Tool</th>'
        + "".join(f"<th>{e(pc.SCENARIO_LABEL[k])}</th>" for k in pc.SCENARIO_KEYS)
        + f"</tr></thead><tbody>{tool_rows}</tbody></table></div>"
        + (f'<p class="small">Close to a smaller plan, on a rate the seller marks approximate: {e("; ".join(near))}.</p>' if near else "")
    )
    a_tools = (
        "Yes. Topview has Drama Studio, invideo an AI Microdrama agent, OpenArt an AI Drama Generator built on its Director, and "
        "Picsart an AI Microdrama agent. Topview and invideo publish credits per second for Seedance 2.5 but not which model "
        "their drama tools use for each clip, so the rows below price our scenarios at their Seedance 2.5 rates. We typed only "
        "their annual plans, which give credits month by month, so an episode must fit in one month's credits and the price is "
        "the year's bill. Higgsfield's figures above use its monthly plans, so for a single episode the two are not like for "
        "like. OpenArt sells Director by the minute without stating the model or resolution, and Picsart publishes no "
        "per-episode price."
    )

    # ---------------------------------------------------------- every seller
    detail_html = C.detail_html()
    a_sellers = (
        "Each model is sold by several sellers: API sellers such as fal, Replicate, Runway, Atlas Cloud, WaveSpeed, Kie.ai, "
        "xAI and Google, and apps with plans such as Higgsfield, Magnific and Krea. The per-model tables below list every seller "
        "we track. None of the API sellers is a drama studio: you write the shots, keep faces consistent and cut the episode yourself."
    )

    # ---------------------------------------------------------- text blocks
    model_rank = sorted((pp.usd(r, "usual"), ln, r) for ln in pc.lines(rows)
                        for r in [pc.cheapest(rows, "usual", ["1080p"], ln)] if r)
    a1 = (
        f"With usual retries ({gens['usual']} generations of {pc.CLIP_S} seconds for {P.shots} shots), it costs {cell(lo1080)} to "
        f"{cell(hi1080)} at 1080p, depending on the model, at the cheapest seller of each: from {lo1080['offer']['line']} on "
        f"{W(lo1080, 'usual')} to {hi1080['offer']['line']} on {W(hi1080, 'usual')}. The cheapest 720p route is {fig(u720)}. "
        f"The popular models: {pop_all}."
    )
    a_models = (
        "At 1080p in the usual case, the cheapest models are "
        + "; ".join(f"{ln} ({cell(r)} on {W(r, 'usual')})" for _, ln, r in model_rank[:3])
        + f". The most expensive is {model_rank[-1][1]} ({cell(model_rank[-1][2])}). "
        "This ranks price only, not what each model produces, and most sellers do not say whether their price includes "
        "spoken dialogue: check that the model you pick speaks, or budget a voice and lip-sync step."
    )
    a_how = (
        f"An episode here is {EPISODE_S} seconds of finished vertical video. We turn it into {P.shots} shots of {pc.CLIP_S} "
        f"seconds (generating {pc.TRIM}× what the edit keeps), split them into hard and easy shots, and multiply by the tries "
        "per shot in each scenario. Pay-as-you-go prices are generations × seconds × the seller's rate. Subscription prices are "
        "what you are billed to get those credits within one month: whole months, annual plans for the whole year, no rollover, "
        "across every tier that sells the model, including first-month and sale prices while they last. Credits a seller quotes "
        "per 2, 4 or 6 seconds are prorated per second. Sound is on where it is priced separately. Prices come from our "
        "daily-checked price catalog and, for Kling 4.0, HappyWan, MAGI-2 and Higgsfield's web-app credits, from the seller "
        "pages quoted on our cheapest-seller guides, each with the date it was read. Topview, invideo and OpenArt were read "
        f"{CHECKED_AT}. Writing, voice, music and editing are not included. The full method is on the about page."
    )
    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI short drama episode take?", a_tries),
        ("What does a whole series cost?", a_series),
        ("Is a subscription or pay as you go cheaper for one episode?", a_plan),
        ("Which AI video model is cheapest for a short drama?", a_models),
        ("What is Higgsfield Short Drama Studio?", a_studio),
        ("Do other tools have a short drama studio?", a_tools),
        ("Does unlimited Seedance 2.5 Draft make tries free?", a_unlim),
        ("Where else can I generate the footage?", a_sellers),
        ("How do we calculate this?", a_how),
    ]

    st_usual = studio["720p"]["usual"]
    ser_bullet = (f"<li><b>Making {SERIES[-1]} episodes a month, at regular prices,</b> the cheapest 720p episode is "
                  f"{e(cm(series_cheap[('720p', SERIES[-1])]['usual']['usd'] / SERIES[-1]))}"
                  + (f"; a plan is cheapest for {e(', '.join(plan_wins))}" if plan_wins else "") + ".</li>\n")
    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>Usual case at 1080p: {e(cell(lo1080))} to {e(cell(hi1080))}</b> an episode, depending on the model. The cheapest 720p price is {e(fig(u720))}.</li>
<li><b>Retries are most of the bill.</b> The usual case is {gens['usual']} generations for {P.shots} shots, about {num(round(P.multiplier('usual'), 1))} tries per shot.</li>
""" + (f"""<li><b>Higgsfield Short Drama Studio, usual case at 720p: {e(cm(st_usual['usd']))}</b> ({e(st_usual['plan_label'] + plan_tail(st_usual))}), with the cast and planning steps included.</li>
""" if st_usual else "") + ser_bullet + f"""{pp.sale_takeaway(g)}
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Try it.</b> {hf_cta}, upload a script and check the cost on each button before you spend.</li>
<li><b>Price your own episode.</b> Change the length and tries in the <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a> calculator.</li>
<li><b>Compare one model in depth.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> · <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> · <a href="{root("/guides/cheapest-happywan/")}">cheapest HappyWan</a> · <a href="{root("/guides/cheapest-magi-2/")}">cheapest MAGI-2</a>.</li>
<li><b>Check Higgsfield's plans.</b> {src(HF_PRICING, "See Higgsfield plans")}. Its Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
<li><b>Enter a contest.</b> <a href="{root("/ai-video-contests/")}">See the AI video contests and film festivals open now</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Prices follow our daily price check; Kling 4.0, HappyWan, MAGI-2 and Higgsfield web-app credits were read on the dates in each source note, and the drama tools {e(CHECKED_AT)}. {e(sale_text)} Higgsfield links are affiliate links; affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/ai-music-video-generator-cost/")}">AI music video cost</a> · <a href="{root("/guides/ai-movie-generator-cost/")}">AI film cost</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>
{pop_table}
<p>Every model below: each cell is the least you pay for that model in that scenario, among the sellers we track that state a resolution, at the seller and plan named under it. “~” marks a rate the seller labels approximate.</p>
{tables_html}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)} <span class="small">Sources: {src(PELTON, "James Pelton")}, quotes “{e(PELTON_QUOTE)}” and “{e(PELTON_720_QUOTE)}”; {src(HF_LAUNCH, "Higgsfield launch post")}; for comparison, {src(INVIDEO_FAQ, "invideo")} tells buyers to budget about 3 generations per usable shot (read {e(timefmt.day_label(INVIDEO_CHECKED))}).</span></p>
{assume_table}

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_series)}</p>
<p>The least you pay per episode, usual case, when you make several episodes in one month, month after month: regular prices, because a first-month offer applies once.</p>
{series_table}

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_plan)}</p>

<h2>Ways to spend less on a short drama</h2>
{tactics_html}

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_models)}</p>

<h2>{e(faqs[5][0])}</h2>
<p>{e(a_studio)} {hf_cta}.</p>
{studio_table}
{plan_table}
<p class="small">Sources: {src(HF_SD_BLOG, "Short Drama Studio walkthrough")} (Nov 15, 2026), {src(HF_SD_HOWTO, "how to make an AI short drama series")} (Nov 17, 2026), {src(PELTON, "James Pelton")} (script analysis {PELTON_STEPS[0][1]}, cast {PELTON_STEPS[1][1]} and planning {PELTON_STEPS[2][1]} credits).</p>

<h2>{e(faqs[6][0])}</h2>
<p>{e(a_tools)}</p>
{tools_table}

<h2>Finished episode service</h2>
<p>loopling also sells a finished episode service. That is done-for-you production: the script, the shots, the voices, the music and the edit, not raw clip generation. It is not in the per-clip rankings, the cheapest-route math, or the model tables above.</p>
<p>loopling’s pricing page says a finished film costs $0.30 a second at 720p and $0.45 a second at 1080p. A 60-second film is $18 at 720p or $27 at 1080p. The same page lists a 90-second short drama episode at $27 at 720p or $40.50 at 1080p. Voices, music and the edit are included. Checked Dec 31, 2026, 8:20 PM ET (5:20 PM PT). <a href="https://loopling.ai/pricing" rel="nofollow noopener" target="_blank">loopling film pricing</a>. The page says prices as of December 29, 2026.</p>

<h2>{e(faqs[7][0])}</h2>
<p>{e(a_unlim)}</p>

<h2>{e(faqs[8][0])}</h2>
<p>{e(a_sellers)}</p>
<p>All {len(rows)} prices behind the tables above, by model. Open a model to see each seller's rate and what a 1-minute episode costs there in each scenario.</p>
{detail_html}

<h2>What this page does not cover</h2>
<p>Picture quality, writing, voice actors, music, editing, upscaling, and video-to-video or reference-video modes, which several sellers bill at a higher rate. Credit top-up packs are left out because the sellers we price publish no pack prices for them.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
