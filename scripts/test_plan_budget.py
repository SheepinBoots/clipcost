#!/usr/bin/env python3
"""Planner ranking: no guessed price, live deals, and the same result in JS and the MCP worker."""
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_budget as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-12-01"
NOW = "2026-12-01T18:00:00Z"
PRICES = os.path.join(ROOT, "data", "prices.json")
DEALS = os.path.join(ROOT, "data", "deals.json")


def main():
    errors = []
    db = json.load(open(PRICES, encoding="utf-8"))
    # Isolate from real Higgsfield records so the fixture deal is the only one attached.
    deals = [d for d in json.load(open(DEALS, encoding="utf-8"))["deals"] if str(d.get("vendor", "")).lower() != "higgsfield"]
    live = {
        "id": "fixture-live",
        "vendor": "fal",
        "type": "percent_off",
        "title": "Fixture fal deal",
        "models": ["kling-3-0"],
        "plans": [],
        "status": "live",
        "end": "2026-12-31",
        "ends_at": "2027-01-01T00:00:00Z",
        "link_url": "https://fal.ai/models/example",
        "source_url": "https://fal.ai/models/example",
    }
    past = dict(live, id="fixture-past", title="Past fal deal", end="2026-11-01", ends_at="2026-11-01T00:00:00Z")
    hf = {
        "id": "fixture-hf",
        "vendor": "Higgsfield",
        "type": "plan_sale",
        "title": "Higgsfield plan deal",
        "models": ["wan-3-0"],
        "plans": ["Ultra"],
        "status": "live",
        "end": "2026-12-31",
        "ends_at": "2026-12-20T00:00:00Z",
        "link_url": "https://higgsfield.ai/pricing",
        "source_url": "https://higgsfield.ai/pricing",
    }
    catalog_deals = deals + [live, past, hf]
    cases = [
        {"model": "grok-imagine", "resolution": "480p", "finished_minutes": 3, "tries": 3, "audio": "with", "input": "t2v"},
        {"model": "kling-3-0", "resolution": "1080p", "finished_minutes": 1, "tries": 3, "audio": "with"},
        {"model": "kling-3-0", "resolution": "not listed", "audio": "with", "finished_minutes": 3, "tries": 3},
        {"model": "wan-3-0", "resolution": "720p", "finished_minutes": 10, "tries": 2, "input": "i2v"},
        {"model": "veo-3-1", "resolution": "720p", "audio": "off", "finished_minutes": 3, "tries": 3},
        {"model": "runway-gen-4", "resolution": "not listed", "finished_minutes": 3, "tries": 3},
        {"model": "kling-3-0", "resolution": "1080p", "audio": "stereo"},
        {"model": "not-a-model", "resolution": "720p"},
        {"model": "wan-3-0", "resolution": "720p", "finished_minutes": -1},
        {"model": "wan-3-0", "resolution": "", "finished_minutes": 3},
    ]
    py = [P.comparable(P.plan(db["rows"], db["plans"], catalog_deals, db["models"], TODAY, case, now=NOW)) for case in cases]
    js = _run_node(db, catalog_deals, cases)
    ts = _run_ts(db, catalog_deals, cases)
    for label, other in (("js", js), ("mcp", ts)):
        if len(other) != len(py):
            errors.append(f"{label} returned {len(other)} results, expected {len(py)}")
            continue
        for i, (left, raw) in enumerate(zip(py, other)):
            right = P.comparable(raw)
            diff = _diff(left, right)
            if diff:
                errors.append(f"{label} case {i} {cases[i]}: {diff}")

    opened = P.default_model_query(db["rows"], db["plans"], deals, db["models"], TODAY, now=NOW)
    ranked = P.budget_candidates(db["rows"], db["plans"], deals, db["models"], TODAY, now=NOW)
    _check_default_rule(errors, db, deals, opened, ranked)
    js_pack = _run_node(db, deals, [], combos=list(db["models"]))
    ts_pack = _run_ts(db, deals, [], combos=list(db["models"]))
    js_combos = js_pack["combos"]
    ts_combos = ts_pack["combos"]
    for label, pack in (("js", js_pack), ("mcp", ts_pack)):
        got = pack.get("opening") or {}
        if not opened or got.get("model") != opened["model"] or got.get("resolution") != opened["resolution"] or got.get("audio") != opened["audio"] or got.get("input") != opened["input"] or got.get("priced_count") != opened["priced_count"]:
            errors.append(f"{label} opening default: {got}")
        elif opened.get("cheapest_total") is not None and abs(float(got.get("cheapest_total") or 0) - opened["cheapest_total"]) > 1e-6:
            errors.append(f"{label} opening cheapest total: {got.get('cheapest_total')} != {opened['cheapest_total']}")
    for slug in db["models"]:
        expect = P.best_combo(db["rows"], db["plans"], deals, db["models"], TODAY, slug, now=NOW)
        for label, got in (("js", js_combos), ("mcp", ts_combos)):
            if got.get(slug) != expect:
                errors.append(f"{label} best combo {slug}: {got.get(slug)} != {expect}")

    grok = py[0]
    if grok["tries_label"] != "3 tries per clip (your guess)":
        errors.append(f"tries label: {grok['tries_label']}")
    if "every credit you pay for is used" not in grok["usage_assumption"]:
        errors.append("usage assumption missing")
    messages = [row["message"] for row in grok["rows"] if not row["priced"]]
    if "No published price for 480p with audio, text-to-video" not in messages:
        errors.append(f"grok no-price sentence missing: {messages}")
    if any(row["priced"] and row["usd_per_second"] is None for row in grok["rows"]):
        errors.append("a priced row has no rate")
    if any(row["message"].startswith("No published price") and row["total_usd"] is not None for row in grok["rows"]):
        errors.append("a no-price row still has a total")

    kling = py[1]
    if "No published price for 1080p with audio" not in [row["message"] for row in kling["rows"]]:
        errors.append("1080p with audio no-price sentence missing")
    priced_audio = [row for row in kling["rows"] if row["priced"]]
    if any(row["audio"] != "with" for row in priced_audio):
        errors.append("a 1080p with-audio total used a row that does not state with audio")

    deal_rows = [row for row in py[2]["rows"] if row["deals"]]
    if len(deal_rows) != 1 or deal_rows[0]["deals"][0]["id"] != "fixture-live":
        errors.append(f"live deal was not attached to the priced fal row: {deal_rows}")
    elif deal_rows[0]["deals"][0]["ends_at"] != "2027-01-01T00:00:00Z":
        errors.append("live deal did not keep ends_at")
    if any(deal["id"] == "fixture-past" for row in py[2]["rows"] for deal in row["deals"]):
        errors.append("a deal past ends_at was attached")

    later = P.plan(db["rows"], db["plans"], [live], db["models"], TODAY, cases[2], now="2027-01-01T00:00:00Z")
    if any(row["deals"] for row in later["rows"]):
        errors.append("deal stayed after ends_at")

    wan = next(row for row in py[3]["rows"] if row["platform"] == "Higgsfield" and row["plan"] == "hf-ultra-annual")
    if wan["priced"] or wan["deals"]:
        errors.append(f"Higgsfield Ultra was priced or linked without an image-to-video price: {wan}")
    # A stated 720p text-to-video row on the same plan can carry the live Higgsfield deal.
    wan_t2v = P.plan(
        db["rows"], db["plans"], catalog_deals, db["models"], TODAY,
        {"model": "wan-3-0", "resolution": "720p", "finished_minutes": 1, "tries": 1},
        now=NOW,
    )
    hf_row = next(row for row in wan_t2v["rows"] if row["platform"] == "Higgsfield" and row["plan"] == "hf-ultra-annual")
    if not hf_row["priced"] or [d["id"] for d in hf_row["deals"]] != ["fixture-hf"]:
        errors.append(f"live Higgsfield deal missing on a priced row: {hf_row}")

    page = _html_for(hf_row, P)
    if 'data-ends-at="2026-12-20T00:00:00Z"' not in page:
        errors.append("deal link did not embed ends_at")
    if "fpr=rosana-6fd80f" not in page:
        errors.append("Higgsfield deal link dropped fpr=rosana-6fd80f")
    for href in re.findall(r'href="([^"]+)"', page):
        query = href.split("?", 1)[1] if "?" in href else ""
        params = [part.split("=", 1)[0] for part in query.split("&") if part]
        extra = [name for name in params if name not in ("fpr",)]
        if extra:
            errors.append(f"deal link added affiliate parameters: {href}")
    if re.search(r"\bsora\b", page, re.I):
        errors.append("planner html names Sora")

    _check_built_page(errors)
    if errors:
        raise SystemExit("plan budget:\n- " + "\n- ".join(errors))
    print(f"ok plan budget {len(cases)} shared cases")


