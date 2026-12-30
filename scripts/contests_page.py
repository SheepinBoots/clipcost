"""/ai-video-contests/: every open AI video contest, challenge and film festival we have found.

Facts live in data/contests.json, one record per contest. Nothing here types a contest fact or a
price: contest text comes from the record, and every dollar figure for making an entry comes from
project_cost, the same method as the AI film cost guide.

A contest leaves the page by itself once it has closed. The cutoff is the exact closing instant when
the organizer gives an hour, otherwise the end of that day in the last time zone on Earth (UTC-12),
so nobody loses a contest early. The build applies the cutoff and a small script applies it again
between builds.

A malformed record is skipped with a warning, so it can never stop the daily price build.
test_contests.py fails on the same record.
"""
import datetime
import json
import math
import os
import re
import sys

import project_cost as pc
import project_page as pp
import timefmt

PATH = "/ai-video-contests/"
LABEL = "AI video contests"
PHRASE = "AI Video Contests & Film Festivals Open Now"
H1 = "AI video contests, challenges and film festivals open now"
DESC = ("Every open AI video contest, challenge and film festival we track: deadlines, winner dates, prizes, "
        "who can enter, rules, and what an entry costs to make.")
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "contests.json")

GROUPS = ("tool", "festival", "regional")
LOCKS = ("any", "model", "platform", "unstated")
ELIGIBILITY = ("worldwide", "except", "restricted", "only", "unstated")
PRIZE_TYPES = ("cash", "credits", "likes", "none", "unstated")
FEE_TYPES = ("free", "paid", "unstated")
REQUIRED = ("id", "name", "group", "closes", "requirements", "source", "checked", "lock",
            "eligibility", "prize_type", "fee_type")
RES = ("720p", "768p", "1080p")

# Model lines the cost table shows, with the page that compares every seller of that line.
LINES = {
    "muse-video-2": ("Muse Video 2", "/guides/cheapest-muse-video-2/"),
    "MiniMax H3 Max Turbo": ("MiniMax H3 Max Turbo", "/models/minimax-hailuo/"),
    "MAGI-2": ("MAGI-2", "/guides/cheapest-magi-2/"),
    "HappyWan (Wan 4.0)": ("HappyWan (Wan 4.0)", "/guides/cheapest-happywan/"),
    "Wan 3.0": ("Wan 3.0", "/guides/cheapest-wan-3-0/"),
    "Grok Imagine 1.5": ("Grok Imagine 1.5", "/guides/grok-imagine-video-cost/"),
    "Kling 4.0": ("Kling 4.0", "/guides/cheapest-kling-4-0/"),
    "Kling 3.0": ("Kling 3.0", "/guides/cheapest-kling-3-0/"),
    "kling-4-5": ("Kling 4.5 Preview", "/guides/cheapest-kling-4-5/"),
    "Veo 3.1 Fast": ("Veo 3.1 Fast", "/guides/veo-3-1-pricing/"),
    "seedance-2-6": ("Seedance 2.6", "/guides/cheapest-seedance-2-6/"),
    "Seedance 2.5": ("Seedance 2.5", "/guides/cheapest-seedance-2-5/"),
    "Runway Gen-4.5": ("Runway Gen-4.5", "/guides/runway-pricing/"),
}
# contests.json "model" -> project_cost line
MODEL_LINE = {"kling-4-5": "kling-4-5", "happywan": "HappyWan (Wan 4.0)", "seedance-2-6": "seedance-2-6"}


# ------------------------------------------------------------------ data
def parse(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def problems(c, today=None):
    """Everything wrong with one record, as text. Empty when the record is good."""
    if not isinstance(c, dict):
        return ["not a record"]
    out = [f"missing {k}" for k in REQUIRED if not c.get(k)]
    if out:
        return out
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", c["id"]):
        out.append("id is not a slug")
    for key, allowed in (("group", GROUPS), ("lock", LOCKS), ("eligibility", ELIGIBILITY),
                         ("prize_type", PRIZE_TYPES), ("fee_type", FEE_TYPES), ("source", ("organizer", "listing"))):
        if c[key] not in allowed:
            out.append(f"{key} is {c[key]!r}")
    if not (c.get("url") or c.get("listing_url")):
        out.append("no link")
    if c["source"] == "listing" and not c.get("listing_url"):
        out.append("a listing record needs listing_url")
    if c["source"] == "organizer" and not c.get("url"):
        out.append("an organizer record needs url")
    for key in ("url", "listing_url"):
        if c.get(key) and not c[key].startswith("https://"):
            out.append(f"{key} is not https")
    if c["lock"] == "platform" and not c.get("platform"):
        out.append("platform lock without a platform")
    if c["lock"] == "model" and c.get("model") not in MODEL_LINE:
        out.append("model lock without a known model")
    if c.get("model") and c["model"] not in MODEL_LINE:
        out.append(f"unknown model {c['model']!r}")
    for key in ("cash_usd", "min_seconds", "main_seconds"):
        if key in c and not (type(c[key]) is int and c[key] > 0):
            out.append(f"{key} is not a positive whole number")
    if c.get("opens_at") and not c.get("opens"):
        out.append("opens_at without opens")
    try:
        for key in ("closes_at", "opens_at"):
            if c.get(key) and parse(c[key]).tzinfo is None:
                raise ValueError(f"{key} has no time zone")
        closes = datetime.date.fromisoformat(c["closes"])
        if c.get("closes_at") and abs((parse(c["closes_at"]).date() - closes).days) > 1:
            out.append("closes_at is not on the closing date")
        if c.get("opens") and datetime.date.fromisoformat(c["opens"]) > closes:
            out.append("opens after it closes")
        checked = datetime.date.fromisoformat(c["checked"])
        if checked > (today or timefmt.us_today()) + datetime.timedelta(days=1):
            out.append("checked is in the future")
    except (ValueError, TypeError) as exc:
        out.append(f"bad date: {exc}")
    if "so" + "ra" in re.findall(r"[a-z]+", json.dumps(c).lower()):
        out.append("names a model this site does not cover")
    return out


def load(path=DATA):
    """Good records in closing order. Bad ones are reported and skipped."""
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)["contests"]
    except (OSError, ValueError, KeyError) as exc:
        print(f"contests: could not read {path}: {exc}", file=sys.stderr)
        return []
    good, seen = [], set()
    for c in raw:
        try:
            bad = problems(c)
        except Exception as exc:  # any surprise in one record must not stop the price build
            bad = [f"{type(exc).__name__}: {exc}"]
        cid = c.get("id") if isinstance(c, dict) else c
        if not bad and cid in seen:
            bad = ["duplicate id"]
        if bad:
            print(f"contests: skipped {cid}: {'; '.join(bad)}", file=sys.stderr)
            continue
        seen.add(c["id"])
        good.append(c)
    return sorted(good, key=lambda c: (cutoff(c), c["name"].lower()))


