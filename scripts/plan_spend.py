"""What a buyer actually pays for a subscription plan's credits.

Guides turn a plan's credits into dollars (credits x price / credits a month). That is the value
of the credits you use, not what you pay: subscription credits are sold in whole credit cycles,
unused credits do not roll over on the plans we price, and annual plans are billed a year at a
time. A 3-minute video that uses $18.90 of Higgsfield Ultra (annual) credits still costs at least
the year's bill.

min_spend() is the least you pay a plan for a number of credits: the whole credit cycles the
credits need, rounded up to 12 months on annual billing. Extra credit packs are left out.
Higgsfield sells packs ("credit top-ups with discount") but its pricing page publishes no pack
price. Krea lists packs (valid 90 days) separately from the plans the guides price.

Plan rules, read live Dec 14, 2026 (RULES_CHECKED_AT):
- Higgsfield (higgsfield.ai/pricing.md): "Subscription credits do not roll over and expire at the
  end of each credit cycle." Annual plans bill the year up front ($45/mo Ultra "billed $540 yearly")
  and "credits refresh every 30 days".
- Krea (krea.ai/pricing.md): "Basic, Pro, and Max plans allocate compute units monthly and they do
  not roll over." Yearly plans are billed yearly ($21/month "billed yearly ($252 a year)").
- Magnific (magnific.com/pricing): annual plans are "billed annually", with the year's credits
  "valid for 1 year, no monthly resets".
"""
import math
from decimal import Decimal, ROUND_HALF_UP

RULES_CHECKED = "2026-12-14"
RULES_CHECKED_AT = "Dec 14, 2026, 1:45 PM ET (10:45 AM PT)"
HF_RULE_QUOTE = ("Subscription credits do not roll over and expire at the end of each credit cycle. "
                 "For annual plans, credits refresh every 30 days from the subscription start date.")
KREA_RULE_QUOTE = "Basic, Pro, and Max plans allocate compute units monthly and they do not roll over."
MAGNIFIC_RULE_QUOTE = "Billed annually · Credits valid for 1 year, no monthly resets"
RULE_SOURCES = {
    "Higgsfield": ("https://higgsfield.ai/pricing", HF_RULE_QUOTE),
    "Krea": ("https://www.krea.ai/pricing", KREA_RULE_QUOTE),
    "Magnific": ("https://www.magnific.com/pricing", MAGNIFIC_RULE_QUOTE),
}

ANNUAL = ("annual", "yearly")


def is_annual(p):
    """True for a plan billed a year at a time. 'monthly or annual (same price)' is monthly: you can pay by the month."""
    return (p.get("billing") or "").strip().lower() in ANNUAL


def cycles(credits, credits_month):
    """Whole monthly credit cycles that a number of credits needs (at least 1)."""
    if credits <= 0:
        return 1
    return max(1, math.ceil(Decimal(str(credits)) / Decimal(str(credits_month))))


def months_billed(credits, credits_month, annual):
    """Months you are billed for: whole cycles, and whole years on annual billing."""
    c = cycles(credits, credits_month)
    return math.ceil(c / 12) * 12 if annual else c


def spend(credits, usd_month, credits_month, annual):
    """Least you pay for credits on a plan given by its numbers (for plans typed in a guide, not the catalog)."""
    return float(Decimal(str(usd_month)) * months_billed(credits, credits_month, annual))


def min_spend(p, credits):
    """Least you pay a catalog plan (data/prices.json "plans") for a number of credits."""
    return spend(credits, p["usd_month"], p["credits_month"], is_annual(p))


def first_bill(p):
    """What the plan charges at checkout: a year on annual billing, a month otherwise."""
    return float(Decimal(str(p["usd_month"])) * (12 if is_annual(p) else 1))


def money(v):
    """Same text as the build's cost_money: 2 decimals, half up."""
    return "$" + str(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def bill_phrase(p, cost_money=None):
    """'billed $540.00 a year' or 'billed $129.00 a month'."""
    return f"billed {(cost_money or money)(first_bill(p))} a {'year' if is_annual(p) else 'month'}"


def covered(p, credits):
    """How many times a number of credits fits in what min_spend buys (for 'covers up to N passes')."""
    if credits <= 0:
        return 0
    bought = Decimal(str(p["credits_month"])) * months_billed(credits, p["credits_month"], is_annual(p))
    return int(bought // Decimal(str(credits)))


def cheapest(plans, credits):
    """(plan, least you pay) for the plan with the lowest min_spend; ties go to the first plan."""
    best = None
    for p in plans:
        s = min_spend(p, credits)
        if best is None or s < best[1]:
            best = (p, s)
    return best


def needs_plan(p, cost_money=None):
    """One clause for a credit-plan rate: the plan you must buy to get it.

    'that rate needs Ultra (annual), billed $540.00 a year up front, and unused credits do not roll over'
    """
    up = " up front" if is_annual(p) else ""
    return (f"that rate needs {p.get('plan') or 'the plan'}, {bill_phrase(p, cost_money)}{up}, "
            "and unused credits do not roll over")


def row_clause(g, row, before="; "):
    """needs_plan() for a catalog price row whose "plan" is a catalog plan id, else "" (pay-as-you-go rows need no plan)."""
    p = (g.get("plans") or {}).get(row.get("plan")) if row else None
    if not p or p.get("usd_month") is None:
        return ""
    return before + needs_plan(p, g.get("cost_money"))