def _check_default_rule(errors, db, deals, opened, ranked):
    """The page default is the top 1080p combo: most priced rows, then cheapest 3×3 total."""
    if not ranked or not opened:
        errors.append(f"default ranking empty: {opened}")
        return
    top = _independent_top(db, deals)
    if not top:
        errors.append("independent ranking found no priced 1080p combo")
        return
    for key in ("model", "resolution", "audio", "input", "priced_count"):
        if opened.get(key) != top.get(key):
            errors.append(f"default {key} {opened.get(key)!r} != ranking rule {top.get(key)!r}")
        if ranked[0].get(key) != top.get(key):
            errors.append(f"candidate list {key} {ranked[0].get(key)!r} != ranking rule {top.get(key)!r}")
    if abs(opened.get("cheapest_total", 0) - top["cheapest_total"]) > 1e-6:
        errors.append(f"default cheapest {opened.get('cheapest_total')} != {top['cheapest_total']}")
    previous = None
    for item in ranked:
        if not P.resolution_is_1080(item["resolution"]):
            errors.append(f"ranking included a resolution other than 1080p: {item['resolution']}")
        if item["priced_count"] < 1:
            errors.append(f"ranking included an unpriced combo: {item}")
        key = (-item["priced_count"], item["cheapest_total"])
        if previous is not None and key < previous:
            errors.append(f"ranking is not priced-count then cheapest: {item}")
            break
        previous = key
    result = P.plan(db["rows"], db["plans"], deals, db["models"], TODAY, {
        "model": top["model"],
        "resolution": top["resolution"],
        "audio": top["audio"],
        "input": top["input"],
        "finished_minutes": 3,
        "tries": 3,
    }, now=NOW)
    priced = [row for row in result["rows"] if row["priced"]]
    if len(priced) != top["priced_count"]:
        errors.append(f"winner priced count {len(priced)} != {top['priced_count']}")
    elif priced and abs(min(row["total_usd"] for row in priced) - top["cheapest_total"]) > 1e-6:
        errors.append("winner cheapest total does not match plan()")
    above = P.best_combo(db["rows"], db["plans"], deals, db["models"], TODAY, top["model"], now=NOW)
    if above and P.resolution_is_1080(above["resolution"]) and above["priced_count"] > top["priced_count"]:
        errors.append(f"a 1080p combo outranks the default: {above}")