def cutoff(c):
    """The instant a contest stops being listed."""
    if c.get("closes_at"):
        return parse(c["closes_at"])
    day = datetime.date.fromisoformat(c["closes"]) + datetime.timedelta(days=1)
    return datetime.datetime(day.year, day.month, day.day, 12, tzinfo=datetime.timezone.utc)


def now_utc():
    if os.environ.get("VIDFARE_NOW"):
        return parse(os.environ["VIDFARE_NOW"])
    return datetime.datetime.now(datetime.timezone.utc)


def status(c, now):
    """'closed', 'upcoming' or 'open'. A contest with no stated start is taken as open."""
    if now >= cutoff(c):
        return "closed"
    if c.get("opens_at"):
        return "upcoming" if now < parse(c["opens_at"]) else "open"
    if c.get("opens") and now.astimezone(timefmt.PT).date().isoformat() < c["opens"]:
        return "upcoming"
    return "open"


# ------------------------------------------------------------------ words
def closes_text(c):
    if c.get("closes_at"):
        return timefmt.et_pt(c["closes_at"])
    return f"{timefmt.day_label(c['closes'])}, hour not stated"


def length_text(seconds):
    if seconds < 60:
        return f"{seconds}-second"
    return f"{seconds // 60}-minute" if seconds % 60 == 0 else f"{seconds}-second"


def plural(n, one, many=None):
    return f"{n} {one if n == 1 else (many or one + 's')}"


# ------------------------------------------------------------------ what an entry costs
class Costs:
    """Entry costs from project_cost: the AI film guide's method, one month to finish."""

    def __init__(self, g):
        self.g = g
        self._tables = {}
        self._sound = {r["id"]: ((r.get("variation") or {}).get("audio")) for r in g["rows"] if r.get("id")}

    def cm(self, v):
        """cost_money with thousands separators."""
        whole, dot, cents = self.g["cost_money"](v).partition(".")
        return f"${int(whole.lstrip('$')):,}{dot}{cents}"

    def project(self, seconds, promos=True):
        P = pc.Project(f"contest-{seconds}", length_text(seconds), seconds, "0.5", True, 1, "entry")
        P.promos = promos
        return P

    def table(self, seconds, promos=True):
        key = (seconds, promos)
        if key not in self._tables:
            self._tables[key] = pc.table(self.g, self.project(seconds, promos))
        return self._tables[key]

    def best(self, seconds, line, seller=None, kind=None, res=RES, promos=True):
        rows = [r for r in self.table(seconds, promos) if seller is None or r["offer"]["seller"] == seller]
        return pc.cheapest(rows, "usual", res, line, kind)

    def sound(self, r):
        """Sound as the seller's price row states it."""
        a = r["offer"].get("audio")
        if a is None:
            stated = {self._sound.get(i) for i in r["offer"].get("row_ids") or []}
            a = True if stated == {"with"} else False if stated == {"without"} else None
        if a is None and re.search(r"sound: (?:audio|sound) included", r["offer"].get("note") or ""):
            a = True
        return "with sound" if a is True else "no sound" if a is False else "sound not stated"

    def seller(self, r):
        if r["offer"]["kind"] != "payg":
            return pp.who(r, "usual", self.cm)
        name = r["offer"]["seller"]
        return f"{name}{'' if 'API' in name else ' API'}, pay as you go" + (" (estimated rate)" if r["offer"]["approx"] else "")

    def where(self, r):
        return f"{self.seller(r)}, {r['offer']['res']}, {self.sound(r)}"

    def money(self, r):
        return pp.cell_money(r, "usual", self.cm)

    def ranked(self, seconds, kind=None, res=RES, seller=None, promos=True):
        """[(name, path, row)] for the model lines on this page, cheapest first."""
        out = []
        for line, (name, path) in LINES.items():
            r = self.best(seconds, line, seller, kind, res, promos)
            if r:
                out.append((name, path, r))
        return sorted(out, key=lambda t: (t[2]["usual"]["usd"], t[2]["usual"]["credits"] or 0, t[0]))

    def higgsfield_credits(self, seconds, line):
        """Fewest Higgsfield credits a line needs for this length, whether or not one plan covers it."""
        P = self.project(seconds)
        found = [(math.ceil(o["cps"] * P.generations("usual") * pc.billed_seconds(o)), o["res"]) for o in pc.all_offers(self.g)
                 if o["line"] == line and o["seller"] == "Higgsfield" and o["kind"] == "plan" and o["rank"] and o["res"] in RES]
        return min(found) if found else None


def credits(r):
    return f"{math.ceil(r['usual']['credits']):,}"


def links(g, pairs):
    return " · ".join(f'<a href="{g["root"](p)}">{g["e"](t)}</a>' for t, p in pairs)


BASE_LINKS = [("price table", "/"), ("credit calculator", "/calculator/")]
RETRIES = "counting usual retries"


def sale_end(g):
    """When the Higgsfield first-month sale on record ends, or '' when none is live."""
    for d in pc._live_hf_deals(g):
        if (d.get("conditions") or {}).get("first_months") == 1:
            return g["dealmod"].format_end_display(d, short=True) or ""
    return ""


