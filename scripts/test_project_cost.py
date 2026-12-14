#!/usr/bin/env python3
"""project_cost: the project model, least-you-pay rules, and the age of typed price sources.

Needs no site build.
"""
import datetime
import os
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_cost as pc


def main():
    errors = []
    p = pc.Project("t", "test", 60, "0.6", True, 1, "episode")
    # 60 s x 1.3 / 5 = 15.6 -> 16 shots; 60% hard -> 10 hard, 6 easy.
    if (p.shots, p.hard, p.easy) != (16, 10, 6):
        errors.append(f"shots {(p.shots, p.hard, p.easy)}")
    if [p.generations(k) for k in pc.SCENARIO_KEYS] != [10 * 3 + 6, 10 * 5 + 12, 10 * 8 + 18]:
        errors.append("generations")

    # A series: count episodes, each rounded to whole shots on its own.
    t = p.times(10, promos=False)
    if (t.shots, t.hard, t.easy, t.generations("usual")) != (160, 100, 60, 620) or t.promos or not p.promos:
        errors.append("Project.times")

    # A project with sound never ranks a sound-off price, even when the seller lists no sound-on price.
    off = {"line": "X", "seller": "S", "kind": "payg", "res_label": "720p", "audio": False, "rank": True, "rate": 1, "note": ""}
    if pc.pick_audio([off], p)[0]["rank"]:
        errors.append("sound-off price ranked for a project with sound")
    quiet = pc.Project("q", "q", 60, "0.5", False, 1, "song")
    if not pc.pick_audio([off], quiet)[0]["rank"]:
        errors.append("sound-off price dropped for a project without sound")

    # Billed length: minimum and allowed lengths round a 5-second clip up.
    if pc.billed_seconds({"min_s": None, "allowed": None}) != 5:
        errors.append("plain clip")
    if pc.billed_seconds({"min_s": 6, "allowed": None}) != 6:
        errors.append("min seconds")
    if pc.billed_seconds({"min_s": None, "allowed": [3, 10, 20]}) != 10:
        errors.append("allowed lengths")

    # Least you pay on one plan.
    monthly = {"plan": {"usd_month": 129, "credits_month": 3000, "billing": "monthly"}, "first": Decimal(79), "deal": None}
    annual = {"plan": {"usd_month": 45, "credits_month": 3000, "billing": "annual"}, "first": None, "deal": None}
    mag = {"plan": {"usd_month": 14.5, "credits_month": 20000, "billing": "annual"}, "first": None, "deal": None}
    if pc.plan_cost(monthly, "Higgsfield", 2500, 1) != (Decimal(79), 1):
        errors.append("first month price")
    if pc.plan_cost(monthly, "Higgsfield", 3500, 1) is not None:
        errors.append("a month cannot hold more than its credits")
    if pc.plan_cost(monthly, "Higgsfield", 3500, 2) != (Decimal(79) + Decimal(129), 2):
        errors.append("second month at the regular price")
    if pc.plan_cost(annual, "Higgsfield", 100, 1) != (Decimal(540), 12):
        errors.append("annual bills the year")
    if pc.plan_cost(mag, "Magnific", 200000, 1) != (Decimal("174.0"), 12):
        errors.append("Magnific yearly pool")
    if pc.plan_cost(mag, "Magnific", 250000, 1) is not None:
        errors.append("Magnific pool limit")

    # Typed sources must have been read recently.
    for f in pc.typed_age_findings(datetime.date.today()):
        errors.append(f"typed source is stale: {f}")

    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
