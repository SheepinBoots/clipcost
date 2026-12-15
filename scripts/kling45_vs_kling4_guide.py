"""Guide: Kling 4.5 vs Kling 4.0: what the upgrade costs.

Imported by scripts/build_site.py. Compares the two models only where one seller
lists both at the same resolution, so the gap is the model and not the seller.
Kling 4.5 figures come from scripts/kling45_guide.py and Kling 4.0 figures from
scripts/kling4_guide.py (one source of truth each). Kling 4.5 Preview makes 1080p
(with an optional 480p draft); Kling 4.0 makes 720p, 1080p and 4K, so 1080p is
the only resolution both list. Both make audio with the video. The page makes no
quality claim: it compares price, clip length, billing rules and features.
"""
import kling4_guide as k4
import kling45_guide as k45
import timefmt

PATH = "/guides/kling-4-5-vs-kling-4-0/"
LABEL = "Kling 4.5 vs Kling 4.0"
PHRASE = "Kling 4.5 vs Kling 4.0: what the upgrade costs"
QUESTION = "Does Kling 4.5 cost more than Kling 4.0?"

CHECKED = k45.CHECKED
MAX_S = {"Kling 4.5": k45.MAX_S, "Kling 4.0": 30}


def checked_label():
    return timefmt.day_label(CHECKED)


def pct(a, b):
    return (a / b - 1) * 100


def diff_text(a, b):
    d = pct(a, b)
    if abs(d) < 0.5:
        return "same price"
    return f"{d:+.0f}%"


def pairs():
    """(platform, Kling 4.5 1080p, Kling 4.0 1080p, k45 row, k4 row) for sellers listing both at 1080p."""
    k4_by = {r["platform"]: r for r in k4.ROWS}
    out = []
    for r in k45.ROWS:
        o = k4_by.get(r["platform"])
        if o and o.get("r1080") is not None and r.get("r1080") is not None:
            out.append((r["platform"], r["r1080"], o["r1080"], r, o))
    return sorted(out, key=lambda x: (pct(x[1], x[2]), x[0]))


def hf_ratio():
    return k45.HF_CREDITS["r1080"] / k4.HF_CREDITS["r1080"]


def _summary(g):
    rm = g["rate_money"]
    parts = []
    for platform, a, b, _r, _o in pairs():
        d = pct(a, b)
        word = "the same as" if abs(d) < 0.5 else (f"{abs(d):.0f}% less than" if d < 0 else f"{d:.0f}% more than")
        parts.append(f"on {platform} Kling 4.5 is {rm(a)}/s at 1080p, {word} Kling 4.0's {rm(b)}/s")
    return parts


def blurb(g):
    parts = _summary(g)
    return (
        "It depends on the seller: " + "; ".join(parts) + ". "
        f"In Higgsfield's web app Kling 4.5 uses about {hf_ratio():.1f}× the credits at 1080p. "
        f"Kling 4.5 clips run to {MAX_S['Kling 4.5']} s, Kling 4.0 to {MAX_S['Kling 4.0']} s."
    )