def _independent_top(db, deals):
    """Recompute the ranking rule without budget_candidates."""
    audio_order = {None: 0, "without": 1, "with": 2}
    input_order = {None: 0, "i2v": 1, "t2v": 2}
    best = None
    best_key = None
    for slug in db["models"]:
        options = P.controls_for(db["rows"], slug, TODAY)
        resolutions = [item for item in options["resolution"] if P.resolution_is_1080(item)]
        for resolution in resolutions:
            for audio in [None] + options["audio"]:
                for mode in [None] + options["input"]:
                    result = P.plan(db["rows"], db["plans"], deals, db["models"], TODAY, {
                        "model": slug,
                        "resolution": resolution,
                        "audio": audio,
                        "input": mode,
                        "finished_minutes": 3,
                        "tries": 3,
                    }, now=NOW)
                    priced = [row for row in result.get("rows", []) if row.get("priced")]
                    if not priced:
                        continue
                    cheapest = min(row["total_usd"] for row in priced)
                    key = (
                        -len(priced),
                        cheapest,
                        slug,
                        P._rank_resolution(resolution) or 0,
                        audio_order.get(audio, 9),
                        input_order.get(mode, 9),
                    )
                    if best_key is None or key < best_key:
                        best_key = key
                        best = {
                            "model": slug,
                            "resolution": resolution,
                            "audio": audio,
                            "input": mode,
                            "priced_count": len(priced),
                            "cheapest_total": cheapest,
                        }
    return best