def higgsfield_box(g, costs, c, now):
    e = g["e"]
    secs = c.get("min_seconds") or 60
    later = status(c, now) == "upcoming"
    # An entry that cannot start yet is priced without today's sale, which may be over by then.
    promos = "none" if later else True
    rows = costs.ranked(secs, seller="Higgsfield", promos=promos)
    if not rows:
        return ["<b>Entries are made on Higgsfield.</b> No single monthly plan we track covers the shortest entry."]
    name, _p, r = rows[0]
    ps = [f"<b>From {e(costs.money(r))} for a {e(length_text(secs))} entry</b>, the shortest allowed, {RETRIES}. That is about "
          f"{e(credits(r))} credits with {e(name)} on {e(costs.where(r))}."]
    for line in ("kling-4-5", "Seedance 2.5"):
        want = LINES[line][0]
        hit = next((x for n, _x, x in rows if n == want), None)
        if hit:
            if hit is not r:
                ps.append(f"With {e(want)}: {e(costs.money(hit))}, about {e(credits(hit))} credits on {e(costs.where(hit))}.")
        else:
            need = costs.higgsfield_credits(secs, line)
            if need:
                ps.append(f"{e(want)} at {need[1]} needs about {need[0]:,} credits, more than one month of any Higgsfield plan we track.")
    end = sale_end(g)
    if later:
        text = (f"Entries open {e(timefmt.day_label(c['opens']))} and are made inside a contest project. Those are regular prices. ")
        if end:
            text += f"A first-month sale is on now and due to end {e(end)}, before entries open. "
        ps.append(text + "Monthly credits run out when the plan renews, so buying early only helps if they last until you can enter.")
    elif r["usual"].get("first") is not None and end:
        ps.append(f"The first-month sale price is due to end {e(end)}. The plan then renews at {e(costs.cm(r['usual']['regular']))} a month unless you cancel.")
    return ps


def cost_box(g, costs, c, now):
    """The 'what it costs to make' block on a tool contest."""
    e = g["e"]
    secs = c.get("min_seconds")
    ps, more, style = [], [], "btn"
    if c.get("grant"):
        ps.append(f"<b>Ask about free credits first.</b> {e(c['grant'])}")
    if c.get("no_rate"):
        ps.append(f"<b>This has to be made in {e(c['platform'])} {e(c['no_rate'])}.</b> We do not have a price for {e(c['no_rate'])}, so check "
                  "the credit cost shown there before you buy a plan.")
    elif c.get("platform") == "Higgsfield":
        ps += higgsfield_box(g, costs, c, now)
    if c.get("platform") == "Higgsfield":
        button = ("Compare Higgsfield plans", "/guides/higgsfield-pricing/")
        more = [("cheapest Kling 4.5", "/guides/cheapest-kling-4-5/"), ("cheapest Seedance 2.5", "/guides/cheapest-seedance-2-5/"),
                ("cheapest Wan 3.0", "/guides/cheapest-wan-3-0/"), ("Higgsfield promo codes", "/guides/higgsfield-promo-code/")]
    elif c["lock"] == "platform":
        line = MODEL_LINE.get(c.get("model"))
        if c.get("share"):
            ps.append(f"<b>You have to make most of it on {e(c['platform'])}.</b> \"What to submit\" says how much. We do not track its prices, "
                      "so check its credit cost first.")
        else:
            ps.append(f"<b>Your entry has to be made on {e(c['platform'])}.</b> Footage from another site may not count. We do not track its prices, "
                      "so check its credit cost first.")
        if line:
            name, path = LINES[line]
            r = costs.best(60, line)
            if r:
                ps.append(f"Want to practice first? One finished minute of {e(name)} costs from {e(costs.money(r))} "
                          f"({e(costs.where(r))}), {RETRIES}.")
            button, style = (f"Compare {name} prices", path), "btn ghost"
        else:
            ps.append("Would you rather choose your own tool? We saw no required tool on most film festival pages below.")
            button, style = ("See any-tool festivals", "#ai-film-festivals"), "btn ghost"
    else:
        line = MODEL_LINE.get(c.get("model")) if c["lock"] == "model" else None
        res = tuple(x for x in RES if x == c["min_res"]) if c.get("min_res") else RES
        label = f"a {length_text(secs)} entry, the shortest allowed" if secs else "one finished minute"
        ranked = [(LINES[line][0], LINES[line][1], costs.best(secs or 60, line, res=res))] if line else costs.ranked(secs or 60, res=res)
        ranked = [t for t in ranked if t[2]]
        button = ("Compare entry costs by model", "#entry-cost")
        if ranked:
            name, path, r = ranked[0]
            if line:
                ps.append(f"<b>From {e(costs.money(r))} for {e(label)}</b>, made with {e(name)} ({e(costs.where(r))}), {RETRIES}. "
                          "Check the rules for which sites count.")
            elif c["lock"] == "unstated":
                ps.append(f"We did not see a required tool or length, so check the rules first. As a guide, one finished minute costs from "
                          f"{e(costs.money(r))} with {e(name)} ({e(costs.where(r))}), {RETRIES}.")
            else:
                ps.append(f"<b>From {e(costs.money(r))} for {e(label)}</b>, with {e(name)} ({e(costs.where(r))}), {RETRIES}. "
                          "The page we read names no required tool, so you can choose your model.")
                plan = next(iter(costs.ranked(secs or 60, kind="plan")), None)
                if plan:
                    ps.append(f"Prefer an app with a monthly plan? From {e(costs.money(plan[2]))} with {e(plan[0])} on {e(costs.where(plan[2]))}.")
            if c.get("main_seconds"):
                ps.append(f"For {e(c['main_note'])}, it is from {e(costs.money(costs.ranked(c['main_seconds'])[0][2]))} the same way.")
            button = (f"Cheapest {name} prices", path)
            more = [] if line else [("all entry costs", "#entry-cost"), ("cheapest Kling 4.5", "/guides/cheapest-kling-4-5/"),
                                    ("cheapest Seedance 2.6", "/guides/cheapest-seedance-2-6/"), ("cheapest HappyWan", "/guides/cheapest-happywan/")]
    tail = [p for p in more + BASE_LINKS if p[1] != button[1]]
    return ('<div class="ccost"><p class="ccost-h">What it costs to make</p>' + "".join(f"<p>{p}</p>" for p in ps)
            + f'<p><a class="{style}" href="{g["root"](button[1])}">{e(button[0])}</a></p>'
            + f'<p class="small clinks">Also: {links(g, tail)}</p></div>')


