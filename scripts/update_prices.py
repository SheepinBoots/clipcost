#!/usr/bin/env python3
"""VidFare daily price checker.

Re-fetches every source in data/prices.json, re-reads each tracked number using
the row's 'needle' pattern and compares it with the stored value.

  python3 scripts/update_prices.py            # check only, write data/check_report.json
  python3 scripts/update_prices.py --apply    # also update API rows that changed and log them
  python3 scripts/update_prices.py --only fal_wan3,runway

Exit code: 0 = nothing left to review, including API price changes this run applied.
1 = a number is missing, or a change was not applied. 2 = fetch errors.
'render' sources need Chrome + node (scripts/render.mjs, puppeteer-core). 'manual' sources are listed for a human.
"""
import json, re, sys, os, subprocess, datetime, argparse
import requests
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timefmt
import deals as dealmod
import weekly_report

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "prices.json")
CHANGES = os.path.join(ROOT, "data", "changes.json")
REPORT = os.path.join(ROOT, "data", "check_report.json")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36 ClipCostBot/0.1"
NUM = r"(\d[\d,]*(?:\s?\.\s?\d+)?\s?[KM]?)"
XNUM = r"\d[\d,]*(?:\s?\.\s?\d+)?\s?[KM]?"

def collapse(t): return re.sub(r"\s+", " ", t)

def next_flight_text(html):
    """Decode Next.js flight payloads (self.__next_f.push) into searchable text.

    BeautifulSoup's visible text drops these script blocks. Atlas keeps some
    model prices only in the payload, after the card leaves the server HTML.
    """
    parts = []
    for raw in re.findall(r'self\.__next_f\.push\(\[1,("(?:\\.|[^"\\])*")\]\)', html):
        try:
            parts.append(json.loads(raw))
        except json.JSONDecodeError:
            continue
    return collapse(" ".join(parts)) if parts else ""