def _html_for(row, module):
    result = {
        "rows": [{
            "priced": True,
            "platform": "Higgsfield",
            "plan": "hf-ultra-annual",
            "tier": "Ultra (annual)",
            "resolution": "720p",
            "audio": "not stated",
            "audio_label": "not stated",
            "variant": "Wan 3.0",
            "total_usd": row["total_usd"],
            "source_url": "https://higgsfield.ai/pricing",
            "checked": "2026-12-01",
            "assumption": "From credit plan. Assumes every credit you pay for is used.",
            "message": "",
            "deals": row["deals"],
        }],
    }

    def outbound(url):
        if "higgsfield.ai" in (url or ""):
            base = url.split("?")[0]
            return base + "?fpr=rosana-6fd80f", "sponsored nofollow noopener"
        return url, "nofollow noopener"

    return module.result_html(result, html.escape, lambda platform, url: platform, outbound, lambda n: f"${n:.2f}")


def _diff(left, right):
    if left.get("ok") != right.get("ok") or left.get("message") != right.get("message"):
        return f"head {left.get('message')!r} != {right.get('message')!r}"
    if not left.get("ok"):
        return ""
    if len(left["rows"]) != len(right["rows"]):
        return f"row count {len(left['rows'])} != {len(right['rows'])}"
    for a, b in zip(left["rows"], right["rows"]):
        for key in ("priced", "platform", "plan", "tier", "resolution", "audio", "message", "row_id", "assumption"):
            if a[key] != b[key]:
                return f"{a['platform']} {a['plan']} {key} {a[key]!r} != {b[key]!r}"
        if a["priced"] and abs(a["total_usd"] - b["total_usd"]) > 1e-6:
            return f"{a['platform']} total {a['total_usd']} != {b['total_usd']}"
        if [d["id"] for d in a["deals"]] != [d["id"] for d in b["deals"]]:
            return f"{a['platform']} deals {[d['id'] for d in a['deals']]} != {[d['id'] for d in b['deals']]}"
        if a["deals"] and a["deals"][0].get("ends_at") != b["deals"][0].get("ends_at"):
            return "ends_at mismatch"
    return ""


def _payload(db, deals, cases):
    return {
        "rows": db["rows"],
        "plans": {key: {"plan": value.get("plan") or ""} for key, value in db["plans"].items()},
        "models": {key: {"name": value.get("name")} for key, value in db["models"].items()},
        "deals": deals,
        "today": TODAY,
        "now": NOW,
        "cases": cases,
    }