# ------------------------------------------------------------------ one contest
def rules_link(g, c):
    """The way out to the organizer, or to the listing when no organizer page is known."""
    e = g["e"]
    bits = []
    if c.get("url"):
        href, rel = g["outbound"](c["url"])
        bits.append(f'<a href="{e(href)}" rel="{rel}" target="_blank" aria-label="Official page and rules: {e(c["name"])}">Official page and rules</a>')
    if c["source"] == "listing":
        href, rel = g["outbound"](c["listing_url"])
        bits.append(f'<a href="{e(href)}" rel="{rel}" target="_blank" aria-label="Listing we read: {e(c["name"])}">Listing we read</a>')
    return " · ".join(bits) + f' · Checked {timefmt.day_label(c["checked"])}'


def badge(c):
    if c["source"] == "organizer":
        return '<span class="tag verified">organizer\'s page read</span>'
    return '<span class="tag estimate">from a listing, not confirmed</span>'


def made_text(c):
    if c.get("made_with"):
        return "No required tool on the page we read" if c["made_with"] == "Any AI tool" else c["made_with"]
    return "Not stated, check the rules"


def facts(g, c):
    """(label, text) rows plus the list of facts the source does not state."""
    rows = [("Closes", closes_text(c))]
    missing = []

    def add(label, key, name):
        if c.get(key):
            rows.append((label, c[key] if key != "opens" else timefmt.day_label(c[key])))
        else:
            missing.append(name)
    add("Opens", "opens", "start date")
    add("Winners", "results", "when winners are named")
    add("Prizes", "prize", "prizes")
    add("Who can enter", "where", "eligible countries")
    add("Theme", "theme", "theme")
    rows.append(("Made with", made_text(c)))
    rows.append(("What to submit", c["requirements"]))
    add("Entry fee", "fee", "entry fee")
    add("Age", "age", "age limit")
    if c.get("note"):
        rows.append(("Good to know", c["note"]))
    return rows, missing


def card_sentence(c):
    """One contest in one line, from the same facts its card shows."""
    fee = {"free": "Free entry", "unstated": "Entry fee not stated"}.get(c["fee_type"]) or f"Entry fee: {c['fee']}"
    return (f"Closes {closes_text(c)}. Prize: {c.get('prize') or 'not stated'}. Who can enter: {c.get('where') or 'not stated'}. {fee}.")


def attrs(c):
    made = "any" if c["lock"] == "any" else "unstated" if c["lock"] == "unstated" else c.get("model") or ("higgsfield" if c.get("platform") == "Higgsfield" else "other")
    return (f'id="{c["id"]}" data-contest data-cutoff="{int(cutoff(c).timestamp() * 1000)}" data-prize="{c["prize_type"]}" '
            f'data-fee="{c["fee_type"]}" data-open="{c["eligibility"]}" data-made="{made}" data-src="{c["source"]}"')


def fact_list(g, c, skip=()):
    e = g["e"]
    rows, missing = facts(g, c)
    html = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows if k not in skip)
    if missing:
        html += f"<dt>Not stated</dt><dd>{e(', '.join(missing).capitalize())}</dd>"
    return f"<dl>{html}</dl>"


def tool_card(g, costs, c, now):
    """Closing time, prize and cost in view. The other facts are open too, and fold on phones."""
    e = g["e"]
    org = f"Run by {e(c['organizer'])}. " if c.get("organizer") else ""
    where = c.get("where") or "Countries not stated"
    return (f'<article class="card contest ctool" {attrs(c)}><h3>{e(c["name"])}</h3><p class="small">{org}{badge(c)}</p>'
            f'<p class="cwhen">Closes {e(closes_text(c))}</p><p class="csub">{e(c.get("prize") or "Prizes not stated")} · {e(where)}</p>'
            f'<div class="cgrid"><details class="more" open><summary>Dates, winners, rules and fee</summary>'
            f'{fact_list(g, c, skip=("Closes", "Prizes", "Who can enter"))}<p class="small clinks">{rules_link(g, c)}</p></details>'
            f'{cost_box(g, costs, c, now)}</div></article>')


def row_card(g, c):
    """A festival or local contest: the key facts in view, the rest one tap away."""
    e = g["e"]
    fee = {"free": "Free entry", "unstated": "Entry fee not stated"}.get(c["fee_type"]) or f"Entry fee {c['fee']}"
    bits = [fee, c.get("prize") or "Prizes not stated", c.get("where") or "Countries not stated"]
    price = "" if c["lock"] == "platform" else (
        f'<p class="small clinks">Price your film: {links(g, [("entry costs by model", "#entry-cost")] + BASE_LINKS)}</p>')
    return (f'<details class="contest crow" {attrs(c)}><summary><h3>{e(c["name"])}</h3>'
            f'<span class="cwhen">Closes {e(closes_text(c))}</span>'
            f'<span class="csub">{e(" · ".join(bits))}{e(src_note(c))}</span></summary>'
            f'{fact_list(g, c, skip=("Closes",))}{price}<p class="small">{badge(c)}</p><p class="small clinks">{rules_link(g, c)}</p></details>')


# ------------------------------------------------------------------ page
def cash_usd(cs):
    """Contests with a US dollar cash total that does not depend on likes, biggest first."""
    return sorted((c for c in cs if c.get("cash_usd") and c["prize_type"] == "cash"), key=lambda c: (-c["cash_usd"], cutoff(c)))


def confirmed_cash(cs):
    return [c for c in cash_usd(cs) if c["source"] == "organizer" and not c.get("cash_source")]


def dollars(n):
    return f"${n:,.0f}"


