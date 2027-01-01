"""detector.py - decides which payments are repeating subscriptions.

Idea: a subscription is charged at REGULAR GAPS for ALMOST THE SAME AMOUNT.

1. Group payments by (member, merchant) and sort by date.
2. Find the gaps in days between payments. Take the middle (median) gap.
3. Match that gap to weekly / monthly / quarterly / yearly.
4. Give a score:
       regularity = share of gaps that are close to the expected gap
       stability  = share of amounts that are close to the middle amount
       score      = 0.5 * regularity + 0.5 * stability
5. If score >= 0.75 it is a subscription.
"""
from collections import defaultdict
from datetime import date, timedelta
from statistics import median

from models import Subscription

# name: (days in one cycle, allowed difference in days, payments needed, months)
CYCLES = {
    "weekly": (7, 1, 4, 7 / 30.44),
    "monthly": (30.44, 4, 3, 1),
    "quarterly": (91, 7, 3, 3),
    "yearly": (365, 12, 2, 12),
}
THRESHOLD = 0.75
AMOUNT_TOLERANCE = 0.10   # amounts within 10% count as "the same"


def find_cycle(gaps):
    middle = median(gaps)
    for name, (days, allowed, needed, _months) in CYCLES.items():
        if abs(middle - days) <= allowed and len(gaps) + 1 >= needed:
            return name
    return None


def measure(days, amounts):
    """Returns (cycle, regularity, stability). Cycle is None if nothing repeats."""
    gaps = [(b - a).days for a, b in zip(days, days[1:])]
    if not gaps:
        return None, 0.0, 0.0
    cycle = find_cycle(gaps)
    if cycle is None:
        return None, 0.0, 0.0
    length, allowed, _needed, _months = CYCLES[cycle]
    regularity = sum(abs(g - length) <= allowed for g in gaps) / len(gaps)
    middle = median(amounts)
    stability = sum(abs(a - middle) <= AMOUNT_TOLERANCE * middle
                    for a in amounts) / len(amounts)
    return cycle, regularity, stability


def score_payments(days, amounts):
    """Returns (cycle, score)."""
    cycle, regularity, stability = measure(days, amounts)
    return cycle, round(0.5 * regularity + 0.5 * stability, 2)


def remove_duplicates(payments):
    """A bank row and an email receipt can describe the SAME payment."""
    kept = []
    for p in sorted(payments, key=lambda x: (x.day, x.source)):
        same = next((k for k in kept
                     if k.member == p.member and k.merchant == p.merchant
                     and k.source != p.source
                     and abs(k.amount - p.amount) < 1
                     and abs((k.day - p.day).days) <= 3), None)
        if same is None:
            kept.append(p)
    return kept


def find_subscriptions(payments, today=None):
    today = today or date.today()
    sources = defaultdict(set)
    for p in payments:
        sources[(p.member, p.merchant)].add(p.source)

    groups = defaultdict(list)
    for p in remove_duplicates(payments):
        groups[(p.member, p.merchant)].append(p)

    found = []
    for (member, merchant), items in groups.items():
        items.sort(key=lambda p: p.day)
        days, amounts = [p.day for p in items], [p.amount for p in items]
        cycle, score = score_payments(days, amounts)
        if cycle is None or score < THRESHOLD:
            continue
        length, allowed, _needed, months = CYCLES[cycle]
        last = items[-1]
        # No payment for a long time means it has already stopped
        if (today - last.day).days > length + 2 * allowed:
            continue
        _cycle, regularity, stability = measure(days, amounts)
        found.append(Subscription(
            member, merchant, last.amount, cycle,
            round(last.amount / months, 2), last.day,
            last.day + timedelta(days=round(length)), score, len(items),
            regularity, stability,
            " + ".join(sorted(sources[(member, merchant)]))))
    return sorted(found, key=lambda s: (s.next_due, s.merchant))