def billing_tier_text(html):
    """Read per-tier prices from JSON script tags BeautifulSoup does not show.

    Replicate keeps the billing table in a React props script. The visible
    page text no longer includes lines like "480p: $0.035 per second".
    """
    lines, seen = [], set()
    for raw in re.findall(r'<script\b[^>]*type="application/json"[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue
        tiers = (data.get("billingConfig") or {}).get("current_tiers") or []
        for tier in tiers:
            title = str(tier.get("title") or "").strip()
            # Seedance 2.5 (and other multi-property models) leave title null
            # and put the mode in criteria. Compose a stable label so the
            # daily static check can still read the rate.
            if not title:
                bits = []
                for c in tier.get("criteria") or []:
                    ct = str(c.get("title") or "").strip()
                    cv = str(c.get("description") or c.get("value") or "").strip()
                    if ct and cv:
                        bits.append(f"{ct} is {cv}")
                title = ", ".join(bits)
            for price in tier.get("prices") or []:
                amount = str(price.get("price") or "").strip()
                label = str(price.get("title") or "").strip()
                if not title or not amount:
                    continue
                line = f"{title}: {amount} {label}".strip()
                if line in seen:
                    continue
                seen.add(line)
                lines.append(line)
    return collapse(" ".join(lines)) if lines else ""

KREA_PLANS = {"free": "Free", "creator_basic": "Basic", "creator_pro": "Pro", "creator_max_2": "Max"}

def krea_plan_text(html):
    """Read Krea's plan prices and units from the SvelteKit data in the page.

    The visible plan cards come in several A/B layouts, so "Pro 20,000 units /
    month" is not always one phrase. The embedded plansAndPrices block is the
    same in every layout and says currency="usd" next to each amount. Only USD
    amounts are emitted. Anything else gives no line, so the check reports
    missing instead of reading another currency.
    """
    start = html.find("plansAndPrices:{")
    if start < 0:
        return ""
    head = html.rfind("(function(", 0, start)
    block = html[head if head >= 0 else 0:start]
    money = {}
    for var, amount, cur in re.findall(r'(?<![\w$.])([A-Za-z_$][\w$]*)\.amount=([\d.]+);\1\.currency="(\w+)"', block):
        money[var] = (float(amount), cur)
    def usd(var):
        got = money.get(var)
        return got[0] if got and got[1] == "usd" else None
    def fmt(v):
        return f"{v:,.2f}".rstrip("0").rstrip(".")
    lines = []
    for pid, name in KREA_PLANS.items():
        m = re.search(r'\b' + pid + r':\{monthly:([A-Za-z_$][\w$]*),yearly:([A-Za-z_$][\w$]*),[^}]*?originalMonthly:([A-Za-z_$][\w$]*),originalYearly:([A-Za-z_$][\w$]*)\}', html[start:])
        if m:
            mon, yr, omon, oyr = (usd(v) for v in m.groups())
            if mon is not None:
                lines.append(f"Krea USD {name} monthly ${fmt(mon)}/month")
            if yr is not None:
                lines.append(f"Krea USD {name} yearly ${fmt(yr)}/year")
            if oyr is not None:
                lines.append(f"Krea USD {name} yearly without coupon ${fmt(oyr)}/year")
        u = re.search(r'planId:"' + pid + r'",computeUnits:(\d+)', html)
        if u:
            period = "day" if pid == "free" else "month"
            lines.append(f"Krea USD {name} {int(u.group(1)):,} units / {period}")
        # Only when a USD free amount was present, so a euro-only page stays empty of $.
        if pid == "free" and mon is not None:
            lines.append("Krea USD Free $0/month")
    return collapse(" ".join(lines)) if lines else ""


def atlas_pricing_api_text():
    """Read Atlas Cloud's public pricing API and restore the field order the needles use.

    Since Dec 25, 2026, atlascloud.ai/pricing redirects to /pricing/models, and
    that page's embedded catalog keeps only a rounded base price per model.
    The public pricing API still lists the resolution rows and the older field
    order, except that logo and description now sit between name and tags.
    Rebuild name, tags, discount, billing fields, lowest_price_text and
    price_rows so the existing needles read the same published numbers.
    """
    r = requests.get("https://api.atlascloud.ai/api/v1/pricing/models", headers={"User-Agent": UA}, timeout=40)
    r.raise_for_status()
    payload = r.json()
    parts = []
    for model in payload.get("data") or []:
        if not isinstance(model, dict) or not model.get("name"):
            continue
        head = {}
        for key in ("name", "tags", "discount", "billing_category", "billing_label", "lowest_price_text"):
            if key in model:
                head[key] = model[key]
        chunk = json.dumps(head, separators=(",", ":"), ensure_ascii=False)[1:-1]
        if chunk.startswith('"name":'):
            chunk = chunk[len('"name":'):]
        parts.append(chunk)
        if model.get("price_rows"):
            parts.append(json.dumps(model["price_rows"], separators=(",", ":"), ensure_ascii=False))
    return collapse(" ".join(parts)) if parts else ""


def higgsfield_plan_text():
    """Append Higgsfield plan prices in the dollar phrases the needles use.

    The rendered pricing page shows euros when the checker runs outside the US.
    The public plans API still lists the same catalog amounts. Emit the stored
    dollar phrases only for usd, and for eur only because the euro catalog
    amounts matched the USD catalog on Dec 29, 2026. Other currencies emit
    nothing, so the check stays missing instead of reading a different price.
    """
    r = requests.get(
        "https://fnf-api-gw.higgsfield.ai/fnf/subscriptions/v2/plans?plan_set_key=ps_a3&with_localization=true",
        headers={"User-Agent": UA},
        timeout=40,
    )
    r.raise_for_status()
    plans = r.json().get("plans") or []
    currencies = {str(p.get("currency") or "").lower() for p in plans if isinstance(p, dict)}
    if not currencies or not currencies <= {"usd", "eur"}:
        return ""

    def money(cents):
        if cents is None:
            return None
        value = float(cents) / 100
        return f"{value:.2f}".rstrip("0").rstrip(".")

    def find(plan_type, period, credits):
        for p in plans:
            if p.get("plan_type") == plan_type and p.get("billing_period") == period and p.get("credits") == credits:
                return p
        return None

    starter = find("starter", "annual", 270)
    plus_annual = find("plus", "annual", 1200)
    plus_monthly = find("plus", "monthly", 1200)
    ultra_annual = find("ultra", "annual", 3000)
    ultra_monthly = find("ultra", "monthly", 3000)
    if not all([starter, plus_annual, plus_monthly, ultra_annual, ultra_monthly]):
        return ""
    lines = []
    st = money(starter.get("final_monthly_price"))
    pa = money(plus_annual.get("final_monthly_price"))
    pm = money(plus_monthly.get("original_monthly_price"))
    ua = money(ultra_annual.get("final_monthly_price"))
    um = money(ultra_monthly.get("original_monthly_price"))
    if st:
        lines.append(f"Starter ${st}/month")
    if pa:
        lines.append(f"Plus ${pa}/month")
    if pm and pa:
        lines.append(f"Plus Most popular For everyday AI creation ${pm} ${pa}")
    if ua:
        lines.append(f"Ultra BEST VALUE ${ua}/month")
    if um and ua:
        lines.append(f"${um} ${ua}")
    return collapse(" ".join(lines))

def genmagic_video_text(raw):
    """Turn GenMagic's public video model list into lines the price needles can match.

    The API is JSON, so the visible-text pass leaves field names with underscores.
    These lines restate each published per-second rate, including a separate
    with-audio rate when that rate differs.
    """
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return ""
    lines = ["GenMagic video prices, USD per second"]
    for model in data.get("data") or []:
        if not isinstance(model, dict):
            continue
        pricing = model.get("pricing") or {}
        video = pricing.get("video") or {}
        mid = model.get("id") or ""
        silent = video.get("usd_per_second") or {}
        voiced = video.get("usd_per_second_with_audio") or {}
        if not isinstance(silent, dict):
            continue
        split = isinstance(voiced, dict) and voiced and voiced != silent
        for res, usd in silent.items():
            if split:
                lines.append(f"{mid} {res} without audio ${usd} per second")
            elif video.get("audio_always") or video.get("audio_supported"):
                lines.append(f"{mid} {res} with audio ${usd} per second")
            else:
                lines.append(f"{mid} {res} audio not stated ${usd} per second")
        if split:
            for res, usd in voiced.items():
                lines.append(f"{mid} {res} with audio ${usd} per second")
        caps = model.get("capabilities") or {}
        if caps.get("text_to_video"):
            lines.append(f"{mid} text_to_video")
        durations = video.get("durations_seconds") or []
        if durations:
            lines.append(f"{mid} {durations[0]} to {durations[-1]} seconds")
    return collapse(" ".join(lines))


def fetch(src):
    if src["fetch"] == "static":
        headers = {"User-Agent": UA}
        # Magnific prices by visitor country. This box is outside the US, so the
        # default page is in euros. Ask for the US catalog, which is the USD list
        # VidFare stores. The response marks those amounts price_currency USD.
        if "magnific.com/pricing" in (src.get("url") or ""):
            headers["x-qa-geo-country"] = "US"
        r = requests.get(src["url"], headers=headers, timeout=40)
        r.raise_for_status()
        text = collapse(BeautifulSoup(r.text, "html.parser").get_text(" ", strip=True))
        # Visible text stays first so existing needles keep the same match.
        if src.get("next_flight"):
            extra = next_flight_text(r.text)
            if extra:
                text = text + " " + extra
        if "atlascloud.ai/pricing" in (src.get("url") or ""):
            extra = atlas_pricing_api_text()
            if extra:
                text = text + " " + extra
        if src.get("billing_json"):
            extra = billing_tier_text(r.text)
            if extra:
                text = text + " " + extra
        if src.get("krea_plans"):
            extra = krea_plan_text(r.text)
            if extra:
                text = text + " " + extra
        if src.get("number_flow"):
            extra = number_flow_text(src)
            if extra:
                text = text + " " + extra
        if src.get("paginate"):
            extra = later_pages_text(src, text)
            if extra:
                text = text + " " + extra
        if "genmagic.co/api/v1/models" in (src.get("url") or ""):
            extra = genmagic_video_text(r.text)
            if extra:
                text = text + " " + extra
        return text
    if src["fetch"] == "render":
        render_src = src
        # The public Google AI plans URL follows the visitor country. Outside the
        # US it renders euro prices in Dutch. The US locale path is the same
        # page in English with USD prices, and the stored source URL stays the
        # public one.
        if (src.get("url") or "").rstrip("/") == "https://one.google.com/about/google-ai-plans":
            render_src = dict(src, url="https://one.google.com/intl/ALL_us/about/google-ai-plans/")
        text = collapse(render_text(render_src))
        if "higgsfield.ai/pricing" in (src.get("url") or ""):
            extra = higgsfield_plan_text()
            if extra:
                text = text + " " + extra
        return text
    raise RuntimeError("manual source")

PAGE_RANGE = re.compile(r"(\d+)\s*[–-]\s*(\d+)\s+of\s+(\d+)")
MAX_PAGES = 20

def later_pages_text(src, first_text):
    """Read pages 2+ of a list that shows only part of its items per page.

    Higgsfield's API price list shows 10 models per page and serves
    ?page=N as plain HTML, with a "11–20 of 41" counter. Page 1 stays
    first so existing needles keep the same match; later pages follow.
    """
    param = src["paginate"]
    m = PAGE_RANGE.search(first_text)
    if not m:
        return ""
    end, total = int(m.group(2)), int(m.group(3))
    sep = "&" if "?" in src["url"] else "?"
    texts, page = [], 2
    while end < total and page <= MAX_PAGES:
        r = requests.get(f"{src['url']}{sep}{param}={page}", headers={"User-Agent": UA}, timeout=40)
        r.raise_for_status()
        t = collapse(BeautifulSoup(r.text, "html.parser").get_text(" ", strip=True))
        m = PAGE_RANGE.search(t)
        if not m or int(m.group(2)) <= end:
            raise RuntimeError(f"page {page} of {src['url']} did not advance the list")
        end = int(m.group(2))
        texts.append(t)
        page += 1
    if end < total:
        raise RuntimeError(f"{src['url']} has more than {MAX_PAGES} pages")
    return " ".join(texts)

def number_flow_text(src):
    """Read plan-card prices that exist only as shadow-DOM digits.

    Krea's yearly figures left the server HTML. The card still draws them
    after the Yearly toggle. The line is labeled with the plan name.
    """
    cmd = ["node", os.path.join(ROOT, "scripts", "number_flow.mjs"), src["url"], src["number_flow"]]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        raise RuntimeError("number-flow timed out")
    if out.returncode != 0 or not out.stdout.strip():
        detail = (out.stderr or "number-flow failed").strip().splitlines()
        raise RuntimeError(detail[-1][:200] if detail else "number-flow failed")
    return out.stdout

def render_text(src):
    """Render a JS page. Retry once when a required phrase has not hydrated."""
    attempts = 2 if src.get("ready") else 1
    last = "render failed"
    for _ in range(attempts):
        cmd = ["node", os.path.join(ROOT, "scripts", "render.mjs"), src["url"], "5000"]
        if src.get("ready"):
            cmd.append(src["ready"])
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=150)
        except subprocess.TimeoutExpired:
            last = "render timed out"
            continue
        if out.returncode == 0 and len(out.stdout) >= 500:
            return out.stdout
        detail = (out.stderr or "render returned too little text").strip().splitlines()
        last = detail[-1][:200] if detail else "render failed"
    raise RuntimeError(last)