def _run_node(db, deals, cases, combos=None):
    payload = _payload(db, deals, cases)
    if combos is not None:
        payload["combos"] = combos
    proc = subprocess.run(
        ["node", os.path.join(ROOT, "scripts", "plan_budget_cli.mjs")],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise SystemExit(proc.stderr or "plan_budget.mjs failed")
    data = json.loads(proc.stdout)
    return data if combos is not None else data["results"] if isinstance(data, dict) else data


def _run_ts(db, deals, cases, combos=None):
    payload = _payload(db, deals, cases)
    if combos is not None:
        payload["combos"] = combos
    proc = subprocess.run(
        ["npx", "tsx", "src/plan-budget-cli.ts"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
        cwd=os.path.join(ROOT, "mcp-server"),
    )
    if proc.returncode != 0:
        raise SystemExit(proc.stderr or proc.stdout or "plan-budget-cli failed")
    data = json.loads(proc.stdout)
    return data if combos is not None else data["results"] if isinstance(data, dict) else data


def _check_built_page(errors):
    page = os.path.join(ROOT, "dist", "guides", "ai-video-project-budget", "index.html")
    if not os.path.isfile(page):
        return
    raw = open(page, encoding="utf-8").read()
    db = json.load(open(PRICES, encoding="utf-8"))
    deals = json.load(open(DEALS, encoding="utf-8"))["deals"]
    opened = P.default_model_query(db["rows"], db["plans"], deals, db["models"], TODAY, now=NOW)
    name = db["models"][opened["model"]]["name"]
    for needle in (
        "3 tries per clip (your guess)",
        "Subscription dollars per second assume every credit you pay for is used.",
        "No published price for ",
        name,
        f'The list opens on {name}, {opened["resolution"]}',
        f'value="{opened["resolution"]}" selected',
        f'value="{opened["model"]}" selected',
        'id="planResult"',
        'id="budget"',
        "1-minute explainer video",
        "Tracked rates for this model",
        "fpr=rosana-6fd80f",
    ):
        if needle not in raw:
            errors.append(f"built budget page missing {needle}")
    if opened.get("input") is None and "Input is not selected." not in raw:
        errors.append("built budget page does not say input is not selected")
    if opened.get("audio") is None and 'value="without" selected' in raw:
        errors.append("built budget page selected audio off for an unstated-audio default")
    if raw.count('class="plan-total"') < opened["priced_count"]:
        errors.append(f"default result shows fewer priced rows than {opened['priced_count']}")
    if re.search(r"\bsora\b", raw, re.I):
        errors.append("budget page names Sora")
    if 'content="noindex' in raw:
        errors.append("budget page is not indexable")
    main = raw.split("<main", 1)[-1].split("</main>", 1)[0]
    visible = html.unescape(re.sub(r"<script\b[^>]*>.*?</script>", "", main, flags=re.S))
    visible = re.sub(r"<[^>]+>", "", visible)
    visible = re.sub(r"\s+", " ", visible)
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
        data = json.loads(block)
        nodes = data if isinstance(data, list) else [data]
        for node in nodes:
            if node.get("@type") == "FAQPage":
                for q in node["mainEntity"]:
                    if q["name"] not in visible:
                        errors.append(f"FAQ question not visible: {q['name']}")
                    answer = re.sub(r"\s+", " ", q["acceptedAnswer"]["text"])
                    if answer not in visible:
                        errors.append("FAQ answer not visible: " + answer[:80])
            if node.get("@type") == "WebPage":
                if node.get("name") not in visible:
                    errors.append(f"WebPage name not visible: {node.get('name')}")
                desc_node = node.get("description") or ""
                meta_desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
                if desc_node and desc_node != meta_desc:
                    errors.append("WebPage description does not restate the meta description")
                if desc_node and desc_node not in visible:
                    # The description is the page's own data sentences plus the ranking sentence
                    # added by PR #143. Each sentence must appear verbatim in the visible text,
                    # and the ranking sentence must be the visible intro's wording, exactly.
                    sentences = [x.strip() for x in re.split(r"(?<=\.)\s+", desc_node) if x.strip()]
                    missing = [x for x in sentences if x not in visible]
                    if not sentences or missing:
                        errors.append("WebPage description not visible" + (": " + missing[0][:80] if missing else ""))
                lead_m = re.search(r'<p class="lead">(.*?)</p>', main, re.S)
                lead = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", lead_m.group(1)))) if lead_m else ""
                ranking = [x.strip() for x in re.split(r"(?<=\.)\s+", desc_node) if "ranks" in x]
                if len(ranking) != 1 or not lead or ranking[0] not in lead:
                    errors.append("description ranking sentence is not the visible intro wording")
                for tag in (r'<meta property="og:description" content="(.*?)"', r'<meta name="twitter:description" content="(.*?)"'):
                    m = re.search(tag, raw)
                    if not m or html.unescape(m.group(1)) != meta_desc:
                        errors.append("og/twitter description differs from the meta description")
                if len(meta_desc) > 160:
                    errors.append(f"meta description is {len(meta_desc)} characters")
    home = os.path.join(ROOT, "dist", "index.html")
    calc = os.path.join(ROOT, "dist", "calculator", "index.html")
    mcp = os.path.join(ROOT, "dist", "mcp", "index.html")
    if os.path.isfile(home) and 'Plan my video: what will it cost?' not in open(home, encoding="utf-8").read():
        errors.append("home page is missing the planner link")
    if os.path.isfile(calc) and 'Plan my video: what will it cost?' not in open(calc, encoding="utf-8").read():
        errors.append("calculator page is missing the planner link")
    if os.path.isfile(mcp) and "<code>plan_video_budget</code>" not in open(mcp, encoding="utf-8").read():
        errors.append("mcp page is missing plan_video_budget")


if __name__ == "__main__":
    main()