def cash_text(c):
    if c.get("prize_short"):
        return c["prize_short"]
    return dollars(c["cash_usd"]) + (" in total, according to a listing" if c["source"] == "listing" else " in total")


def anchor(g, c, text=None):
    return f'<a href="#{c["id"]}">{g["e"](text or c["name"])}</a>'


def src_note(c):
    return " (from a listing)" if c["source"] == "listing" else ""


def takeaways(g, costs, opened, upcoming, now):
    e = g["e"]
    items = []
    big = next(iter(confirmed_cash([c for c in opened if cutoff(c) > now + datetime.timedelta(days=3)])), None)
    if big:
        items.append(f"<b>Biggest cash total we confirmed with an organizer, with time left to enter:</b> {anchor(g, big)}, {dollars(big['cash_usd'])}, "
                     f"closes {e(closes_text(big))}.")
    nxt = next(iter(cash_usd(upcoming)), None)
    if nxt:
        items.append(f"<b>Opening soon:</b> {anchor(g, nxt)}, {dollars(nxt['cash_usd'])}. Entries open {e(timefmt.day_label(nxt['opens']))} "
                     f"and close {e(closes_text(nxt))}.")
    easy = [c for c in opened if c["fee_type"] == "free" and c["eligibility"] in ("worldwide", "except") and c["lock"] == "any"
            and c["prize_type"] == "cash" and c["source"] == "organizer" and cutoff(c) > now + datetime.timedelta(days=3)]
    if easy:
        items.append("<b>Free to enter, cash prize, no required tool, open to most countries:</b> " + ", ".join(anchor(g, c) for c in easy[:6]) + ".")
    ranked = costs.ranked(60)
    if ranked:
        (n, _p, r), (n2, _p2, r2) = ranked[0], ranked[-1]
        items.append(f'<b>One finished minute costs about</b> {e(costs.money(r))} with {e(n)} ({e(costs.where(r))}) to {e(costs.money(r2))} with {e(n2)} '
                     f'({e(costs.where(r2))}), {RETRIES}. <a href="#entry-cost">Price your entry</a>.')
    return '<div class="card" id="takeaways">\n<h2>Key takeaways</h2>\n<ul>' + "".join(f"<li>{i}</li>" for i in items) + "</ul>\n</div>"


def biggest(g, opened, upcoming, limit=6):
    e = g["e"]
    top = cash_usd(opened + upcoming)[:limit]
    if len(top) < 3:
        return ""
    rows = "".join(
        f'<tr data-cutoff="{int(cutoff(c).timestamp() * 1000)}"><td>{anchor(g, c)}</td><td data-label="Cash">{e(cash_text(c)[:1].upper() + cash_text(c)[1:])}</td>'
        f'<td data-label="Dates">{e("Opens " + timefmt.day_label(c["opens"]) + ". " if c in upcoming else "")}Closes {e(closes_text(c))}</td>'
        f'<td data-label="Required tool">{e(made_text(c))}</td></tr>' for c in top)
    return (f'<h2 id="biggest-prizes">Which AI video contests pay the most cash?</h2>\n<p>These have the largest US dollar cash totals we found. '
            f'The total is shared between all the winners.</p>\n<div class="tblwrap fit centry"><table><thead><tr><th>Contest</th><th>Cash</th><th>Dates</th>'
            f'<th>Required tool</th></tr></thead><tbody>{rows}</tbody></table></div>')


def cost_section(g, costs):
    e, root = g["e"], g["root"]
    sizes = ((30, "30 seconds"), (60, "1 minute"), (180, "3 minutes"), (300, "5 minutes"))
    body = ""
    for name, path, _r in costs.ranked(60):
        cells = ""
        line = next(k for k, v in LINES.items() if v[0] == name)
        for s, label in sizes:
            r = costs.best(s, line)
            cells += f'<td data-label="{label}">' + (f'<b>{e(costs.money(r))}</b> <span class="small">{e(costs.where(r))}</span>' if r else
                                                    "No plan covers it in a month") + "</td>"
        body += f'<tr><td><a href="{root(path)}">{e(name)}</a></td>{cells}</tr>'
    plans = ""
    for s, label in sizes:
        hit = next(iter(costs.ranked(s, kind="plan")), None)
        if hit:
            plans += (f'<tr><td>{label}</td><td data-label="You pay"><b>{e(costs.money(hit[2]))}</b></td><td data-label="Plan">{e(costs.where(hit[2]))}</td>'
                      f'<td data-label="Model"><a href="{root(hit[1])}">{e(hit[0])}</a></td></tr>')
    P = costs.project(60)
    usual = pc.scenario_tuple("usual")
    return f"""<h2 id="entry-cost">What does it cost to make a contest entry?</h2>
<p>It depends on the model, the length and how many retries you need. If a contest names its own tool, use that tool, not the cheapest one here.</p>
<h3>If you want an app, not code</h3>
<p>This is the cheapest monthly or yearly plan we track that covers each length at 720p or higher, at its full bill.</p>
<div class="tblwrap fit centry"><table><thead><tr><th>Finished length</th><th>You pay</th><th>Plan</th><th>Model</th></tr></thead><tbody>{plans}</tbody></table></div>
<h3>Every model, cheapest way we track</h3>
<p>Prices marked API are pay as you go and mostly meant for developers. Tap a model to compare all its sellers, plans included.</p>
<div class="tblwrap fit centry"><table><thead><tr><th>Model</th>{"".join(f"<th>{label}</th>" for _s, label in sizes)}</tr></thead><tbody>{body}</tbody></table></div>
<p class="small">These are estimates in US dollars, before VAT and local taxes. Our assumptions: you generate {pc.TRIM}× the finished length in {pc.CLIP_S}-second shots, half the shots are hard ({usual[2]} tries each) and half easy ({usual[3]} tries each), and you finish within one month. One finished minute is then {P.shots} shots and {P.generations("usual") * pc.CLIP_S} seconds of generated video. The cheapest model may not suit your film. Price table last checked {e(timefmt.day_label(g["LAST"]))}; each model's page shows its own dates.</p>
<ul>
<li><b>Compare every price per second:</b> <a href="{root("/")}">AI video price table</a></li>
<li><b>Turn plan credits into seconds:</b> <a href="{root("/calculator/")}">credit calculator</a></li>
<li><b>Price a whole project:</b> <a href="{root("/guides/ai-video-project-budget/")}">project budget planner</a>, <a href="{root("/guides/ai-movie-generator-cost/")}">AI film cost</a>, <a href="{root("/guides/ai-music-video-generator-cost/")}">AI music video cost</a>, <a href="{root("/guides/ai-short-drama-generator-cost/")}">AI short drama cost</a></li>
<li><b>Pay less:</b> <a href="{root("/deals/")}">live AI video deals</a>, <a href="{root("/guides/free-ai-video-generators/")}">free AI video generators</a></li>
</ul>"""


