"""Guide: HappyWan (Wan 4.0) vs Wan 3.0: is it worth the price?

Imported by scripts/build_site.py. Compares the two models only where one seller
lists both, so the gap is the model and not the seller. HappyWan figures come
from scripts/happywan_guide.py (one source of truth, typed in from vendor pages).
Wan 3.0 pay-as-you-go rates come from the catalog rows in data/prices.json; the
one rate the catalog lacks (Higgsfield API Wan 3.0 at 720p) is typed in below
with its quote. Higgsfield web-app credits per 5 s are typed in from
higgsfield.ai/pricing for both models, and plan prices come from data/prices.json.
The page makes no quality claim: it compares price, clip length and access.
"""
import happywan_guide as hw
import typed_sales
import timefmt

PATH = "/guides/happywan-vs-wan-3-0/"
LABEL = "HappyWan vs Wan 3.0"
PHRASE = "HappyWan (Wan 4.0) vs Wan 3.0: is it worth the price?"
QUESTION = "Is HappyWan (Wan 4.0) worth the price over Wan 3.0?"
RES = ["480p", "720p", "1080p"]

# Pages below were read on this date (US Eastern).
CHECKED = "2026-12-12"
CHECKED_AT = "Dec 12, 2026, 11:15 PM ET (8:15 PM PT)"

HF_PLANS = "https://higgsfield.ai/pricing"
HF_API_WAN3 = "https://open.higgsfield.ai/models/alibaba/wan-3.0/text-to-video"
HF_API_HW = hw.HF_API
FAL_HW = hw.FAL
FAL_WAN3 = "https://fal.ai/models/alibaba/wan-3.0/text-to-video"
RUNWAY = hw.RUNWAY

# Longest single clip, from the Higgsfield API model pages (checked CHECKED_AT).
MAX_SECONDS = {"HappyWan": 45, "Wan 3.0": 30}
LENGTH_QUOTES = {
    "HappyWan": ("Happy Wan Text to Video 2 – 45s", HF_API_HW),
    "Wan 3.0": ("Wan 3.0 Text to Video 2 – 30s", HF_API_WAN3),
}

# Higgsfield web-app credits per 5-second clip (higgsfield.ai/pricing, model table).
# HappyWan comes from happywan_guide (no 480p listed); Wan 3.0 is typed in here.
WAN3_CREDITS_5S = {"480p": 3.75, "720p": 7.5, "1080p": 15}
WAN3_PRIME_CREDITS_5S = {"480p": 6.25, "720p": 13.75, "1080p": 27.5}

# Catalog fallback for a Wan 3.0 rate the catalog does not hold yet.
WAN3_TYPED = {
    ("wan-3-0", "Higgsfield API", "720p"): (
        0.075, "Standard self-serve rates (USD per video second): 480p $0.0375; 720p $0.0750; 1080p $0.1500.", HF_API_WAN3),
}

# Sellers that list both models, pay as you go. HappyWan side is looked up in hw.API_ROWS / hw.PRIME_ROWS.
SELLERS = [
    ("fal", FAL_WAN3),
    ("Higgsfield API", HF_API_WAN3),
    ("Runway API", RUNWAY),
    ("KreatorFlow", "https://kreatorflow.ai/wan-api"),
    ("GenMagic", "https://genmagic.co/api/v1/models?category=video"),
]
# The fal offer end, from data/typed_sales.json (fal-happywan-50, same end as deal fal-happywan-launch-50), shown in ET (PT).
FAL_OFFER_END = timefmt.et_pt(typed_sales.get("fal-happywan-50")["ends_at"])

EXAMPLE_LENGTHS = [10, 30, 45]


def checked_label():
    return timefmt.day_label(CHECKED)


def _hw_rate(platform, res, prime=False):
    for r in (hw.PRIME_ROWS if prime else hw.API_ROWS):
        if r["platform"] == platform and res in r["rates"]:
            return r["rates"][res]
    return None


