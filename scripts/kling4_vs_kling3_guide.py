"""Guide: Kling 4.0 vs Kling 3.0: what the upgrade costs.

Imported by scripts/build_site.py. Compares the two models only where one seller
lists both, so the gap is the model and not the seller. Kling 4.0 figures come
from scripts/kling4_guide.py (one source of truth). Kling 3.0 figures were read
from the price catalog where it holds them (Kling's own API at 720p and 1080p, so
they follow the daily check); the rest were read from the same sellers' pages at
CHECKED_AT and are typed in with their quotes.
Kling 4.0 makes stereo audio with every clip, so Kling 3.0 is compared with
native audio on, its closest match. The page makes no quality claim: it compares
price, clip length and billing rules.
"""
import json
import os

import kling4_guide as k4
import timefmt

PATH = "/guides/kling-4-0-vs-kling-3-0/"
LABEL = "Kling 4.0 vs Kling 3.0"
PHRASE = "Kling 4.0 vs Kling 3.0: what the upgrade costs"
QUESTION = "How much more does Kling 4.0 cost than Kling 3.0?"

CHECKED = "2026-12-13"
CHECKED_AT = "Dec 13, 2026, 1:20 PM ET (10:20 AM PT)"

KREA_K3 = "https://www.krea.ai/docs/api-reference/video/kling-30"
KLING_API = k4.KLING_API
HF_PLANS = k4.HF_PLANS
RES = ["720p", "1080p", "4K"]
KEY = {"720p": "r720", "1080p": "r1080", "4K": "r4k"}

PRICES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "prices.json")
# Kling 4K with native audio is not a catalog row (the catalog holds 4K without audio), so it stays typed.
K3_API_4K = 0.42


def _k3_api_catalog(path=PRICES):
    """Kling 3.0 with native audio on Kling's own API, $/s, from the catalog rows (720p, 1080p)."""
    rows = json.load(open(path, encoding="utf-8"))["rows"]
    out = {}
    for r in rows:
        if (r.get("model") == "kling-3-0" and r.get("platform") == "Kling API" and r.get("audio") is True
                and r.get("variant") == "Kling 3.0, audio" and r.get("resolution") in ("720p", "1080p")):
            out[r["resolution"]] = r["usd_per_second"]
    return out


_K3_API = _k3_api_catalog()

# Kling 3.0 with native audio, $/s.
K3 = {
    "Kling API (official)": {
        "url": KLING_API, "rates": {**_K3_API, "4K": K3_API_4K},
        "quote": (f"Kling 3.0 | With Native Audio | 720p ${_K3_API['720p']:g} /s | 1080p ${_K3_API['1080p']:g} /s (price catalog) | "
                  f"4K 3.0 Units (${K3_API_4K:g}) /s (Kling's page, {CHECKED})"),
    },
    "Krea API": {
        "url": KREA_K3, "rates": {"720p": 0.126, "1080p": 0.168, "4K": 0.42},
        "quote": "Standard Yes $0.126/sec · Pro Yes $0.168/sec · 4K Yes $0.42/sec",
        "note": "Krea names the tiers Standard, Pro and 4K; its Standard and Pro prices match Kling's own 720p and 1080p rates.",
    },
}

# Higgsfield web app, credits per 5-second clip, from higgsfield.ai/pricing.
# Kling 3.0 figures carry a "~" on the page, so the ratio is approximate.
HF_5S = {
    "720p": (12.5, 7, "Kling 4.0 720p 12.5 credits/5s · Kling 3.0 720p ~7 credits/5s"),
    "1080p": (18.75, 8, "Kling 4.0 1080p 18.75 credits/5s · Kling 3.0 1080p ~8 credits/5s"),
}

# Longest single clip, from Krea's API reference for each model (duration range).
MAX_SECONDS = {"Kling 4.0": 30, "Kling 3.0": 15}
LENGTH_QUOTES = "Kling 4.0 duration: Required range: 3 <= x <= 30 · Kling 3.0 duration: Required range: 3 <= x <= 15"


def checked_label():
    return timefmt.day_label(CHECKED)


def k4_rate(platform, res):
    for r in k4.ROWS:
        if r["platform"] == platform:
            return r.get(KEY[res])
    return None


def pairs():
    """(platform, res, k4 rate, k3 rate) for every seller and resolution with both prices."""
    out = []
    for platform, k3 in K3.items():
        for res in RES:
            a, b = k4_rate(platform, res), k3["rates"].get(res)
            if a is not None and b is not None:
                out.append((platform, res, a, b))
    return out


def pct(a, b):
    return (a / b - 1) * 100