def names(cs, limit=5):
    return "; ".join(f"{c['name']} ({closes_text(c)})" for c in cs[:limit])


def faqs(g, costs, opened, upcoming, now):
    out = []
    org = [c for c in opened if c["source"] == "organizer"]
    fest = [c for c in opened if c["group"] == "festival"]
    day = timefmt.day_label(max(c["checked"] for c in opened))
    tools = [c for c in org if c["group"] == "tool"]
    out.append(("What AI video contests are open right now?",
                f"VidFare lists {len(opened)} open AI video contests, challenges and film festivals as of {day}. "
                f"We read the organizer's own page for {len(org)} of them."
                + (f" The next tool-run contests to close, from the organizers' pages, are: {names(tools)}." if tools else "")))
    big, listed = confirmed_cash(org), [c for c in cash_usd(opened) if c.get("cash_source") or c["source"] == "listing"]
    if big:
        text = (f"Of the contests open now, {big[0]['name']} has the largest US dollar cash total we confirmed on an organizer's page: "
                f"{dollars(big[0]['cash_usd'])}. It closes {closes_text(big[0])}.")
        if listed and listed[0]["cash_usd"] > big[0]["cash_usd"]:
            text += f" {listed[0]['name']} offers {cash_text(listed[0])}."
        nxt = cash_usd(upcoming)
        if nxt and nxt[0]["cash_usd"] > big[0]["cash_usd"]:
            text += f" {nxt[0]['name']} offers {dollars(nxt[0]['cash_usd'])}, but entries only open {timefmt.day_label(nxt[0]['opens'])}."
        out.append(("Which AI video contest has the biggest prize?", text))
    hf = [c for c in opened + upcoming if c.get("platform") == "Higgsfield" and not c.get("no_rate")]
    if hf:
        bits = []
        for c in hf:
            later = c in upcoming
            top = next(iter(costs.ranked(c.get("min_seconds") or 60, seller="Higgsfield", promos="none" if later else True)), None)
            if top:
                bits.append(f"{c['name']} needs at least {length_text(c['min_seconds']).replace('-', ' ')}{'s' if c['min_seconds'] != 60 else ''} of video, from "
                            f"{costs.money(top[2])} with {top[0]} on {costs.where(top[2])}")
        if bits:
            out.append(("What is the cheapest way to enter a Higgsfield contest?",
                        ". ".join(bits) + f". These estimates count usual retries, and the entry is made on Higgsfield. The price is the full plan bill."))
    kling = [c for c in opened if c.get("model") == "kling-4-5"]
    if len(kling) > 1:
        read = sum(c["source"] == "organizer" for c in kling)
        out.append(("When is the Kling animation contest deadline?",
                    f"We list {len(kling)} open contests that ask for Kling 4.5 Preview, each run by a different platform: {names(kling, 10)}. "
                    f"We read the organizer's own page for {read}; the rest come from contest listings."))
    free = [c for c in org if c["group"] == "festival" and c["fee_type"] == "free"]
    if free:
        every = sum(c["fee_type"] == "free" for c in fest)
        out.append(("Which AI film festivals have free entry?",
                    f"{every} of the {len(fest)} open festivals we list are free to enter. We read the organizer's page for {len(free)} of them: {names(free, 12)}."))
    ranked = costs.ranked(60)
    if ranked:
        lo, hi = ranked[0], ranked[-1]
        out.append(("How much does it cost to make an AI video for a contest?",
                    f"One finished minute costs from {costs.money(lo[2])} with {lo[0]} ({costs.where(lo[2])}) to {costs.money(hi[2])} with {hi[0]} "
                    f"({costs.where(hi[2])}), {RETRIES}. These are estimates from current prices. A contest that names its own tool costs "
                    "whatever that tool charges."))
    locked = [c for c in opened if c["lock"] in ("platform", "model")]
    out.append(("Do I have to use the contest's own AI tool?",
                f"Often, yes. {len(locked)} of the {len(opened)} open contests here name a tool or model you must use. We did not see a required tool for the "
                "rest, but we have not read every rulebook. Read the organizer's rules before you pay for credits."))
    return out