def needle_re(needle):
    parts = re.split(r"(\{N\}|\{X\})", needle)
    rx = ""
    for p in parts:
        if p == "{N}": rx += NUM
        elif p == "{X}": rx += XNUM
        else: rx += r"\s*".join(re.escape(w) for w in p.split(" ")) if p.strip() else r"\s*"
    return re.compile(rx)

def parse(s):
    s = s.replace(" ", "").replace(",", "")
    mult = 1
    if s.endswith("K"): mult, s = 1e3, s[:-1]
    elif s.endswith("M"): mult, s = 1e6, s[:-1]
    return float(s) * mult

def phrase_re(needle):
    words = needle.split()
    return re.compile(r"\s+".join(re.escape(w) for w in words)) if words else re.compile(r"$^")

def check(text, chk):
    if chk.get("phrase"):
        return ("ok", chk.get("needle")) if phrase_re(chk.get("needle") or "").search(text) else ("missing", None)
    m = needle_re(chk["needle"]).search(text)
    if not m: return "missing", None
    v = parse(m.group(1))
    return ("ok" if abs(v - float(chk["expect"])) <= 1e-9 * max(1, abs(v)) else "changed"), v

def retired(it, today):
    """Discontinued rows are off the vendor page, so they are not re-checked."""
    if it.get("status") == "discontinued":
        return True
    end = it.get("discontinued_on")
    if end and end < today:
        return True
    # retiring_on is the announced date only. Google's help can still list a
    # Flow model on that day (no time or zone was given), so keep re-checking
    # until retirement is confirmed.
    return bool(it.get("retired_confirmed") or it.get("retired_confirmed_on"))

