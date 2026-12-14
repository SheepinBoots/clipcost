"""Page pieces shared by the use-case cost guides (music video, short drama, film).

project_cost prices a project at every seller of every model; this module turns those priced rows
into the HTML and sentences the guides share: scenario tables, the assumptions table, the
per-model seller tables, and the computed ways to spend less. Each guide keeps its own lead, FAQs,
dedicated-tool sections and typed sources.

Everything here is computed from the rows; nothing types a price.
"""
import math
from decimal import Decimal

import project_cost as pc
import timefmt

# How each plan family's tiers are limited, shown in the seller tables.
PLAN_NOTES = {
    "Magnific": "annual plans only: Magnific's monthly plans are not in our price catalog",
    "Krea": "the Krea plans in our price catalog (Basic, Pro and Max yearly, Pro monthly)",
}


def money(v):
    return float(v)


def num(v):
    v = float(v)
    return f"{int(v):,}" if v == int(v) else f"{v:,.2f}".rstrip("0").rstrip(".")


def usd(r, k):
    return money(r[k]["usd"])


def who(r, k, cm=None):
    """'fal', or 'Higgsfield Ultra 6K (monthly), 1st month on sale, then $250.00/mo' for a priced cell."""
    o, c = r["offer"], r[k]
    if o["kind"] == "payg":
        return o["seller"] + (" (estimated rate)" if o["approx"] else "")
    tail = ""
    if c.get("first") is not None:
        tail = ", 1st month on sale" + (f", then {cm(c['regular'])}/mo" if cm else "")
    elif c.get("annual"):
        tail = ", billed for the year" + (", sale price" if c.get("sale") else "")
    elif c.get("sale"):
        tail = ", sale price"
    if not c.get("annual") and (c.get("months") or 1) > 1:
        tail += f", {c['months']} months"
    if o["approx"]:
        tail += " (estimated credit rate)"
    return f"{o['seller']} {c['plan_label']}{tail}"


def cell_money(r, k, cm):
    """'~' only on pay-as-you-go rates the seller labels approximate; a plan bill is exact (who() flags an estimated credit rate)."""
    approx = r["offer"]["approx"] and r["offer"]["kind"] == "payg"
    return f"{'~' if approx else ''}{cm(r[k]['usd'])}"