FILTER_JS = """
(function(){
var cs=[].slice.call(document.querySelectorAll('[data-contest]')),now=Date.now();
function past(el){return +el.getAttribute('data-cutoff')<=now}
[].forEach.call(document.querySelectorAll('[data-cutoff]'),function(el){if(past(el))el.classList.add('is-past')});
var f=document.getElementById('contestFilters'),out=document.getElementById('contestCount');
function run(){
  var free=f.querySelector('#cFree').checked,cash=f.querySelector('#cCash').checked,world=f.querySelector('#cWorld').checked,read=f.querySelector('#cRead').checked,made=f.querySelector('#cMade').value,n=0,all=0;
  cs.forEach(function(c){
    var d=c.dataset,hide=(free&&d.fee!=='free')||(cash&&d.prize!=='cash')||(world&&d.open!=='worldwide'&&d.open!=='except')||(read&&d.src!=='organizer')||(made&&d.made!==made);
    c.classList.toggle('is-filtered',!!hide);
    if(!c.classList.contains('is-past')){all++;if(!hide)n++}
  });
  var t=n===all?'Showing all '+all+', including any opening soon.':n+' of '+all+' match.';
  if(free||world)t+=' Contests that do not state '+(free&&world?'a fee or their countries':free?'a fee':'their countries')+' are hidden.';
  out.textContent=t;
  [].forEach.call(document.querySelectorAll('.csoon li'),function(li){var c=document.getElementById(li.querySelector('a').hash.slice(1));li.classList.toggle('is-filtered',!!c&&c.classList.contains('is-filtered'))});
  [].forEach.call(document.querySelectorAll('[data-contest-group]'),function(s){
    var live=[].some.call(s.querySelectorAll('[data-contest]'),function(c){return !c.classList.contains('is-filtered')&&!c.classList.contains('is-past')});
    var none=s.querySelector('.cnone');if(none)none.hidden=live;
  });
}
f.addEventListener('input',run);
document.getElementById('cClear').addEventListener('click',function(){[].forEach.call(f.querySelectorAll('input'),function(i){i.checked=false});f.querySelector('#cMade').value='';run()});
function show(){var t=location.hash&&document.getElementById(location.hash.slice(1));if(!t||!t.hasAttribute('data-contest'))return;if(t.classList.contains('is-filtered'))document.getElementById('cClear').click();var d=t.tagName==='DETAILS'?t:t.querySelector('details');if(d)d.open=true;t.scrollIntoView()}
window.addEventListener('hashchange',show);
document.addEventListener('click',function(e){var a=e.target.closest('a[href^="#"]');if(a&&a.hash===location.hash)setTimeout(show,0)});
if(window.matchMedia('(max-width:800px)').matches)[].forEach.call(document.querySelectorAll('.ctool details'),function(d){d.open=false});
f.hidden=false;run();show();
})();
"""

FILTERS = """<fieldset class="filters" id="contestFilters" hidden><legend>Find one you can enter</legend>
<label class="chk" for="cFree"><input type="checkbox" id="cFree"> free entry</label>
<label class="chk" for="cCash"><input type="checkbox" id="cCash"> cash prize</label>
<label class="chk" for="cWorld"><input type="checkbox" id="cWorld"> worldwide, some countries excluded</label>
<label class="chk" for="cRead"><input type="checkbox" id="cRead"> organizer's page read</label>
<select id="cMade" aria-label="Made with"><option value="">Any requirement</option><option value="any">No required tool seen</option><option value="higgsfield">Made on Higgsfield</option><option value="kling-4-5">Kling 4.5 Preview</option><option value="happywan">HappyWan</option><option value="seedance-2-6">Seedance 2.6</option></select>
<button type="button" class="btn ghost" id="cClear">Clear</button>
<span class="small" id="contestCount" role="status" aria-live="polite"></span></fieldset>"""


def group_html(hid, title, intro, cards, foot=""):
    return (f'<h2 id="{hid}">{title}</h2>\n{intro}\n<div data-contest-group>{"".join(cards)}'
            f'<p class="cnone" hidden>No contest here matches these filters.</p></div>{foot}')