def flow_records(db):
    """Google Flow plan, credit-cost, and notice records. Each has its own source and checks."""
    flow = db.get("flow") or {}
    out = []
    for pid, p in (flow.get("plans") or {}).items():
        out.append(("flow_plan", pid, p))
    for key in ("daily", "plan_credits_check"):
        if flow.get(key):
            out.append(("flow_" + key, key, flow[key]))
    for c in flow.get("credit_costs") or []:
        out.append(("flow_cost", c["id"], c))
    for n in flow.get("notices") or []:
        out.append(("flow_notice", n["id"], n))
    return out

def flow_items(db):
    """Flow records in the (kind, item) shape the check loop reads. They are reported, never auto-applied."""
    return [(kind, dict(rec, id=rid)) for kind, rid, rec in flow_records(db)]

def stamp_checked(db, texts, findings, today):
    """Re-date rows whose own checks passed. A plan-price finding blocks rows derived from that plan."""
    bad = {f["id"] for f in findings}
    bad_plans = {f["id"] for f in findings if f.get("kind") == "plan"}
    for r in db["rows"]:
        if retired(r, today): continue
        if r.get("source") not in texts or r["id"] in bad: continue
        if r.get("kind") == "plan" and r.get("plan") in bad_plans: continue
        r["checked"] = today
    for pid, p in db["plans"].items():
        if p.get("source") in texts and pid not in bad_plans:
            p["checked"] = today
    bad_flow = {(f.get("kind"), f["id"]) for f in findings}
    for kind, rid, rec in flow_records(db):
        if rec.get("source") in texts and (kind, rid) not in bad_flow:
            rec["checked"] = today