def _wan3_row(g, platform, res, prime=False):
    """Wan 3.0 (or Prime) pay-as-you-go rate: catalog first, typed fallback. Returns dict or None."""
    model = "wan-3-0-prime" if prime else "wan-3-0"
    for r in g["rows"]:
        if (r.get("model") == model and r.get("kind") == "api" and r.get("platform") == platform
                and r.get("resolution") == res and r.get("usd_per_second") is not None
                and r.get("status") == "verified"):
            return {"usd": r["usd_per_second"], "url": r.get("source_url"), "checked": r.get("checked"),
                    "how": f"catalog row {r.get('id')}"}
    t = WAN3_TYPED.get((model, platform, res))
    if t:
        return {"usd": t[0], "url": t[2], "checked": CHECKED, "how": f"“{t[1]}”"}
    return None


def pairs(g, prime=False):
    """Rows where one seller lists both models at one resolution."""
    out = []
    for platform, _ in SELLERS:
        for res in RES:
            h = _hw_rate(platform, res, prime)
            w = _wan3_row(g, platform, res, prime)
            if h is None or w is None:
                continue
            out.append({"platform": platform, "res": res, "hw": h, "wan3": w["usd"], "wan3_src": w,
                        "gap": h / w["usd"] - 1})
    return out


def hf_plan_pairs(g, prime=False):
    """Higgsfield web plans: $/s for both models where the pricing table lists both."""
    hw_c = hw.HF_PRIME_CREDITS_5S if prime else hw.HF_CREDITS_5S
    w_c = WAN3_PRIME_CREDITS_5S if prime else WAN3_CREDITS_5S
    out = []
    for p in hw._hf_plans(g):
        for res in RES:
            if res not in hw_c or res not in w_c:
                continue
            out.append({"plan": p["name"], "res": res, "per_credit": p["per_credit"],
                        "usd_month": p["usd_month"], "credits": p["credits"],
                        "hw": p["per_credit"] * hw_c[res] / 5, "wan3": p["per_credit"] * w_c[res] / 5,
                        "hw_c": hw_c[res], "w_c": w_c[res], "bill": p["bill"], "checked": max(p["checked"], CHECKED)})
    return out


def _pct(x):
    return f"{round(x * 100):d}%"


def higgsfield_gap(g):
    """The HappyWan premium on the Higgsfield API at 1080p (same seller, standard edition)."""
    for p in pairs(g):
        if p["platform"] == "Higgsfield API" and p["res"] == "1080p":
            return p
    return None


def blurb(g):
    hf = higgsfield_gap(g)
    bit = (f" On the Higgsfield API it costs {_pct(hf['gap'])} more ({g['rate_money'](hf['hw'])}/s vs "
           f"{g['rate_money'](hf['wan3'])}/s at 1080p).") if hf else ""
    return ("On fal and the Runway API, HappyWan (Wan 4.0) costs the same per second as Wan 3.0." + bit
            + f" HappyWan makes clips up to {MAX_SECONDS['HappyWan']} s; Wan 3.0 stops at {MAX_SECONDS['Wan 3.0']} s.")


def description(g):
    hf = higgsfield_gap(g)
    options = [
        f"HappyWan (Wan 4.0) vs Wan 3.0: same $/s on fal and Runway, {_pct(hf['gap'])} more on Higgsfield, "
        f"45 s vs 30 s clips. Checked {checked_label()}.",
        f"HappyWan (Wan 4.0) vs Wan 3.0: same $/s on fal and Runway, {_pct(hf['gap'])} more on Higgsfield, 45 s vs 30 s clips.",
    ]
    for text in options:
        if len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is over 160 characters")


