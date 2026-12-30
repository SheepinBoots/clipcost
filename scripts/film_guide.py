"""Guide: AI movie generator cost, short films and features priced.

Imported by scripts/build_site.py. Prices film-length runtimes (a 5-minute short, a 20-minute short
and a 90-minute feature) as whole projects with project_cost: shots x tries, at every seller of every
model we track, as what a buyer actually pays (pay-as-you-go per second; plans as whole bills within
a production window, no rollover, annual plans billed for the year).

Nothing here types a price. Plan prices and credits come from data/prices.json and data/deals.json;
pay-as-you-go rates from the catalog and the typed, quoted seller lists project_cost reads (Kling 4.0,
HappyWan, MAGI-2, Higgsfield's web-app credits). Tries are planning scenarios, not a measured rate. The
page makes no claim about output quality.
"""
from decimal import Decimal

import deal_copy
import music_video_guide as mv
import project_cost as pc
import project_page as pp
import timefmt

PATH = "/guides/ai-movie-generator-cost/"
LABEL = "AI film cost"
PHRASE = "AI movie generator cost: short films and features priced"
QUESTION = "What does an AI short film or movie cost?"

CHECKED = mv.CHECKED
CHECKED_AT = mv.CHECKED_AT
# Re-quoted live for this page through Higgsfield's cost estimator (16:9, no input media). They match HF_CPS.
RECHECKED = "2026-12-14"
RECHECKED_AT = "Dec 14, 2026, 1:25 PM ET (10:25 AM PT)"
RECHECK_QUOTE = "Kling 4.0, 1080p: 10 s 37.5 credits · 30 s 112.5 credits; Seedance 2.5, 720p: 10 s 70 credits"

HF_PRICING = mv.HF_PRICING
HF_PLAN_IDS = mv.HF_PLAN_IDS
HF_MAIN = mv.HF_MAIN
HF_STARTER_QUOTE = mv.HF_STARTER_QUOTE
HF_CPS = mv.HF_CPS
HF_CPS_QUOTE = mv.HF_CPS_QUOTE

# (key, label, seconds of finished film, production window in months)
RUNTIMES = [("short5", "5-minute short", 300, 1), ("short20", "20-minute short", 1200, 2),
            ("feature", "90-minute feature", 5400, 6)]
RUNTIME_S = {k: s for k, _, s, _ in RUNTIMES}
RUNTIME_LABEL = {k: label for k, label, _, _ in RUNTIMES}
# A film mixes dialogue close-ups with wides and B-roll: half the shots count as hard.
PROJECTS = {k: pc.Project(f"film-{k}", label, s, hard_share="0.5", audio=True, window_months=w, unit="film")
            for k, label, s, w in RUNTIMES}
# The same films at regular prices: the headline must not rest on a sale that ends in days.
REGULAR = {k: P.times(1, promos="none") for k, P in PROJECTS.items()}
TABLE_RES = [("1080p", ["1080p"], "1080p"), ("720p", ["720p", "768p"], "720p (768p for Hailuo and MiniMax)")]
HEADLINE_LINES = ["Seedance 2.5", "Kling 4.0", "Veo 3.1"]
HARD_SHOTS = "close-ups, dialogue, hands, recurring characters and fast action"
EASY_SHOTS = "wide and establishing shots, landscapes and B-roll"
OLD_PASSES = "2 to 3"  # what earlier versions of this page planned for: whole-film passes
DETAIL_RUNTIME = "short20"  # the per-seller tables price this runtime

INVIDEO_FAQ = mv.INVIDEO_FAQ
INVIDEO_CHECKED = mv.INVIDEO_CHECKED


def checked_label():
    return timefmt.day_label(CHECKED)


def plan(g, pid):
    return g["plans"][pid]


def plan_label(p):
    return mv.plan_label(p)


def _table(g, key):
    """Priced rows for one runtime, cached per build (g is the build's globals)."""
    k = f"_film_rows_{key}"
    if k not in g:
        g[k] = pc.table(g, PROJECTS[key])
    return g[k]


def _regular(g, key):
    k = f"_film_reg_{key}"
    if k not in g:
        g[k] = pc.table(g, REGULAR[key])
    return g[k]


def page_date(g):
    dates = [CHECKED, RECHECKED] + [plan(g, pid).get("checked") or CHECKED for pid in HF_PLAN_IDS]
    dates += [d for _, d in pc.typed_sources()]
    return max(dates)