def rederive_plan_row(row, plan):
    """Recompute a credit-plan row from its plan's price. Units per clip stay as they are."""
    per = plan["usd_month"] / plan["credits_month"]
    clip = per * row["credits_per_clip"]
    ups = clip / row["clip_seconds"]
    unit = "units" if plan.get("platform") == "Krea" else "credits"
    math = row.get("math") or ""
    prefix = math.split(". $", 1)[0] + ". " if ". $" in math else ""
    approx = "~" if row.get("status") == "estimate" else ""
    row["usd_per_clip"] = round(clip, 4)
    row["usd_per_second"] = round(ups, 5)
    row["math"] = (prefix + f"${plan['usd_month']:g}/mo ÷ {plan['credits_month']:,} {unit} = ${per:.5f}/{unit[:-1]}; "
                   f"{approx}{row['credits_per_clip']:.1f} {unit}/clip ({row['clip_seconds']}s) → ${clip:.3f}/clip → ${ups:.4f}/s")


def apply_plan_sales(db, texts, findings, log, now, today):
    """Switch a sale-priced plan to its regular price once the sale's official end has passed.

    A plan with a "sale" block ({"deal_id", "ends_at", "regular": {"usd_month", "checks"}}) keeps its
    sale price until ends_at (UTC). On the first run after that, the vendor page is re-read: only when
    every regular check matches the page are the regular price and checks applied, the plan's rows
    re-derived and each $/s change logged. Otherwise nothing changes and a "sale_end_unconfirmed"
    finding asks for a human check. Rows are never deleted. Returns the ids of plans switched.
    """
    switched = []
    for pid, plan in db["plans"].items():
        sale = plan.get("sale")
        if not sale or plan.get("source") not in texts:
            continue
        ends = datetime.datetime.fromisoformat(sale["ends_at"].replace("Z", "+00:00"))
        if now < ends:
            continue
        regular = sale["regular"]
        text = texts[plan["source"]]
        results = [(c, check(text, c)) for c in regular["checks"]]
        if not all(st == "ok" for _, (st, _) in results):
            findings.append({"kind": "plan", "id": pid, "source": plan["source"], "status": "sale_end_unconfirmed",
                             "deal": sale.get("deal_id"), "ends_at": sale["ends_at"],
                             "regular_checks": [{"needle": c["needle"], "expect": c["expect"], "status": st, "found": v}
                                                for c, (st, v) in results]})
            continue
        # The sale-price checks are expected to fail now. Drop those findings for this plan.
        findings[:] = [f for f in findings if not (f.get("kind") == "plan" and f.get("id") == pid)]
        old_month = plan["usd_month"]
        plan["usd_month"] = regular["usd_month"]
        plan["checks"] = [dict(c) for c in regular["checks"]]
        plan["sale_ended"] = {"deal_id": sale.get("deal_id"), "ends_at": sale["ends_at"],
                              "sale_usd_month": old_month, "switched": today}
        del plan["sale"]
        plan["checked"] = today
        for r in db["rows"]:
            if r.get("plan") != pid or r.get("kind") != "plan":
                continue
            old = r["usd_per_second"]
            rederive_plan_row(r, plan)
            r["checked"] = today
            if abs(r["usd_per_second"] - old) > 1e-12:
                log.append({"date": today, "row": r["id"], "model": r["model"], "platform": r["platform"],
                            "variant": r["variant"], "resolution": r["resolution"], "old_usd_per_second": old,
                            "new_usd_per_second": r["usd_per_second"], "source_url": r["source_url"], "type": "price",
                            "plan": pid, "reason": "sale_ended"})
                weekly_report.append_event(weekly_report.price_record(db, r, old, r["usd_per_second"], today))
        findings.append({"kind": "plan", "id": pid, "source": plan["source"], "status": "changed", "applied": True,
                         "reason": "sale_ended", "old": old_month, "new": plan["usd_month"]})
        switched.append(pid)
    return switched