def and_list(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def popular(rows, lines):
    """{line: (row at 1080p or None, row at 720p or None)} for the headline models, usual case."""
    return {ln: (pc.cheapest(rows, "usual", ["1080p"], ln), pc.cheapest(rows, "usual", ["720p", "768p"], ln))
            for ln in lines}


def range_at(rows, res=("1080p",), k="usual"):
    """(cheapest, dearest) of the per-model cheapest rows at res."""
    per = [pc.cheapest(rows, k, list(res), ln) for ln in pc.lines(rows)]
    per = [r for r in per if r]
    return min(per, key=lambda r: usd(r, k)), max(per, key=lambda r: usd(r, k))


def sale_takeaway(g):
    """The takeaway about Higgsfield sale prices, or "" when no Higgsfield deal is live."""
    ends = sorted({(d.get("end"), bool(d.get("end_is_estimate"))) for d in pc._live_hf_deals(g) if d.get("end")})
    if not ends:
        return ""
    end, est = ends[0]
    return (f"<li><b>Some Higgsfield prices here are sale prices.</b> Cells marked “sale price” or “1st month on sale” are due "
            f"to end {timefmt.day_label(end)}{' (estimated)' if est else ''}. After that those cells use regular prices, "
            "or another plan where a sale tier is no longer sold.</li>")


def sale_text(g, main_sale):
    bits = [main_sale] if main_sale else []
    ends = sorted({(d.get("end"), bool(d.get("end_is_estimate"))) for d in pc._live_hf_deals(g) if d.get("end")})
    if ends:
        end, est = ends[0]
        bits.append(f"Higgsfield's first-month prices, and its Ultra 6K and 9K sale prices, are due to end "
                    f"{timefmt.day_label(end)}{' (estimated)' if est else ''}; after that this page uses the regular prices.")
    return " ".join(bits)


class Ctx:
    """The build helpers a page needs, plus its project and priced rows."""

    def __init__(self, g, project, rows, checked):
        self.g, self.P, self.rows, self.checked = g, project, rows, checked
        self.e, self.root, self.rate_money, self.cost_money = g["e"], g["root"], g["rate_money"], g["cost_money"]
        self.outbound = g["outbound"]
        self.ht = {s[0]: s for s in pc.SCENARIOS}
        self.gens = {k: project.generations(k) for k in pc.SCENARIO_KEYS}
        self.secs = {k: self.gens[k] * pc.CLIP_S for k in pc.SCENARIO_KEYS}

    def cm(self, v):
        return self.cost_money(money(v))

    def src(self, url, text="source"):
        href, rel = self.outbound(url)
        return f'<a href="{self.e(href)}" rel="{rel}" target="_blank">{self.e(text)}</a>'

    def details(self, text, url, label, when=None, prefix="Page lists"):
        return (f'<details class="src"><summary>source</summary><div class="math">'
                f'{self.e(prefix)}: {self.e(text)} {self.src(url, label)} · {self.e(when or self.checked)}</div></details>')

    def seller_link(self, o):
        if o["seller"].startswith("Higgsfield"):
            return self.g["plat_link"](o["seller"], o["url"])
        return self.src(o["url"], o["seller"]) if o["url"] else self.e(o["seller"])

    def W(self, r, k):
        return who(r, k, self.cm)

    def fig(self, r, k="usual"):
        return f"{cell_money(r, k, self.cm)} with {r['offer']['line']} on {self.W(r, k)}"

    # ------------------------------------------------------------------ scenario tables
    def scen_table(self, res_key, rs, rows=None, table_id=None):
        e, rows = self.e, rows if rows is not None else self.rows
        window = "a month" if self.P.window == 1 else f"{self.P.window} months"
        per_line = []
        for ln in pc.lines(rows):
            cells = {k: pc.cheapest(rows, k, rs, ln) for k in pc.SCENARIO_KEYS}
            if all(c is None for c in cells.values()):
                continue
            per_line.append((ln, cells))
        per_line.sort(key=lambda t: (t[1]["usual"] is None, usd(t[1]["usual"], "usual") if t[1]["usual"] else 0, t[0]))
        body = ""
        for ln, cells in per_line:
            tds = ""
            for k in pc.SCENARIO_KEYS:
                r = cells[k]
                if r is None:
                    tds += f'<td class="num">no seller that states a resolution can supply it within {window}</td>'
                    continue
                snd = ""
                if self.P.audio:
                    snd = "; with sound" if r["offer"].get("audio") else "; sound not stated"
                tds += f'<td class="num">{cell_money(r, k, self.cm)}<span class="assume">{e(self.W(r, k) + snd)}</span></td>'
            body += f"<tr><td>{e(ln)}</td>{tds}</tr>"
        shown = {t[0] for t in per_line}
        why = {}
        for r in rows:
            o = r["offer"]
            if o["line"] in shown:
                continue
            if o["res"] in rs and o["rank"] and not o["legacy"]:
                why[o["line"]] = f"plan credits cannot cover it within {window}"
            elif o["res"] in rs and o["legacy"]:
                why.setdefault(o["line"], "older version")
            elif o["res"] is None:
                why.setdefault(o["line"], "resolution not stated")
            elif o["res"] in rs and not o["rank"]:
                why.setdefault(o["line"], (o.get("note") or "not ranked").split(",")[0])
        absent = [ln for ln in pc.lines(rows) if ln not in shown and ln not in why]
        # Shown models with a cheaper price we cannot rank because the seller states no resolution.
        under = []
        for ln, cells in per_line:
            u = cells["usual"]
            if not u:
                continue
            cheaper = [r for r in rows if r["offer"]["line"] == ln and r["offer"]["res"] is None and r["usual"]
                       and r["usual"]["usd"] < u["usual"]["usd"]
                       and (not self.P.audio or r["offer"].get("audio") is not False)]
            if cheaper:
                c = min(cheaper, key=lambda r: r["usual"]["usd"])
                under.append(f"{ln}: {c['offer']['seller']} sells it for {cell_money(c, 'usual', self.cm)} in the usual case "
                             "without stating a resolution")
        notes = []
        if why:
            notes.append("Not ranked here: " + "; ".join(f"{ln} ({w})" for ln, w in sorted(why.items()))
                         + ". Their prices are in the per-model tables below.")
        if under:
            notes.append("Cheaper, but not ranked: " + "; ".join(under) + ".")
        if absent:
            notes.append(f"Not sold at {res_key} by any seller we track: {', '.join(absent)}.")
        miss = "".join(f'<p class="small">{e(n)}</p>' for n in notes)
        return (f'<div class="tblwrap"><table id="{table_id or "scenarios-" + res_key}"><thead><tr><th>Model</th>'
                + "".join(f"<th>{e(pc.SCENARIO_LABEL[k])}</th>" for k in pc.SCENARIO_KEYS)
                + f"</tr></thead><tbody>{body}</tbody></table></div>{miss}")

    # ------------------------------------------------------------------ assumptions
    def assume_rows(self, unit_s, sound_row, window_row, count_row="", hard_text=pc.HARD_SHOTS, easy_text=pc.EASY_SHOTS):
        """The rows every guide shows; the guide adds its own sound and plan-window rows."""
        e, P, ht = self.e, self.P, self.ht
        share = {Decimal("0.5"): "half"}.get(P.hard_share, f"{int(P.hard_share * 100)}% of each {P.unit}'s shots, rounded up")
        per = P.per_shots
        return (
            f"<tr><td>Finished length</td><td>{e(unit_s)}</td></tr>"
            + count_row
            + f"<tr><td>Footage generated</td><td>{pc.TRIM}× the finished length, because you trim every clip in the edit</td></tr>"
            f"<tr><td>Length of each generation</td><td>{pc.CLIP_S} seconds, raised to a seller's minimum or next allowed length where it states one</td></tr>"
            f"<tr><td>Shots</td><td>{P.shots} ({P.seconds} × {pc.TRIM} ÷ {pc.CLIP_S}, rounded up"
            + (f", for each of {P.count} {e(P.unit)}s: {per} each" if P.count > 1 else "") + ")</td></tr>"
            f"<tr><td>Hard shots</td><td>{P.hard} ({share}): {e(hard_text)}</td></tr>"
            f"<tr><td>Easy shots</td><td>{P.easy}: {e(easy_text)}</td></tr>"
            + "".join(f"<tr><td>{e(pc.SCENARIO_LABEL[k])}</td><td>{ht[k][2]} tries per hard shot, {ht[k][3]} per easy shot: "
                      f"{self.gens[k]} generations, {self.secs[k]:,} seconds billed (about {num(round(P.multiplier(k), 2))} tries per shot)</td></tr>"
                      for k in pc.SCENARIO_KEYS)
            + sound_row + window_row
        )

    # ------------------------------------------------------------------ per-model seller tables
    def detail_html(self):
        e, rows = self.e, self.rows
        within = "not within a month" if self.P.window == 1 else f"not within {self.P.window} months"
        by_line = {}
        for r in rows:
            by_line.setdefault(r["offer"]["line"], []).append(r)

        def first(ln):
            return pc.cheapest(rows, "usual", ["720p", "768p", "1080p"], ln)

        order = sorted(by_line, key=lambda ln: (first(ln) is None, usd(first(ln), "usual") if first(ln) else 0, ln))
        out = ""
        for ln in order:
            rs = sorted(by_line[ln], key=lambda r: (pc.RES_ORDER.get(r["offer"]["res"], 9), r["offer"]["res_label"],
                                                   usd(r, "usual") if r["usual"] else 9e9, r["offer"]["seller"]))
            trs = ""
            for r in rs:
                o = r["offer"]
                rate = (f"{'~' if o['approx'] else ''}{self.rate_money(money(o['rate']))}/s" if o["kind"] == "payg"
                        else f"{num(o['cps'])} credits/s on plans")
                notes = []
                if o.get("audio") is not None:
                    notes.append(f"sound {'on' if o['audio'] else 'off'}")
                if o["legacy"]:
                    notes.append("older version, not ranked")
                if o["res"] is None:
                    notes.append("resolution not stated, not ranked")
                if o.get("note") and (not o["rank"] and not o["legacy"] and o["res"] is not None or "sound:" in o["note"]):
                    notes.append(o["note"].strip("; "))
                if o["kind"] == "plan" and o.get("family") in PLAN_NOTES:
                    notes.append(PLAN_NOTES[o["family"]])
                note = f'<br><span class="small">{e("; ".join(notes))}</span>' if notes else ""
                cells = "".join(
                    (f'<td class="num">{cell_money(r, k, self.cm)}'
                     + (f'<span class="assume">{e(self.W(r, k))}</span>' if o["kind"] == "plan" else "") + "</td>")
                    if r[k] else f'<td class="num">{within}</td>' for k in ("usual", "best", "expensive"))
                quote = o.get("quote") or ""
                srcbit = self.details(quote, o["url"], o["seller"], o.get("checked") or self.checked) if quote and o["url"] else ""
                trs += (f"<tr><td>{self.seller_link(o)}{note}</td><td>{e(o['res_label'])}</td>{cells}"
                        f'<td class="num">{e(rate)}</td><td>{srcbit}</td></tr>')
            c = first(ln)
            summary = (f"{ln}: {len(rs)} price{'s' if len(rs) != 1 else ''}"
                       + (f", usual case from {cell_money(c, 'usual', self.cm)} ({c['offer']['res_label']})" if c else ""))
            out += (
                f'<details class="more"><summary>{e(summary)}</summary><div class="tblwrap"><table>'
                "<thead><tr><th>Seller</th><th>Res.</th><th>Usual</th><th>Best</th><th>Expensive</th><th>Price</th>"
                f"<th>Source</th></tr></thead><tbody>{trs}</tbody></table></div></details>"
            )
        return out

    # ------------------------------------------------------------------ ways to spend less
    def audio_savings(self, raw_offers, limit=4, prefer=None):
        """['Kling 3.0 on fal (1080p): $x with sound off, $y with it on', ...], usual case."""
        pairs = {}
        for o in raw_offers:
            if o["kind"] != "payg" or o.get("audio") is None or o["legacy"]:
                continue
            pairs.setdefault((o["line"], o["seller"], o["res_label"]), {})[o["audio"]] = o
        out, seen = [], set()
        for (ln, seller, res), d in sorted(pairs.items(), key=lambda kv: (
                kv[1].get(False, kv[1].get(True))["res"] != prefer if prefer else False,
                pc.RES_ORDER.get(kv[1].get(False, kv[1].get(True))["res"], 9), kv[0])):
            if True in d and False in d and d[False]["res"] is not None and (ln, seller) not in seen:
                on = pc.price(self.g, self.P, d[True], "usual")["usd"]
                off = pc.price(self.g, self.P, d[False], "usual")["usd"]
                if off < on:
                    seen.add((ln, seller))
                    out.append((ln, seller, res, d[False], d[True], off, on))
        return out[:limit] if limit else out

    def low_res_tests(self, raw_offers, headline, sound=(None, False), limit=4):
        """[(saving, line, seller, full, mixed)]: hard-shot tests at 480p, keepers at 1080p, usual case."""
        ht, P = self.ht, self.P
        by = {}
        for o in raw_offers:
            if o["kind"] == "payg" and o["rank"] and o["res"] in ("480p", "1080p") and o.get("audio") in sound:
                by.setdefault((o["line"], o["seller"]), {})[o["res"]] = o
        tests = ht["usual"][2] - 2
        best = {}
        for (ln, seller), d in by.items():
            if "480p" in d and "1080p" in d:
                lo_r, hi_r = d["480p"]["rate"], d["1080p"]["rate"]
                full = Decimal(self.gens["usual"] * pc.CLIP_S) * hi_r
                mixed = (Decimal(P.hard * tests * pc.CLIP_S) * lo_r
                         + Decimal((P.hard * 2 + P.easy * ht["usual"][3]) * pc.CLIP_S) * hi_r)
                if mixed < full and (ln not in best or mixed < best[ln][4]):
                    best[ln] = (full - mixed, ln, seller, full, mixed)
        return sorted(best.values(), key=lambda t: (t[1] not in headline, -t[0], t[1]))[:limit], tests

    def swap_saving(self, line="Seedance 2.5"):
        r = pc.cheapest(self.rows, "usual", ["1080p"], line, kind="payg")
        if not r:
            return None
        ht = self.ht
        per = (ht["usual"][2] - ht["usual"][3]) * pc.CLIP_S
        return r, per, Decimal(per) * r["offer"]["rate"]

    def breakeven(self, plan):
        """Annual vs monthly Higgsfield Ultra: (annual plan, monthly plan, annual bill, monthly price, breakeven, regular text)."""
        g = self.g
        ultra_a = pc.effective_plan(g, plan(g, "hf-ultra-annual"))
        ultra_m = pc.effective_plan(g, plan(g, "hf-ultra-monthly"))
        monthly = Decimal(str(ultra_m["usd_month"]))
        annual_bill = Decimal(str(ultra_a["usd_month"])) * 12
        be = math.ceil(annual_bill / monthly)
        reg = ((ultra_a.get("sale") or {}).get("regular") or {}).get("usd_month")
        be_reg = math.ceil(Decimal(str(reg)) * 12 / monthly) if reg else None
        return ultra_a, ultra_m, annual_bill, monthly, be, (Decimal(str(reg)) * 12 if reg else None), be_reg