def blurb(g):
    cm = g["cost_money"]
    lo, hi = pp.range_at(_regular(g, "feature"))
    s_lo, s_hi = pp.range_at(_regular(g, "short5"))
    return (f"With usual retries, at regular prices, a 90-minute AI feature costs {cm(pp.usd(lo, 'usual'))} to "
            f"{cm(pp.usd(hi, 'usual'))} in generation fees at 1080p, and a 5-minute short {cm(pp.usd(s_lo, 'usual'))} to "
            f"{cm(pp.usd(s_hi, 'usual'))}, depending on the model. Every model and seller we track, priced as what you pay.")


def description(g):
    cm = g["cost_money"]
    lo, hi = pp.range_at(_regular(g, "feature"))
    s_lo, s_hi = pp.range_at(_regular(g, "short5"))
    options = [
        f"A 90-minute AI movie costs {cm(pp.usd(lo, 'usual'))} to {cm(pp.usd(hi, 'usual'))} at 1080p with usual retries; a "
        f"5-minute short {cm(pp.usd(s_lo, 'usual'))} to {cm(pp.usd(s_hi, 'usual'))}. Checked {checked_label()}.",
        f"A 90-minute AI movie costs {cm(pp.usd(lo, 'usual'))} to {cm(pp.usd(hi, 'usual'))} at 1080p with usual retries, "
        "by model. Shorts, plans and every seller compared.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root = g["e"], g["root"]
    g["SITEMAP_LASTMOD"][PATH] = page_date(g)
    rows = {k: _table(g, k) for k in PROJECTS}
    raw_offers = pc.all_offers(g)
    ctx = {k: pp.Ctx(g, PROJECTS[k], rows[k], CHECKED) for k in PROJECTS}
    C = ctx[DETAIL_RUNTIME]
    cm, src, num, W, ht = C.cm, C.src, pp.num, C.W, C.ht
    cell = lambda r, k="usual": pp.cell_money(r, k, cm)  # noqa: E731
    sale_text = pp.sale_text(g, mv.sale_note(plan(g, HF_MAIN)))
    reg = {k: _regular(g, k) for k in PROJECTS}
    F, S5 = PROJECTS["feature"], PROJECTS["short5"]

    # ---------------------------------------------------------- headline figures
    rng = {k: pp.range_at(reg[k]) for k in PROJECTS}
    rng_sale = {k: pp.range_at(rows[k]) for k in PROJECTS}

    def rng_text(k):
        lo, hi = rng[k]
        return f"{cell(lo)} to {cell(hi)}"

    lo_f, hi_f = rng["feature"]
    cell_per_min = lambda r: cm(Decimal(str(pp.usd(r, 'usual'))) / (F.seconds // 60))  # noqa: E731
    sale_lows = [k for k in PROJECTS if pp.usd(rng_sale[k][0], "usual") < pp.usd(rng[k][0], "usual")]
    sale_ends = sorted({(d.get("end"), bool(d.get("end_is_estimate"))) for d in pc._live_hf_deals(g) if d.get("end")})
    sale_lead = ""
    if sale_lows:
        when = (f" until {timefmt.day_label(sale_ends[0][0])}{' (estimated)' if sale_ends[0][1] else ''}"
                if sale_ends else "")
        sale_lead = (f"Higgsfield sale prices{when} lower the low end to "
                     + pp.and_list([f"{cell(rng_sale[k][0])} for the {RUNTIME_LABEL[k]}" for k in sale_lows]) + ". ")

    # Plan or pay as you go, feature at 1080p, usual case.
    f_lines = [ln for ln in pc.lines(rows["feature"]) if pc.cheapest(rows["feature"], "usual", ["1080p"], ln)]
    plan_sold = [ln for ln in f_lines if any(r["offer"]["line"] == ln and r["offer"]["kind"] == "plan"
                                             and r["offer"]["res"] == "1080p" for r in rows["feature"])]
    payg_only = len(f_lines) - len(plan_sold)
    payg_wins = sum(1 for ln in plan_sold
                    if pc.cheapest(rows["feature"], "usual", ["1080p"], ln)["offer"]["kind"] == "payg")
    plan_or_payg = (
        f"Of the {len(f_lines)} models priced at 1080p, {payg_only} are sold only pay as you go here; of the other "
        f"{len(plan_sold)}, {payg_wins} cost less pay as you go than on a plan if you want the feature within six months, "
        "because plan credits arrive a month at a time and do not roll over."
    )
    lead = (
        f"With usual retries (our planning case), a 5-minute AI short film costs {rng_text('short5')} in generation fees at "
        f"1080p, a 20-minute short {rng_text('short20')} and a 90-minute feature {rng_text('feature')}, at regular prices and "
        f"the cheapest seller of each model. For the feature that runs from {lo_f['offer']['line']} on {lo_f['offer']['seller']} "
        f"to {hi_f['offer']['line']} on {hi_f['offer']['seller']}, about {cell_per_min(lo_f)} to {cell_per_min(hi_f)} per "
        f"finished minute. {sale_lead}"
        f"A feature is {F.shots:,} shots and, in our usual case, {F.generations('usual'):,} generations. {plan_or_payg} "
        "Editing, voice and music are not priced. "
        f"Prices checked {checked_label()}."
    )

    def pop_cell(k, res, ln):
        r = pc.cheapest(rows[k], "usual", res, ln)
        if not r:
            return '<td class="num">not sold</td>'
        return f'<td class="num">{cell(r)}<span class="assume">{e(W(r, "usual"))}</span></td>'

    pop_lines = list(HEADLINE_LINES)
    for r in (lo_f, rng_sale["feature"][0]):
        if r["offer"]["line"] not in pop_lines:
            pop_lines.insert(0, r["offer"]["line"])
    pop_rows = ""
    for ln in pop_lines:
        for res_key, rs, _ in TABLE_RES:
            pop_rows += (f"<tr><td>{e(ln)}, {e(res_key)}</td>" + "".join(pop_cell(k, rs, ln) for k in PROJECTS) + "</tr>")
    pop_table = (
        '<div class="tblwrap"><table id="popular-models"><thead><tr><th>Model, usual case, cheapest seller</th>'
        + "".join(f"<th>{e(RUNTIME_LABEL[k])}</th>" for k in PROJECTS)
        + f"</tr></thead><tbody>{pop_rows}</tbody></table></div>"
    )

    # ---------------------------------------------------------- scenario tables by runtime
    scen_html = ""
    for k in PROJECTS:
        c = ctx[k]
        t1080 = c.scen_table("1080p", ["1080p"], table_id=f"scenarios-{k}-1080p")
        if k == DETAIL_RUNTIME:  # the middle runtime: open on demand, to keep the page shorter
            scen_html += (f'<details class="more"><summary>{e(RUNTIME_LABEL[k].capitalize())}, at 1080p</summary>'
                          + t1080 + "</details>")
        else:
            scen_html += f"<h3>{e(RUNTIME_LABEL[k].capitalize())}, at 1080p</h3>" + t1080
        scen_html += (f'<details class="more"><summary>{e(RUNTIME_LABEL[k].capitalize())}, at 720p</summary>'
                      + c.scen_table("720p", ["720p", "768p"], table_id=f"scenarios-{k}-720p") + "</details>")

    # ---------------------------------------------------------- assumptions and tries
    def per(fn):
        return " · ".join(f"{RUNTIME_LABEL[k]}: {fn(PROJECTS[k])}" for k in PROJECTS)

    assume_rows = (
        f"<tr><td>Finished length</td><td>{e(per(lambda P: f'{P.seconds:,} seconds'))}</td></tr>"
        f"<tr><td>Footage generated</td><td>{pc.TRIM}× the finished length, because you trim every clip in the edit</td></tr>"
        f"<tr><td>Length of each generation</td><td>{pc.CLIP_S} seconds, raised to a seller's minimum or next allowed length where it states one</td></tr>"
        f"<tr><td>Shots</td><td>{e(per(lambda P: f'{P.shots:,}'))} (length × {pc.TRIM} ÷ {pc.CLIP_S}, rounded up)</td></tr>"
        f"<tr><td>Hard shots</td><td>Half: {e(HARD_SHOTS)}</td></tr>"
        f"<tr><td>Easy shots</td><td>The other half: {e(EASY_SHOTS)}</td></tr>"
        + "".join(f"<tr><td>{e(pc.SCENARIO_LABEL[s])}</td><td>{ht[s][2]} tries per hard shot, {ht[s][3]} per easy shot "
                  f"(about {num(round(S5.multiplier(s), 2))} per shot): {e(per(lambda P: f'{P.generations(s):,} generations'))}</td></tr>"
                  for s in pc.SCENARIO_KEYS)
        + "<tr><td>Sound</td><td>Characters speak, so we use the price with sound where a seller lists one. Most sellers do "
        "not say whether a clip speaks; voice, music and lip sync are not priced</td></tr>"
        f"<tr><td>Subscriptions</td><td>Credits must come within the production window ({e(per(lambda P: f'{P.window} month' + ('s' if P.window > 1 else '')))}); "
        "credits do not roll over, and annual plans are billed for the whole year</td></tr>"
    )
    assume_table = f'<div class="tblwrap fit"><table id="assumptions"><tbody>{assume_rows}</tbody></table></div>'
    a_tries = (
        f"We plan on {S5.generations('best'):,}, {S5.generations('usual'):,} or {S5.generations('expensive'):,} generations for "
        f"the {S5.shots} shots of a 5-minute short, and {F.generations('best'):,}, {F.generations('usual'):,} or "
        f"{F.generations('expensive'):,} for the {F.shots:,} shots of a feature. No seller publishes a retry rate, so these are "
        f"planning scenarios, not measurements. Half the shots count as hard ({HARD_SHOTS}): every shot of a recurring "
        "character has to keep the same face, costume and set, and shots that drift get redone. The best case is "
        f"{ht['best'][2]} tries per hard shot and {ht['best'][3]} per easy shot, the usual case {ht['usual'][2]} and "
        f"{ht['usual'][3]}, the expensive case {ht['expensive'][2]} and {ht['expensive'][3]}; a shot that takes more than 8 "
        f"tries costs more again. Earlier versions of this page planned on {OLD_PASSES} passes of the whole film; counting "
        "tries per shot, and the footage you trim away, comes out higher in the usual and expensive cases. For comparison, "
        "invideo, which sells AI video credits, tells buyers to budget about 3 generations per usable shot and to expect "
        "about a quarter of clips to reach the final cut."
    )

    # ---------------------------------------------------------- months of credits
    o720 = next(o for o in raw_offers if o["line"] == "Seedance 2.5" and o["seller"] == "Higgsfield" and o["res"] == "720p")
    ok1080 = next(o for o in raw_offers if o["line"] == "Kling 4.0" and o["seller"] == "Higgsfield" and o["kind"] == "plan"
                  and o["res"] == "1080p")
    per_min = {o["line"]: o["cps"] * S5.generations("usual") * pc.CLIP_S / (Decimal(S5.seconds) / 60) for o in (o720, ok1080)}
    plan_trs = ""
    for ch in sorted(pc.plan_choices(g, o720), key=lambda c: (int(c["plan"]["credits_month"]), c["plan"].get("billing", ""))):
        pl = ch["plan"]
        price_txt = (f"{cm(ch['first'])} 1st month, then {cm(pl['usd_month'])}/mo" if ch["first"] is not None
                     else f"{cm(pl['usd_month'])}/mo" + (" billed for the year" if pc.plan_spend.is_annual(pl) else "")
                     + (", sale price" if pl.get("sale") or ch["deal"] else ""))
        mins = [Decimal(str(pl["credits_month"])) / per_min[ln] for ln in ("Seedance 2.5", "Kling 4.0")]
        plan_trs += (f"<tr><td>{e(pl['plan'])}</td><td>{e(price_txt)}</td>"
                     f"<td class=\"num\">{int(pl['credits_month']):,}</td>"
                     + "".join(f'<td class="num">{num(round(m, 1))}</td>' for m in mins) + "</tr>")
    plan_table = (
        '<div class="tblwrap fit"><table id="hf-plan-table"><thead><tr><th>Higgsfield plan</th><th>Price</th>'
        "<th>Credits a month</th><th>Finished minutes a month, Seedance 2.5 720p, usual case</th>"
        f"<th>Finished minutes a month, Kling 4.0 1080p, usual case</th></tr></thead><tbody>{plan_trs}</tbody></table></div>"
        f'<p class="small">Higgsfield\'s cost estimator quoted: {e(HF_CPS_QUOTE)}. Read {e(CHECKED_AT)}. Re-quoted for this '
        f"page {e(RECHECKED_AT)}: {e(RECHECK_QUOTE)}. Starter is left out: it lists Seedance 2.0 models only.</p>"
    )
    feat_plan = pc.cheapest(rows["feature"], "usual", ["1080p"], kind="plan")
    feat_payg = pc.cheapest(rows["feature"], "usual", ["1080p"], kind="payg")
    s5_plan = pc.cheapest(rows["short5"], "usual", ["1080p"], kind="plan")
    s5_payg = pc.cheapest(rows["short5"], "usual", ["1080p"], kind="payg")
    big = max(int(ch["plan"]["credits_month"]) for ch in pc.plan_choices(g, o720))
    a_months = (
        "Only with the cheaper models, and only if you can wait. Subscription credits come month by month and do not roll over, so a plan caps how fast you can make a film. In our "
        f"usual case one finished minute takes about {num(round(per_min['Seedance 2.5']))} Higgsfield credits with Seedance 2.5 "
        f"at 720p and {num(round(per_min['Kling 4.0']))} with Kling 4.0 at 1080p; the largest Higgsfield plan we price gives "
        f"{big:,} a month. "
        + (f"For a 5-minute short at 1080p, the cheapest plan route is {C.fig(s5_plan)} and the cheapest pay-as-you-go route "
           f"{C.fig(s5_payg)}. " if s5_plan and s5_payg else "")
        + (f"For a feature at 1080p, the cheapest plan route within six months is {C.fig(feat_plan)}"
           + (f", and the cheapest pay-as-you-go route {C.fig(feat_payg)}. " if feat_payg else ". ")
           if feat_plan else "No plan we price gives enough credits for a feature within six months. ")
        + "Pay-as-you-go sellers have no monthly cap: you pay per second for as much footage as you generate."
    )

    # ---------------------------------------------------------- ways to spend less
    tactics = []
    easy_s = F.easy * ht["usual"][3] * pc.CLIP_S
    quiet = []
    for ln, seller, res, off_o, on_o, _, _ in C.audio_savings(raw_offers, limit=0, prefer="1080p"):
        saved = Decimal(easy_s) * (on_o["rate"] - off_o["rate"])
        if saved > 0:
            quiet.append((saved, ln, seller, res))
    quiet.sort(key=lambda t: (t[3] != "1080p", t[1] not in HEADLINE_LINES, -t[0]))
    if quiet:
        tactics.append(("Turn sound off on shots nobody speaks in",
                        f"Establishing shots and other shots with no lines can be generated silent and laid under the scene's "
                        f"sound in the edit. On a feature that is {easy_s:,} seconds of easy shots in the usual case; where a "
                        "seller charges less without sound, it saves: "
                        + "; ".join(f"{ln} on {seller} ({res}): {cm(v)}" for v, ln, seller, res in quiet[:4])
                        + ". Seedance 2.5 on Higgsfield costs the same either way."))
    FC = ctx["feature"]
    low_lines, tests = FC.low_res_tests(raw_offers, HEADLINE_LINES, sound=(None, True))
    if low_lines:
        tactics.append(("Test hard shots at 480p, then make the final takes at 1080p",
                        f"In the usual case each hard shot takes {ht['usual'][2]} tries. If the first {tests} are 480p tests and "
                        "only the last 2 are at 1080p, a feature in the usual case costs, at the same seller: "
                        + "; ".join(f"{ln} on {seller}: {cm(mixed)} instead of {cm(full)}" for _, ln, seller, full, mixed in low_lines)
                        + ". We compare price, not picture: check that your 480p tests tell you what you need."))
    swap = FC.swap_saving("Seedance 2.5")
    if swap:
        sd_payg, per_s, saved = swap
        tactics.append(("Cover some lines with a wide shot or a voice-over",
                        f"Each hard shot you turn into an easy one saves {ht['usual'][2] - ht['usual'][3]} generations in the "
                        f"usual case, {per_s} seconds of footage: about {cm(saved)} with Seedance 2.5 at 1080p on "
                        f"{sd_payg['offer']['seller']}. On a feature, turning 100 close-ups into wides saves {cm(saved * 100)}. The page "
                        "does not price the voice-over itself."))
    ultra_a, ultra_m, annual_bill, monthly, breakeven, reg_bill, be_reg = C.breakeven(plan)
    be_regular = f" At the regular annual price ({cm(reg_bill)} a year) it is about {be_reg} months." if reg_bill else ""
    tactics.append(("Buy a year only if you will use it",
                    f"Higgsfield {plan_label(ultra_a)} is billed {cm(annual_bill)} for the year, against {cm(monthly)} for a "
                    f"month of {plan_label(ultra_m)}, so annual is cheaper from about {breakeven} months of use.{be_regular} "
                    "For one short film, a month of a monthly plan or pay as you go costs less."))
    tactics_html = "".join(f"<h3>{e(t)}</h3><p>{e(b)}</p>" for t, b in tactics)

    # ---------------------------------------------------------- text blocks
    model_rank = sorted((pp.usd(r, "usual"), ln, r) for ln in pc.lines(rows["feature"])
                        for r in [pc.cheapest(rows["feature"], "usual", ["1080p"], ln)] if r)
    u720 = {k: pc.cheapest(rows[k], "usual", ["720p", "768p"]) for k in PROJECTS}
    a1 = (
        f"With usual retries, at 1080p, regular prices and the cheapest seller of each model: a 5-minute short costs {rng_text('short5')}, a "
        f"20-minute short {rng_text('short20')} and a 90-minute feature {rng_text('feature')}. At 720p the cheapest routes are "
        + "; ".join(f"{C.fig(u720[k])} for a {RUNTIME_LABEL[k]}" for k in PROJECTS if u720[k])
        + ". These are regular prices; the tables below include sale prices while they last."
    )
    a_models = (
        "For a feature at 1080p in the usual case, the cheapest models are "
        + "; ".join(f"{ln} ({cell(r)} on {W(r, 'usual')})" for _, ln, r in model_rank[:3])
        + f". The most expensive is {model_rank[-1][1]} ({cell(model_rank[-1][2])}). This ranks price only, not what each "
        "model produces, and most sellers do not say whether their price includes spoken dialogue: check that the model you "
        "pick speaks, or budget a voice and lip-sync step."
    )
    unlim_live = deal_copy.hf_draft_unlimited_live(g)
    a_unlim = "" if not unlim_live else (
        "Plus (annual) includes 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p on the Higgsfield "
        "website, one generation at a time. That makes 480p test shots free in Higgsfield's regular video generator, which "
        "matters most on a feature with hundreds of shots. Higgsfield says unlimited and free generations do not work in MCP, "
        "Canvas or Supercomputer, so this page still prices drafts in credits (not verified for every Higgsfield tool)."
    )
    a_sellers = (
        "Each model is sold by several sellers: API sellers such as fal, Replicate, Runway, Atlas Cloud, WaveSpeed, Kie.ai, "
        "xAI and Google, and apps with plans such as Higgsfield, Magnific and Krea. The per-model tables below list every seller "
        f"we track, priced for a {RUNTIME_LABEL[DETAIL_RUNTIME]}. API sellers are built for developers: you call them "
        "from code or from a tool built on them. Apps such as Higgsfield work in a browser. Editing is not priced here: you "
        "keep characters consistent and cut the film yourself."
    )
    a_how = (
        "A film here is its finished runtime: 300 seconds for a 5-minute short, 1,200 for a 20-minute short and 5,400 for a "
        f"90-minute feature. We turn it into shots of {pc.CLIP_S} seconds (generating {pc.TRIM}× what the edit keeps), split "
        "them into hard and easy shots, and multiply by the tries per shot in each scenario. Pay-as-you-go prices are "
        "generations × seconds × the seller's rate. Subscription prices are what you are billed to get those credits within "
        "the production window (one month for the 5-minute short, two for the 20-minute short, six for the feature): whole "
        "months, annual plans for the whole year, no rollover, across every tier that sells the model, including first-month "
        "and sale prices while they last. Credits a seller quotes per 2, 4 or 6 seconds are prorated per second. Sound is on "
        "where it is priced separately. Prices come from our daily-checked price catalog and, for Kling 4.0, HappyWan, MAGI-2 "
        "and Higgsfield's web-app credits, from the seller pages quoted on our cheapest-seller guides, each with the date it was "
        "read. Script, storyboard images, voice, music, editing and upscaling are not included. The full method is on the "
        "about page."
    )
    faqs = [
        (QUESTION, a1),
        ("How many tries does an AI film take?", a_tries),
        ("Can a subscription cover a feature film?", a_months),
        ("Which AI video model is cheapest for a film?", a_models),
        ("Which sellers offer these models?", a_sellers),
        ("How do we calculate this?", a_how),
    ]
    if unlim_live:
        faqs.insert(4, ("Does unlimited Seedance 2.5 Draft make test shots free?", a_unlim))
    unlim_html = (f"<h2>{e(faqs[4][0])}</h2>\n<p>{e(a_unlim)}</p>" if unlim_live else "")
    q_sellers = "Which sellers offer these models?"

    takeaways = f"""<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>A 90-minute feature, usual case at 1080p: {e(cell(lo_f))} to {e(cell(hi_f))}</b> at regular prices, depending on the model. A 5-minute short is {e(rng_text('short5'))}.</li>
<li><b>Retries multiply the bill.</b> In our usual case a feature is {F.shots:,} shots and {F.generations('usual'):,} generations, about {num(round(F.multiplier('usual'), 1))} tries per shot.</li>
<li><b>Subscriptions cap how fast you can work.</b> {e(plan_or_payg)}</li>
{pp.sale_takeaway(g)}
<li><b>Affiliate links never change this price order.</b></li>
</ul>
</div>"""

    next_steps = f"""<div class="card" id="next-steps">
<h2>What to do next</h2>
<ul>
<li><b>Price your own runtime.</b> Change the length and tries in the <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a> calculator.</li>
<li><b>Compare one model in depth.</b> <a href="{root("/guides/cheapest-seedance-2-5/")}">Cheapest Seedance 2.5</a> · <a href="{root("/guides/cheapest-kling-4-0/")}">cheapest Kling 4.0</a> · <a href="{root("/guides/cheapest-happywan/")}">cheapest HappyWan</a> · <a href="{root("/guides/cheapest-magi-2/")}">cheapest MAGI-2</a>.</li>
<li><b>Check Higgsfield's plans.</b> {src(HF_PRICING, "See Higgsfield plans")}. Its Starter plan lists “{e(HF_STARTER_QUOTE)}”, not Seedance 2.5.</li>
<li><b>See current deals.</b> <a href="{root("/deals/")}">See current AI video deals</a>.</li>
<li><b>Enter a contest.</b> <a href="{root("/ai-video-contests/")}">See the AI video contests and film festivals open now</a>.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Prices follow our daily price check; Kling 4.0, HappyWan, MAGI-2 and Higgsfield web-app credits were read on the dates in each source note. {e(sale_text)} Higgsfield links are affiliate links; affiliate links never change this price order. This page compares price, not picture quality.</p>
{g["checked_line"]()}
{takeaways}
<p>Related: <a href="{root("/guides/ai-short-drama-generator-cost/")}">AI short drama cost</a> · <a href="{root("/guides/ai-music-video-generator-cost/")}">AI music video cost</a> · <a href="{root("/guides/higgsfield-pricing/")}">Higgsfield pricing explained</a> · <a href="{root("/guides/ai-video-project-budget/")}">AI video project budget</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>
{pop_table}
<p>Every model below: each cell is the least you pay for that model in that scenario at a single seller, among the sellers we track that state a resolution, at the seller and plan named under it. Sale and first-month prices are included while they last. “~” marks a rate the seller labels approximate; “estimated credit rate” marks a plan whose credits per second we estimated. A plan cell can sit close to the plan's credit limit, so a few extra takes may need a bigger plan or pay as you go.</p>
{scen_html}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_tries)} {src(INVIDEO_FAQ, "invideo")} <span class="small">(read {e(timefmt.day_label(INVIDEO_CHECKED))})</span></p>
{assume_table}

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_months)}</p>
{plan_table}

<h2>Ways to spend less on an AI film</h2>
{tactics_html}

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_models)}</p>

{unlim_html}

<h2>{e(q_sellers)}</h2>
<p>{e(a_sellers)}</p>
<p>All {len(rows[DETAIL_RUNTIME])} prices behind the tables above, by model, priced for a {e(RUNTIME_LABEL[DETAIL_RUNTIME])}. Open a model to see each seller's rate and what the short costs there in each scenario.</p>
{C.detail_html()}

<h2>What this page does not cover</h2>
<p>Picture quality, script and storyboard images, voice, music, editing, upscaling, and video-to-video or reference-video modes, which several sellers bill at a higher rate. Credit top-up packs are left out because the sellers we price publish no pack prices for them.</p>
{next_steps}
{g["how_block"](a_how)}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