def clip_costs(g):
    """Cheapest same-seller 1080p clip cost for each length. Wan 3.0 over 30 s needs two clips."""
    ps = [p for p in pairs(g) if p["res"] == "1080p"]
    hw_best = min(ps, key=lambda p: (p["hw"], p["platform"]))
    w_best = min(ps, key=lambda p: (p["wan3"], p["platform"]))
    out = []
    for secs in EXAMPLE_LENGTHS:
        w_clips = -(-secs // MAX_SECONDS["Wan 3.0"])
        out.append({"secs": secs, "hw": hw_best["hw"] * secs, "hw_where": hw_best["platform"],
                    "wan3": w_best["wan3"] * secs, "wan3_where": w_best["platform"], "wan3_clips": w_clips})
    return out


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def money(v):
        return f"${v:,.2f}"

    std = pairs(g)
    prime = pairs(g, prime=True)
    plans = hf_plan_pairs(g)
    prime_plans = hf_plan_pairs(g, prime=True)
    hf = higgsfield_gap(g)
    order = [name for name, _ in SELLERS]
    same = [n for n in order if any(p["platform"] == n and abs(p["gap"]) < 1e-9 for p in std)]
    dearer = [n for n in order if any(p["platform"] == n and p["gap"] > 1e-9 for p in std)]
    costs = clip_costs(g)
    cheapest_hw = hw.cheapest_api()

    def gap_text(gap):
        if abs(gap) < 1e-9:
            return "same price"
        return f"HappyWan {_pct(gap)} more" if gap > 0 else f"HappyWan {_pct(-gap)} less"

    head = ("<thead><tr><th>Where</th><th>Res</th><th>HappyWan $/s</th><th>Wan 3.0 $/s</th>"
            "<th>Difference</th><th>Source</th></tr></thead>")

    def pair_tr(p, prime_rows=False):
        hw_row = next(r for r in (hw.PRIME_ROWS if prime_rows else hw.API_ROWS) if r["platform"] == p["platform"])
        w = p["wan3_src"]
        note = ""
        if p["platform"] == "fal" and not prime_rows and typed_sales.active("fal-happywan-50"):
            note = f'<div class="small">HappyWan 50% off offer until {e(FAL_OFFER_END)}; see note below</div>'
        return (
            "<tr>"
            f"<td>{plat_link(p['platform'], hw_row['url'])}</td>"
            f"<td>{e(p['res'])}</td>"
            f'<td class="num">{rate_money(p["hw"])}{note}</td>'
            f'<td class="num">{rate_money(p["wan3"])}</td>'
            f"<td>{e(gap_text(p['gap']))}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">HappyWan: “{e(hw_row["quote"])}” '
            f'{src(hw_row["url"], "HappyWan page")} · {e(hw_row.get("checked") or hw.CHECKED)}. Wan 3.0: {e(w["how"])} '
            f'{src(w["url"], "Wan 3.0 page")} · {e(w["checked"])}</div></details></td>'
            "</tr>"
        )

    def pair_table(rows, prime_rows=False):
        rows = sorted(rows, key=lambda p: (RES.index(p["res"]), p["platform"]))
        body = "".join(pair_tr(p, prime_rows) for p in rows)
        return f'<div class="tblwrap fit"><table>{head}<tbody>{body}</tbody></table></div>'

    plan_head = ("<thead><tr><th>Higgsfield plan</th><th>Res</th><th>HappyWan $/s</th><th>Wan 3.0 $/s</th>"
                 "<th>Difference</th><th>Math</th></tr></thead>")

    def plan_table(rows, hw_name, w_name):
        body = ""
        for p in sorted(rows, key=lambda p: (RES.index(p["res"]), p["hw"])):
            math = (f"${p['usd_month']:g}/mo ÷ {p['credits']:,} credits = {rate_money(p['per_credit'])} per credit. "
                    f"{hw_name} {p['hw_c']:g} credits per 5 s, {w_name} {p['w_c']:g} credits per 5 s, "
                    f"from the Higgsfield pricing table. Assumes every credit is used.")
            body += (
                "<tr>"
                f"<td>{plat_link('Higgsfield', HF_PLANS)} · {e(p['plan'])}<div class=\"small\">{e(p['bill'])}</div></td>"
                f"<td>{e(p['res'])}</td>"
                f'<td class="num">{rate_money(p["hw"])}</td>'
                f'<td class="num">{rate_money(p["wan3"])}</td>'
                f"<td>{e(gap_text(p['hw'] / p['wan3'] - 1))}</td>"
                f'<td><details class="src"><summary>math</summary><div class="math">{e(math)} '
                f'{src(HF_PLANS, "pricing page")} · {e(p["checked"])}</div></details></td>'
                "</tr>"
            )
        return f'<div class="tblwrap fit"><table>{plan_head}<tbody>{body}</tbody></table></div>'

    cost_head = ("<thead><tr><th>One 1080p video</th><th>HappyWan, lowest same-seller rate</th>"
                 "<th>Wan 3.0, lowest same-seller rate</th></tr></thead>")
    cost_body = ""
    for c in costs:
        w = f"{money(c['wan3'])} on {e(c['wan3_where'])}"
        if c["wan3_clips"] > 1:
            w += f' <div class="small">{c["wan3_clips"]} clips stitched together (Wan 3.0 stops at {MAX_SECONDS["Wan 3.0"]} s)</div>'
        cost_body += (f"<tr><td>{c['secs']} seconds</td><td>{money(c['hw'])} on {e(c['hw_where'])}</td>"
                      f"<td>{w}</td></tr>")
    cost_table = f'<div class="tblwrap fit"><table>{cost_head}<tbody>{cost_body}</tbody></table></div>'

    p720 = sorted([p for p in plans if p["res"] == "720p"], key=lambda p: p["hw"])
    c30 = next(c for c in costs if c["secs"] == 30)
    c45 = next(c for c in costs if c["secs"] == 45)

    lead = (
        f"Checked {checked_label()}: on {' and '.join(same)}, HappyWan (Wan 4.0) costs exactly what Wan 3.0 costs per second, "
        f"so the upgrade is free there. On Higgsfield, HappyWan costs {_pct(hf['gap'])} more: "
        f"{rate_money(hf['hw'])}/s vs {rate_money(hf['wan3'])}/s at 1080p on the API, and the same gap in web-app credits. "
        f"HappyWan makes one clip up to {MAX_SECONDS['HappyWan']} seconds; Wan 3.0 stops at {MAX_SECONDS['Wan 3.0']}. "
        "This page compares price, length and access, not picture quality. Affiliate links never change these numbers."
    )

    dearer_bits = []
    for name in dearer:
        bits = []
        for p in sorted((p for p in std if p["platform"] == name and p["gap"] > 1e-9), key=lambda p: RES.index(p["res"])):
            bits.append(f"{_pct(p['gap'])} more at {p['res']}")
        dearer_bits.append(f"{name} ({', '.join(bits)})")
    a1 = (
        f"It depends on where you buy. On {' and '.join(same)} the per-second price is the same for both models, so "
        f"trying HappyWan costs nothing extra. HappyWan costs more per second on {' and '.join(dearer_bits)}. "
        f"On Higgsfield web plans the gap is {_pct(hf['gap'])}. "
        f"A 30-second 1080p clip is {money(c30['hw'])} on HappyWan vs "
        f"{money(c30['wan3'])} on Wan 3.0 ({c30['wan3_where']}). Pay the extra if you need one continuous clip of "
        f"{MAX_SECONDS['Wan 3.0'] + 1} to {MAX_SECONDS['HappyWan']} seconds, or if HappyWan's results look better to you "
        "in a test. For clips of 30 seconds or less on Higgsfield, Wan 3.0 is the cheaper choice."
    )
    a2 = (
        f"Wan 3.0, where a seller prices them differently. On the Higgsfield API Wan 3.0 is "
        + ", ".join(f"{rate_money(p['wan3'])}/s" for p in sorted(std, key=lambda p: RES.index(p['res'])) if p['platform'] == 'Higgsfield API')
        + " at " + " / ".join(p["res"] for p in sorted(std, key=lambda p: RES.index(p['res'])) if p['platform'] == 'Higgsfield API')
        + ", and HappyWan is "
        + ", ".join(f"{rate_money(p['hw'])}/s" for p in sorted(std, key=lambda p: RES.index(p['res'])) if p['platform'] == 'Higgsfield API')
        + f". On Higgsfield plans at 720p, HappyWan works out to {rate_money(p720[0]['hw'])}/s and Wan 3.0 to "
        f"{rate_money(p720[0]['wan3'])}/s on {p720[0]['plan']} if every credit is used; that plan is {p720[0]['bill']}, "
        "and unused credits do not roll over. "
        f"Higgsfield's web app does not list HappyWan at 480p; Wan 3.0 is listed there at {WAN3_CREDITS_5S['480p']:g} credits per 5 s. "
        f"The lowest HappyWan rate anywhere we checked is {rate_money(cheapest_hw['usd'])}/s on {cheapest_hw['platform']} "
        f"({cheapest_hw['res']}, {cheapest_hw['status']}); see the cheapest HappyWan guide."
    )
    a3 = (
        f"Yes, that is the clearest difference. The Higgsfield API lists HappyWan at 2 to {MAX_SECONDS['HappyWan']} seconds "
        f"and Wan 3.0 at 2 to {MAX_SECONDS['Wan 3.0']} seconds. A {c45['secs']}-second 1080p video is one HappyWan clip at "
        f"{money(c45['hw'])} ({c45['hw_where']}), or {c45['wan3_clips']} Wan 3.0 clips at {money(c45['wan3'])} total "
        f"({c45['wan3_where']}) that you stitch yourself, with no guarantee the cut matches."
    )
    a4 = (
        "Neither is unlimited on any seller we checked. Higgsfield's pricing page lists free Happy Wan generations, up to "
        "1080p and up to 45 s: 2 on monthly Starter, Plus and Ultra plans and 4 on annual ones, on higgsfield.ai only. It "
        "lists no free or unlimited Wan 3.0 today. Higgsfield's 7-day unlimited Wan 3.0 bonus ended in October; see the Wan "
        "3.0 unlimited guide. We found no HappyWan or Wan 3.0 weights on Alibaba's Wan-AI Hugging Face page; the open "
        "models listed there are Wan 2.2 releases, so there is no free local option for either."
    )
    faqs = [
        (QUESTION, a1),
        ("Which is cheaper per second, HappyWan or Wan 3.0?", a2),
        ("Does HappyWan make longer videos than Wan 3.0?", a3),
        ("Is either model free or unlimited?", a4),
        ("How do we calculate this?", (
            "We compare the two models only where one seller lists both, using each seller's own dollars per second, or a "
            "credit count per second times the credit price the page states (Runway). Wan 3.0 rates come from the VidFare "
            "price catalog; HappyWan is not in the catalog yet, so its rates were read from each seller's page. A Higgsfield "
            "plan figure is plan price ÷ credits × credits per 5 s ÷ 5, and it assumes every credit you pay for is used. "
            "Clip costs are seconds × the lowest same-seller 1080p rate. The full method is on the about page."
        )),
    ]

    hidden = ([
        ("fal's HappyWan offer",
         f"fal's HappyWan pages list $0.05 / $0.10 / $0.20 per second and also say “Get 50% off this endpoint until "
         f"January 14, 2027 at 00:00 UTC” ({FAL_OFFER_END}). The page does not say whether the listed rate already includes "
         f"the 50%. If it does not, HappyWan is half the Wan 3.0 price on fal until then. The tables use the listed rate "
         f"({src(FAL_HW, 'fal HappyWan')}, checked {checked_label()})."),
    ] if typed_sales.active("fal-happywan-50") else []) + [
        ("Input video costs extra on HappyWan",
         f"Editing, extending and reference-to-video bill the source clip too. Higgsfield API: price = (input video seconds + "
         f"output seconds) × rate. Runway lists 5 / 10 / 20 credits per second of input video for happywan; its wan3 row lists "
         f"no input-video charge ({src(HF_API_HW, 'Higgsfield API')}, {src(RUNWAY, 'Runway API pricing')})."),
        ("Credit plans",
         "Higgsfield plan figures assume every credit is used on this one model. Credits do not roll over, and "
         + ("annual Plus and Ultra prices are the current sale prices" if any(p["sale"] for p in hw._hf_plans(g))
            else "plan prices are the regular prices in our catalog")
         + f" ({src(HF_PLANS, 'Higgsfield pricing')})."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{b}</p>" for t, b in hidden)

    spec_rows = [
        ("Longest single clip", f"{MAX_SECONDS['HappyWan']} s", f"{MAX_SECONDS['Wan 3.0']} s"),
        ("Resolutions sold", "480p, 720p, 1080p", "480p, 720p, 1080p"),
        ("Audio", "Generated with the video (fal: optional audio)", "Generated with the video (Higgsfield: native audio)"),
        ("Faster edition", "HappyWan Prime", "Wan 3.0 Prime"),
        ("Free on Higgsfield plans", "2 gens (monthly) or 4 (annual), up to 1080p and 45 s", "None listed"),
        ("Unlimited anywhere", "No", "No (Higgsfield's 7-day window ended in October)"),
        ("Weights on Wan-AI Hugging Face", "None found", "None found"),
    ]
    spec_body = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in spec_rows)
    spec_table = (f'<div class="tblwrap fit"><table><thead><tr><th></th><th>HappyWan (Wan 4.0)</th><th>Wan 3.0</th></tr>'
                  f"</thead><tbody>{spec_body}</tbody></table></div>")
    len_src = " · ".join(f"{e(m)}: “{e(q)}” {src(u, 'page')}" for m, (q, u) in LENGTH_QUOTES.items())

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seller pages checked {e(CHECKED_AT)}.</p>
{g["checked_line"]()}
<p>Related: <a href="{root("/guides/cheapest-happywan/")}">cheapest HappyWan (Wan 4.0)</a> · <a href="{root("/guides/cheapest-wan-3-0/")}">cheapest Wan 3.0</a> · <a href="{root("/guides/wan-3-0-unlimited/")}">Wan 3.0 unlimited</a> · <a href="{root("/models/wan-3-0/")}">Wan 3.0 prices</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Same seller, both models</h2>
<p>Pay-as-you-go dollars per second where one seller lists both. HappyWan is also called Wan 4.0; both are Alibaba models.</p>
{pair_table(std)}

<h2>Higgsfield plans</h2>
<p>Higgsfield's web app charges credits per 5 seconds. HappyWan is not listed at 480p.</p>
{plan_table(plans, "Happy Wan", "Wan 3.0")}

<h2>What a whole video costs</h2>
<p>At 1080p, using the lowest rate from a seller that lists both models.</p>
{cost_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a2)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a3)}</p>
{spec_table}
<p class="small">Clip lengths: {len_src} · {e(CHECKED)}.</p>