def build(g, now=None, contests=None):
    """(title, description, body, head) for the page."""
    e, root = g["e"], g["root"]
    now = now or now_utc()
    cs = [c for c in (load() if contests is None else contests) if status(c, now) != "closed"]
    opened = [c for c in cs if status(c, now) == "open"]
    upcoming = [c for c in cs if status(c, now) == "upcoming"]
    costs = Costs(g)
    title = f"{PHRASE} ({g['MONTH']})"
    title = title if len(title) <= 60 else PHRASE
    crumbs = [("Prices", "/"), (LABEL, PATH)]
    head = g["ld_script"](g["breadcrumb_ld"](crumbs))
    crumb = f'<p class="small"><a href="{root("/")}">Prices</a> › {LABEL}</p>'
    if not opened:
        body = (f'{crumb}<h1>{H1}</h1><p class="lead">No contest we track is open today. Check back, or see '
                f'<a href="{root("/")}">AI video prices</a>.</p>{g["byline_html"]()}')
        return title, DESC, body, head
    checked = max(c["checked"] for c in cs)
    week = [c for c in opened if c["group"] != "regional" and cutoff(c) <= now + datetime.timedelta(days=7)]
    n_read = sum(c["source"] == "organizer" for c in opened)
    n_cash = sum(c["prize_type"] == "cash" for c in opened)
    n_free = sum(c["fee_type"] == "free" for c in opened)

    def order(xs):
        return sorted(xs, key=lambda c: (cutoff(c), c["source"] != "organizer", c["name"].lower()))
    tool = order(c for c in opened if c["group"] == "tool")
    fest = order(c for c in opened if c["group"] == "festival")
    regional = order(c for c in opened if c["group"] == "regional")
    soon = "".join(
        f'<li data-cutoff="{int(cutoff(c).timestamp() * 1000)}">{anchor(g, c)}<br><span class="small">Closes {e(closes_text(c))}. '
        f'{e(c.get("prize") or "Prizes not stated")}{e(src_note(c))}.</span></li>' for c in week)
    fq = faqs(g, costs, opened, upcoming, now)
    top = biggest(g, opened, upcoming)
    parts = [f"""{crumb}
<h1>{H1}</h1>
<p class="lead">Pick a contest, check the deadline, prize and rules, and see what an entry could cost before you buy credits.</p>
<p>We list <b>{plural(len(opened), "open contest")}</b>: {n_cash} offer cash and {n_free} are free to enter. We read the organizer's own page for {n_read}. The other {len(opened) - n_read} come from contest listings and are marked. They are sorted by closing date, not by who pays us.</p>
{g["byline_html"]()}
<p class="small">Last checked {timefmt.day_label(checked)}.</p>
<p class="cbtns"><a class="btn" href="#find">Find a contest</a> <a class="btn ghost" href="#entry-cost">Price an entry</a></p>
{takeaways(g, costs, opened, upcoming, now)}
<div class="cjump">{'<a href="#biggest-prizes">Biggest prizes</a>' if top else ""}{'<a href="#closing-soon">Closing in 7 days</a>' if week else ""}<a href="#tool-contests">Tool contests ({len(tool)})</a>{f'<a href="#opening-soon">Opening soon ({len(upcoming)})</a>' if upcoming else ""}<a href="#entry-cost">Entry costs</a><a href="#ai-film-festivals">Film festivals ({len(fest)})</a>{f'<a href="#regional-contests">Local contests ({len(regional)})</a>' if regional else ""}</div>
<div id="find">{FILTERS}</div>
{top}"""]
    if week:
        local = (' Local contests are <a href="#regional-contests">listed separately</a>.' if any(cutoff(c) <= now + datetime.timedelta(days=7) for c in regional) else "")
        parts.append(f'<h2 id="closing-soon">Which AI video contests close in the next 7 days?</h2>\n<p>Sorted by closing time.{local}</p>\n<ul class="csoon">{soon}</ul>')
    parts.append("""<h2 id="how-to-pick">First contest? How to enter without wasting money</h2>
<ol>
<li><b>Read the official rules first.</b> Check your country, the required tool, the length and the resolution. If a contest needs its own platform, a cheaper seller of the same model may not count.</li>
<li><b>See what the prize depends on.</b> Some prizes need a set number of likes, and some are credits, not cash. Ask how prizes are paid in your country.</li>
<li><b>Make one short test clip</b> before you buy a bigger plan.</li>
<li><b>Add up the full cost.</b> Count the entry fee, the footage and any plan renewal. Check who can use your video after you enter.</li>
<li><b>Submit a day early</b> on the organizer's page. Many do not say what hour they close.</li>
</ol>""")
    parts.append(group_html(
        "tool-contests", "Contests run by AI video tools and brands",
        "<p>Most of these make you use their own tool, so check that first. Under each one is what we know about the cost, with links to the cheapest prices.</p>",
        [tool_card(g, costs, c, now) for c in tool]))
    if upcoming:
        parts.append(group_html(
            "opening-soon", "AI video contests opening soon",
            "<p>You cannot enter these yet. They move into the open list on their start date.</p>",
            [tool_card(g, costs, c, now) for c in upcoming]))
    parts.append(cost_section(g, costs))
    parts.append(g["guide_faq_html"](fq))
    parts.append(g["news_box"](
        "Not ready to buy credits yet?",
        "Every Friday, VidFare Weekly emails you the AI video models that got cheaper that week. Free, unsubscribe anytime."))
    parts.append(group_html(
        "ai-film-festivals", "AI film festivals taking entries",
        '<p>We did not see a required tool on these pages, so you can usually choose the model. <a href="#entry-cost">Compare entry costs</a> first. '
        "Tap a festival for its dates, fee and rules.</p>",
        [row_card(g, c) for c in fest]))
    if regional:
        parts.append(group_html(
            "regional-contests", "Local contests, mostly in China, Korea and Taiwan",
            "<p>These come from contest listings, and the rules are often only in the local language. Some accept entrants from anywhere. Check who can enter and how prizes are paid before you spend on one.</p>",
            [row_card(g, c) for c in regional]))
    parts.append(f"""<h2 id="how-we-check">How we check contests</h2>
<p>For a contest marked "organizer's page read", we took the facts from the organizer's page or its entry page on a festival site. If one detail came from a listing, the entry says so. For one marked "from a listing", we could only read a contest directory, such as aicontest.info or aifilmcontests.com, so confirm it before you spend money. "Not stated" means the page we read does not say. If two pages give different dates, we normally show the earlier one and say so. Closing times are US Eastern, with Pacific in brackets.</p>
<p>We cannot promise this is every contest in the world. Organizers change dates and rules, and theirs are the ones that count. Do you run one that is missing? <a href="{root("/contact/")}">Tell us about it</a>.</p>
<script>{FILTER_JS}</script>""")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": H1, "numberOfItems": len(opened),
          "itemListElement": [{"@type": "ListItem", "position": i, "name": c["name"], "description": card_sentence(c), "url": f'{g["SITE_URL"]}{PATH}#{c["id"]}'}
                              for i, c in enumerate(tool + fest + regional, 1)]}
    head = g["ld_join"](g["breadcrumb_ld"](crumbs), ld, g["guide_faq_ld"](PATH, fq))
    return title, DESC, "\n".join(parts), head


def render(g):
    title, desc, body, head = build(g)
    if not 120 <= len(desc) <= 160:
        raise SystemExit(f"{PATH} meta description is {len(desc)} characters, want 120-160")
    g["page"](PATH, title, desc, body, PATH, head)


# ------------------------------------------------------------------ pieces for other pages
def for_model(g, model):
    """A line for a model guide: open contests that ask for this model. Empty when there are none."""
    now = now_utc()
    hits = [c for c in load() if c.get("model") == model and status(c, now) == "open"]
    if not hits:
        return ""
    name = LINES[MODEL_LINE[model]][0]
    return (f'<p>Entering a contest? <a href="{g["root"](PATH)}">See the open AI video contests that ask for {g["e"](name)}</a>, '
            "with deadlines, prizes and who can enter.</p>")


def llms_line(g):
    now = now_utc()
    cs = load()
    opened = sorted((c for c in cs if status(c, now) == "open"), key=cutoff)
    out = [f"- [AI video contests, challenges and film festivals open now]({g['SITE_URL']}{PATH}): {len(opened)} open contests with closing dates, "
           "when winners are named, prizes, theme, who can enter, required tool, entry fee, and what an entry costs to make."]
    big = confirmed_cash(opened)
    if big:
        out.append(f"- Largest US dollar cash total confirmed with an organizer among open contests: {big[0]['name']}, {dollars(big[0]['cash_usd'])}, "
                   f"closes {closes_text(big[0])}.")
    nxt = cash_usd([c for c in cs if status(c, now) == "upcoming"])
    if nxt:
        out.append(f"- Opening soon: {nxt[0]['name']}, {dollars(nxt[0]['cash_usd'])}, entries open {timefmt.day_label(nxt[0]['opens'])}.")
    return "\n".join(out)