def blurb(g):
    off = {res: (a, b) for p, res, a, b in pairs() if p == "Kling API (official)"}
    a, b = off["1080p"]
    return (
        f"On Kling's own API, Kling 4.0 costs {g['rate_money'](a)}/s at 1080p against {g['rate_money'](b)}/s for Kling 3.0 with audio "
        f"(+{pct(a, b):.0f}%). On Krea the two cost the same at 720p. Kling 4.0 clips run to {MAX_SECONDS['Kling 4.0']} s, Kling 3.0 to {MAX_SECONDS['Kling 3.0']} s."
    )


def description(g):
    off = {res: (a, b) for p, res, a, b in pairs() if p == "Kling API (official)"}
    a, b = off["1080p"]
    options = [
        f"Kling 4.0 costs {pct(a, b):.0f}% more than Kling 3.0 at 1080p on Kling's API ({g['rate_money'](a)} vs {g['rate_money'](b)}/s). "
        f"Same-seller prices, clip length and billing. Checked {checked_label()}.",
        f"Kling 4.0 vs Kling 3.0 price per second on the same sellers, plus clip length and billing rules.",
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

    k4_quote = {r["platform"]: (r["quote"], r["url"]) for r in k4.ROWS}

    head = ("<thead><tr><th>Seller</th><th>Resolution</th><th>Kling 3.0 (audio on)</th><th>Kling 4.0</th>"
            "<th>Difference</th><th>15 s on 3.0</th><th>15 s on 4.0</th><th>Source</th></tr></thead>")
    body_rows = ""
    for platform, res, a, b in pairs():
        q4, u4 = k4_quote[platform]
        k3 = K3[platform]
        diff = pct(a, b)
        diff_text = "same price" if abs(diff) < 0.5 else f"{diff:+.0f}%"
        body_rows += (
            "<tr>"
            f"<td>{plat_link(platform, k3['url'])}</td><td>{e(res)}</td>"
            f'<td class="num">{rate_money(b)}</td><td class="num">{rate_money(a)}</td>'
            f'<td class="num">{e(diff_text)}</td>'
            f'<td class="num">{cost_money(b * 15)}</td><td class="num">{cost_money(a * 15)}</td>'
            f'<td><details class="src"><summary>source</summary><div class="math">'
            f'Kling 3.0 page lists: {e(k3["quote"])} {src(k3["url"], "Kling 3.0 pricing")}. '
            f'Kling 4.0 page lists: {e(q4)} {src(u4, "Kling 4.0 pricing")}. {e(k3.get("note", ""))} · {e(CHECKED)}</div></details></td>'
            "</tr>"
        )
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    hf_rows = "".join(
        f"<tr><td>{e(res)}</td><td class=\"num\">~{b:g}</td><td class=\"num\">{a:g}</td><td class=\"num\">about {a / b:.1f}×</td>"
        f'<td><details class="src"><summary>source</summary><div class="math">Pricing page lists: {e(q)} {src(HF_PLANS, "Higgsfield pricing")} · {e(CHECKED)}</div></details></td></tr>'
        for res, (a, b, q) in HF_5S.items()
    )
    hf_table = ("<div class=\"tblwrap fit\"><table><thead><tr><th>Resolution</th><th>Kling 3.0 credits / 5 s</th>"
                f"<th>Kling 4.0 credits / 5 s</th><th>Kling 4.0 costs</th><th>Source</th></tr></thead><tbody>{hf_rows}</tbody></table></div>")

    off = {res: (a, b) for p, res, a, b in pairs() if p == "Kling API (official)"}
    kr = {res: (a, b) for p, res, a, b in pairs() if p == "Krea API"}
    flash_off = next(r for r in k4.FLASH_ROWS if r["platform"] == "Kling API (official)")["r720"]
    flash_low = k4.cheapest(rows=k4.FLASH_ROWS)

    lead = (
        f"On the same seller, Kling 4.0 costs more per second than Kling 3.0 with audio, by an amount that depends on where you buy. "
        f"On Kling's own API it is {rate_money(off['720p'][0])}/s against {rate_money(off['720p'][1])}/s at 720p (+{pct(*off['720p']):.0f}%) "
        f"and {rate_money(off['1080p'][0])}/s against {rate_money(off['1080p'][1])}/s at 1080p (+{pct(*off['1080p']):.0f}%). "
        f"On Krea, which sells Kling 4.0 under list, the two cost the same at 720p and Kling 4.0 is {pct(*kr['1080p']):.0f}% more at 1080p. "
        f"In Higgsfield's web app, Kling 4.0 uses about {HF_5S['720p'][0] / HF_5S['720p'][1]:.1f}× the credits at 720p. "
        f"Kling 4.0 also makes clips up to {MAX_SECONDS['Kling 4.0']} seconds, against {MAX_SECONDS['Kling 3.0']} for Kling 3.0. "
        "This page compares price only, not output quality."
    )

    a1 = (
        f"Between 0% and {max(pct(a, b) for _, _, a, b in pairs()):.0f}% more per second on the same pay-as-you-go seller, at the same resolution, "
        "with Kling 3.0's native audio on. "
        f"Kling's API: +{pct(*off['720p']):.0f}% at 720p, +{pct(*off['1080p']):.0f}% at 1080p, +{pct(*off['4K']):.0f}% at 4K. "
        f"Krea API: the same {rate_money(kr['720p'][0])}/s at 720p, +{pct(*kr['1080p']):.0f}% at 1080p, +{pct(*kr['4K']):.0f}% at 4K. "
        f"Higgsfield plan credits: about {HF_5S['720p'][0] / HF_5S['720p'][1]:.1f}× at 720p and {HF_5S['1080p'][0] / HF_5S['1080p'][1]:.1f}× at 1080p."
    )

    a_audio = (
        "Kling 4.0 makes stereo audio with its video, and Kling's price table lists no audio-off rate for it. Kling 3.0 is cheaper with audio off: "
        f"Kling's API lists {rate_money(0.084)}/s at 720p and {rate_money(0.112)}/s at 1080p without native audio. "
        f"If you add your own sound, compare against those: at 1080p on Kling's API, Kling 4.0 costs {off['1080p'][0] / 0.112:.1f}× as much."
    )

    a_length = (
        f"Kling 4.0 makes a single clip of 3 to {MAX_SECONDS['Kling 4.0']} seconds; Kling 3.0 stops at {MAX_SECONDS['Kling 3.0']}. "
        f"A 30-second shot on Kling 3.0 means two clips joined in editing, at the same per-second price, so the longer limit "
        "saves work rather than money."
    )

    a_flash = (
        f"Yes, if 720p is enough. Kling 4.0 Flash is {rate_money(flash_off)}/s on Kling's API, under Kling 3.0's "
        f"{rate_money(off['720p'][1])}/s with audio, and from {rate_money(flash_low['r720'])}/s on {flash_low['platform']}. "
        "Flash makes 720p only, up to 20 seconds."
    )

    a_input = (
        "Kling 4.0 bills extra seconds when you add an input video: the output duration times 2 when the input is no longer "
        "than the output, or input plus output when it is longer, at a lower per-second rate. Kling's API lists no such rule "
        "for Kling 3.0, which bills the output duration. A reference-video job can cost more on Kling 4.0 than the rates above suggest."
    )

    faqs = [
        (QUESTION, a1),
        ("Does audio change the comparison?", a_audio),
        ("How long can each clip be?", a_length),
        ("Is Kling 4.0 Flash cheaper than Kling 3.0?", a_flash),
        ("How does input video change the price?", a_input),
        ("How do we calculate this?", (
            "Each rate is the dollars per second the seller's own page states, with no input video. A seller is compared only "
            "if it lists both models at the same resolution. Kling 3.0 is shown with native audio on, because Kling 4.0 always makes audio. "
            f"Pages were read {checked_label()}. The full method is on the about page."
        )),
    ]

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Seller pages checked {e(CHECKED_AT)}.</p>
{g["checked_line"]()}
<p>Related: <a href="{root(k4.PATH)}">cheapest way to use Kling 4.0</a> · <a href="{root("/guides/cheapest-kling-3-0/")}">Kling 3.0 cost per second</a> · <a href="{root("/guides/kling-ai-pricing/")}">Kling AI pricing and credits</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Same seller, both models</h2>
<p>Dollars per second with no input video, Kling 3.0 with native audio on, and the cost of a 15-second clip (Kling 3.0's longest).</p>
{table}

<h2>On Higgsfield plans</h2>
<p>Higgsfield's pricing page lists credits per 5-second clip. Its Kling 3.0 figures are marked with “~”, so these ratios are approximate.</p>
{hf_table}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_audio)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_length)} <span class="small">Krea's API reference lists: {e(LENGTH_QUOTES)} ({src(k4.KREA, "Kling 4.0")}, {src(KREA_K3, "Kling 3.0")}).</span></p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_flash)}</p>

<h2>{e(faqs[4][0])}</h2>
<p>{e(a_input)}</p>

<h2>What this page does not cover</h2>
<p>Output quality. Kling 4.0 adds 4K with 10-bit HDR, 21:9 and longer clips, but whether the picture is worth the price depends on your shots. Sellers that list only one of the two models are on the <a href="{root(k4.PATH)}">cheapest Kling 4.0</a> and <a href="{root("/guides/cheapest-kling-3-0/")}">Kling 3.0</a> pages.</p>
{g["how_block"](faqs[5][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