<h2>Prime editions</h2>
<p>Both models have a faster Prime edition that costs more.</p>
{pair_table(prime, prime_rows=True)}
{plan_table(prime_plans, "Happy Wan Prime", "Wan 3.0 Prime")}

<h2>Hidden costs</h2>
{hidden_html}

<h2>{e(faqs[3][0])}</h2>
<p>{e(a4)}</p>

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)}:</b> Higgsfield API Wan 3.0 $0.0375 / $0.075 / $0.15 per second and HappyWan $0.05 / $0.10 / $0.20; HappyWan clips 2 to 45 s and Wan 3.0 clips 2 to 30 s on the Higgsfield API; Higgsfield web app Happy Wan 10 / 20 credits per 5 s at 720p / 1080p, Happy Wan Prime 15 / 32.5, Wan 3.0 3.75 / 7.5 / 15 at 480p / 720p / 1080p, and Wan 3.0 Prime 6.25 / 13.75 / 27.5; Runway happywan and wan3 both 5 / 10 / 20 credits per second at $0.01 a credit; fal HappyWan $0.05 / $0.10 / $0.20 with a 50% off offer. fal and Runway Wan 3.0 rates are from the price catalog, last checked {e(timefmt.day_label(g["LAST"]))}. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): HappyWan $0.075 / $0.15 / $0.30 and Wan 3.0 $0.045 / $0.09 / $0.18 at 480p / 720p / 1080p.</p>
<p><b>Unknown:</b> whether fal's listed HappyWan rate already includes its 50% offer; how the two models compare on quality (we do not score it); a refund rule for failed generations on either model.</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