def description(g):
    ps = pairs()
    lo, hi = ps[0], ps[-1]
    rm = g["rate_money"]
    options = [
        f"Kling 4.5 vs 4.0 at 1080p: {diff_text(lo[1], lo[2])} on {lo[0]}, {diff_text(hi[1], hi[2])} on {hi[0]}, "
        f"{hf_ratio():.1f}× Higgsfield credits. Same-seller prices, checked {checked_label()}.",
        f"Kling 4.5 vs Kling 4.0 price per second on the same sellers, plus clip length, draft mode and what 4.5 can't do yet.",
    ]
    for text in options:
        if 120 <= len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is not 120-160 characters")


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    cost_money = g["cost_money"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    ps = pairs()
    head = ("<thead><tr><th>Seller</th><th>Kling 4.0, 1080p</th><th>Kling 4.5, 1080p</th><th>Difference</th>"
            "<th>30 s on 4.0</th><th>30 s on 4.5</th><th>45 s on 4.5</th><th>Source</th></tr></thead>")
    body_rows = ""
    for platform, a, b, r, o in ps:
        body_rows += (
            "<tr>"
            f"<td>{plat_link(platform, r['url'])}</td>"
            f'<td class="num">{rate_money(b)}</td><td class="num">{rate_money(a)}</td>'
            f'<td class="num">{e(diff_text(a, b))}</td>'
            f'<td class="num">{cost_money(b * 30)}</td><td class="num">{cost_money(a * 30)}</td>'
            f'<td class="num">{cost_money(a * MAX_S["Kling 4.5"])}</td>'
            f'<td><details class="src"><summary>source</summary><div class="math">'
            f'Kling 4.0 page lists: {e(o["quote"])} {src(o["url"], "Kling 4.0 pricing")} ({e(k4.CHECKED)}). '
            f'Kling 4.5 page lists: {e(r["quote"])} {src(r["url"], "Kling 4.5 pricing")} ({e(k45.CHECKED)}).</div></details></td>'
            "</tr>"
        )
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    hf_note = (f"Kling 4.0, pricing page: “{k4.HF_CREDIT_QUOTE}”. Kling 4.5, Higgsfield's Kling 4.5 post: “{k45.HF_CREDIT_QUOTE}”")
    hf_rows = (
        f"<tr><td>1080p</td><td class=\"num\">{k4.HF_CREDITS['r1080']:g}</td><td class=\"num\">{k45.HF_CREDITS['r1080']:g}</td>"
        f"<td class=\"num\">about {hf_ratio():.1f}×</td>"
        f'<td><details class="src"><summary>source</summary><div class="math">{e(hf_note)} '
        f'{src(k4.HF_PLANS, "Higgsfield pricing")} · {src(k45.HF_BLOG, "Higgsfield Kling 4.5 post")}</div></details></td></tr>'
        f"<tr><td>Cheapest setting</td><td class=\"num\">{k4.HF_CREDITS['flash']:g} (Kling 4.0 Flash, 720p)</td>"
        f"<td class=\"num\">{k45.HF_CREDITS['draft']:g} (480p draft)</td><td class=\"num\">—</td>"
        f'<td><details class="src"><summary>source</summary><div class="math">{e(hf_note)}</div></details></td></tr>'
    )
    hf_table = ("<div class=\"tblwrap fit\"><table><thead><tr><th>Setting</th><th>Kling 4.0 credits / s</th>"
                f"<th>Kling 4.5 credits / s</th><th>Kling 4.5 uses</th><th>Source</th></tr></thead><tbody>{hf_rows}</tbody></table></div>")

    summary = _summary(g)
    d45 = k45.cheapest("draft")
    fl = k4.cheapest(rows=k4.FLASH_ROWS)
    k4_720 = k4.cheapest("r720")
    m = min((r for r in k45.ROWS if None not in (r["draft"], r["final"], r["r1080"])),
            key=lambda r: (r["draft"] + r["final"], r["platform"]))
    be = k45.break_even(m["draft"], m["final"], m["r1080"])

    lead = (
        "Per second, Kling 4.5 Preview is not simply the pricier upgrade: the gap depends on where you buy. "
        + "; ".join(s[0].upper() + s[1:] if i == 0 else s for i, s in enumerate(summary)) + ". "
        f"The gap is far wider in Higgsfield's web app, where Kling 4.5 uses about {hf_ratio():.1f}× the credits of Kling 4.0 at 1080p. "
        f"Kling 4.5 makes clips up to {MAX_S['Kling 4.5']} seconds against {MAX_S['Kling 4.0']}, and adds a cheap 480p draft. "
        "Kling 4.0 keeps 720p, 4K, HDR, reference videos and video editing, none of which the Kling 4.5 pages we read list. "
        "This page compares price and features only, not output quality."
    )

    a1 = (
        "It depends on the seller. At 1080p, the only resolution both list, "
        + "; ".join(summary) + ". "
        f"Higgsfield's web app charges {k45.HF_CREDITS['r1080']:g} credits per second for Kling 4.5 at 1080p against "
        f"{k4.HF_CREDITS['r1080']:g} for Kling 4.0, about {hf_ratio():.1f}× as much. "
        "Kling has not published its own Kling 4.5 API price, so there is no official-to-official comparison yet."
    )

    a_cheap = (
        f"For testing ideas, Kling 4.5's 480p draft is the cheapest way into either model: {rate_money(d45['draft'])}/s on "
        f"{k45.join(k45.ties('draft', d45['draft']))}, against {rate_money(fl['r720'])}/s for Kling 4.0 Flash at 720p on {fl['platform']} "
        f"and {rate_money(k4_720['r720'])}/s for full Kling 4.0 at 720p on {k4_720['platform']}. "
        f"A draft is lower resolution than either, and turning it into 1080p costs the full 1080p rate again, so drafting only "
        f"saves money if you average more than {be:.2f} takes per clip you keep."
    )

    a_length = (
        f"Kling 4.5 makes one clip of 3 to {MAX_S['Kling 4.5']} seconds; Kling 4.0 stops at {MAX_S['Kling 4.0']}. "
        f"A {MAX_S['Kling 4.5']}-second shot on Kling 4.0 is two clips joined in editing, billed at the same per-second rate, "
        "so the longer limit saves work rather than money."
    )

    k4_input = ", ".join(f"{rate_money(v)}/s at {res}" for res, v in k4.INPUT_RATES)
    a_missing = (
        "Kling 4.5 Preview lists 480p drafts and 1080p only, so for 720p or 4K you still need Kling 4.0. "
        f"Kling 4.0 also has HDR (an extra {rate_money(k4.HDR[0][1])}/s at 1080p on Kling's API). "
        "fal's Kling 4.5 page says reference images are not in the preview and points to Kling 4.0 for reference-to-video and video editing. "
        f"Those Kling 4.0 jobs bill extra seconds when you add an input video, at lower rates ({k4_input} on Kling's API)."
    )

    faqs = [
        (QUESTION, a1),
        ("Which is cheaper for testing ideas?", a_cheap),
        ("How long can each clip be?", a_length),
        ("What can Kling 4.0 do that Kling 4.5 can't yet?", a_missing),
        ("How do we calculate this?", (
            "Each rate is the dollars per second the seller's own page states. A seller is compared only if it lists both models "
            "at 1080p, with no input video for Kling 4.0. Higgsfield's web app is compared in credits per second, so the plan price cancels out. "
            f"Kling 4.0 pages were read {timefmt.day_label(k4.CHECKED)} and Kling 4.5 pages {checked_label()}. "
            "The full method is on the about page."
        )),
    ]

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Kling 4.5 seller pages checked {e(k45.CHECKED_AT)}; Kling 4.0 seller pages checked {e(k4.CHECKED_AT)}.</p>
{g["checked_line"]()}
<p>Related: <a href="{root(k45.PATH)}">cheapest way to use Kling 4.5</a> · <a href="{root(k4.PATH)}">cheapest way to use Kling 4.0</a> · <a href="{root("/guides/kling-4-0-vs-kling-3-0/")}">Kling 4.0 vs Kling 3.0</a> · <a href="{root("/guides/kling-ai-pricing/")}">Kling AI pricing and credits</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Same seller, both models</h2>
<p>Dollars per second at 1080p, with the cost of a 30-second clip (Kling 4.0's longest) on each and a full {MAX_S['Kling 4.5']}-second clip on Kling 4.5.</p>
{table}

<h2>On Higgsfield plans</h2>
<p>Higgsfield's web app charges credits, so the comparison is in credits per second; the plan price applies to both models the same way.</p>
{hf_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_cheap)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_length)}</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_missing)} <span class="small">({src(k45.FAL_HUB, "fal Kling 4.5")}, {src(k4.KLING_API, "Kling API pricing")})</span></p>

<h2>What this page does not cover</h2>
<p>Output quality, and sellers that list only one of the two models. Those are on the <a href="{root(k45.PATH)}">cheapest Kling 4.5</a> and <a href="{root(k4.PATH)}">cheapest Kling 4.0</a> pages. Kling 4.5 is a preview, so its prices may change once Kling publishes its own.</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