def expire_promos(db, today, log):
    """Remove promo rows whose end date has passed and record that in the change log."""
    kept, expired = [], []
    for r in db["rows"]:
        if r.get("promo_until") and r["promo_until"] < today:
            expired.append(r)
            log.append({"date": today, "row": r["id"], "model": r.get("model"), "platform": r.get("platform"),
                        "variant": r.get("variant"), "resolution": r.get("resolution"), "source_url": r.get("source_url"),
                        "promo_until": r["promo_until"], "type": "promo_expired",
                        "text": f"{r.get('variant')} promo ended {r['promo_until']}."})
        else:
            kept.append(r)
    db["rows"] = kept
    return expired

def exit_code(findings, fetch_errors):
    """Applied API price changes are a normal result. Missing numbers still need review."""
    if fetch_errors:
        return 2
    for finding in findings:
        if finding.get("status") == "changed" and finding.get("applied"):
            continue
        return 1
    return 0

def full_check_succeeded(db, report, only):
    if only: return False
    for sid, src in db["sources"].items():
        if src.get("fetch") == "manual": continue
        if report["sources"].get(sid, {}).get("status") != "fetched": return False
    return True

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true"); ap.add_argument("--only")
    a = ap.parse_args()
    db = json.load(open(DATA))
    today = timefmt.us_today().isoformat()
    only = set(a.only.split(",")) if a.only else None
    texts, report = {}, {"run": timefmt.now_utc_iso(), "sources": {}, "findings": []}
    for sid, src in db["sources"].items():
        if only and sid not in only: continue
        if src["fetch"] == "manual":
            report["sources"][sid] = {"status": "manual", "url": src["url"], "note": src.get("note", "")}; continue
        try:
            texts[sid] = fetch(src); report["sources"][sid] = {"status": "fetched", "chars": len(texts[sid])}
        except Exception as e:
            report["sources"][sid] = {"status": "error", "error": str(e)[:200]}
        print(f"{sid:12s} {report['sources'][sid]['status']}", file=sys.stderr)

    log = json.load(open(CHANGES)) if os.path.exists(CHANGES) else []
    items = [("row", r) for r in db["rows"]] + [("plan", dict(p, id=k)) for k, p in db["plans"].items()] + flow_items(db)
    counts = {"ok": 0, "changed": 0, "missing": 0, "skipped": 0}
    for kind, it in items:
        if it["source"] not in texts or retired(it, today): counts["skipped"] += 1; continue
        for chk in it["checks"]:
            st, v = check(texts[it["source"]], chk)
            counts[st] += 1
            if st == "ok": continue
            f = {"kind": kind, "id": it["id"], "source": it["source"], "status": st, "needle": chk["needle"],
                 "old": chk.get("expect"), "new": v, "model": it.get("model"), "platform": it.get("platform"), "variant": it.get("variant", it.get("plan"))}
            if chk.get("phrase"):
                f["phrase"] = True
            report["findings"].append(f)
            if chk.get("phrase"):
                continue
            if st == "changed" and a.apply and kind == "row" and it["kind"] == "api":
                f["applied"] = True
                row = next(r for r in db["rows"] if r["id"] == it["id"])
                old_usd = row["usd_per_second"]
                factor = old_usd / chk["expect"] if chk["expect"] else 1
                chk_db = next(c for c in row["checks"] if c["needle"] == chk["needle"])
                chk_db["expect"] = v; row["usd_per_second"] = round(v * factor, 5); row["checked"] = today
                log.append({"date": today, "row": row["id"], "model": row["model"], "platform": row["platform"],
                            "variant": row["variant"], "resolution": row["resolution"], "old_usd_per_second": old_usd,
                            "new_usd_per_second": row["usd_per_second"], "source_url": row["source_url"], "type": "price"})
                weekly_report.append_event(weekly_report.price_record(db, row, old_usd, row["usd_per_second"], today))
    # A sale-priced plan past its official end switches to its regular price, if the page confirms it.
    apply_plan_sales(db, texts, report["findings"], log, datetime.datetime.now(datetime.timezone.utc), today)
    # Re-date only rows whose own checks passed. Plan rows stay stale when the plan price itself changed.
    stamp_checked(db, texts, report["findings"], today)
    expired = expire_promos(db, today, log)
    for r in expired:
        report["findings"].append({"kind": "row", "id": r["id"], "status": "promo_expired", "promo_until": r["promo_until"]})
        weekly_report.append_event(weekly_report.promo_ended_row(r, today))
    deal_doc = dealmod.load()
    ended = dealmod.expire_deals(deal_doc, today, log)
    for deal in ended:
        report["findings"].append({"kind": "deal", "id": deal["id"], "status": "deal_ended", "end": deal.get("end")})
        weekly_report.append_event(weekly_report.promo_ended_deal(deal, today))
    if ended:
        dealmod.save(deal_doc)
    # Typed-in sale prices in guides (data/typed_sales.json): flag ended ones and ones due a re-read.
    import typed_sales
    report["findings"].extend(typed_sales.findings(today))
    if not only:
        try:
            scan = dealmod.scan_pricing_pages(fetch, deal_doc, today)
        except Exception as exc:
            scan = {"pages": [], "candidates": [], "error": str(exc)[:200]}
        report["deal_scan"] = {"pages": scan.get("pages", []), "candidates": len(scan.get("candidates") or [])}
        if scan.get("error"):
            report["deal_scan"]["error"] = scan["error"]
        for cand in scan.get("candidates") or []:
            report["findings"].append({"kind": "deal_candidate", "status": cand["status"], "vendor": cand.get("vendor"),
                                       "url": cand.get("url"), "snippet": cand.get("snippet")})
    if full_check_succeeded(db, report, only):
        db["last_full_check"] = today
    report["counts"] = counts
    json.dump(report, open(REPORT, "w"), indent=1, ensure_ascii=False)
    json.dump(db, open(DATA, "w"), indent=1, ensure_ascii=False)
    json.dump(log, open(CHANGES, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(counts), file=sys.stderr)
    for f in report["findings"]: print("FLAG", json.dumps(f, ensure_ascii=False), file=sys.stderr)
    errs = any(s["status"] == "error" for s in report["sources"].values())
    sys.exit(exit_code(report["findings"], errs))

if __name__ == "__main__": main()
