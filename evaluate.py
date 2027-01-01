"""evaluate.py - measures how good the detector is on made-up test data.

Run: python3 evaluate.py
This data is SIMULATED, so real bank data may give different results.
"""
import random
from datetime import date, timedelta

from detector import THRESHOLD, score_payments


def subscription(r):
    """Monthly, 0-3 days late, sometimes a price rise or a missed month."""
    day, price = date(2026, 1, r.randint(1, 28)), r.choice([99, 149, 199, 299, 649])
    missed = r.randint(1, 5) if r.random() < 0.15 else None
    rise = r.randint(2, 5) if r.random() < 0.15 else 99
    days, amounts = [], []
    for n in range(r.randint(3, 8)):
        if n != missed:
            days.append(day + timedelta(days=round(n * 30.44) + r.randint(0, 3)))
            amounts.append(price * (1.25 if n >= rise else 1))
    return days, amounts


def shopping(r):
    """Random days and random amounts."""
    days = sorted(date(2026, 1, 1) + timedelta(days=d)
                  for d in r.sample(range(210), r.randint(3, 12)))
    return days, [r.randint(80, 3000) for _ in days]


def electricity(r):
    """Regular date but a different amount each time: a bill, not a subscription."""
    day = date(2026, 1, r.randint(1, 28))
    n = r.randint(4, 8)
    return ([day + timedelta(days=round(i * 30.44) + r.randint(0, 3)) for i in range(n)],
            [r.randint(600, 2400) for _ in range(n)])


def evaluate(seed=1, each=1000):
    r = random.Random(seed)
    tests = ([(subscription(r), True) for _ in range(each)]
             + [(shopping(r), False) for _ in range(each // 2)]
             + [(electricity(r), False) for _ in range(each // 2)])
    tp = fp = fn = tn = 0
    for (days, amounts), truth in tests:
        cycle, score = score_payments(days, amounts)
        guess = cycle is not None and score >= THRESHOLD
        tp += guess and truth
        fp += guess and not truth
        fn += truth and not guess
        tn += not truth and not guess
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision,
            "recall": recall, "f1": 2 * precision * recall / (precision + recall)}


if __name__ == "__main__":
    result = evaluate()
    print("Simulated test: 1000 subscriptions, 1000 other payment patterns")
    for name, value in result.items():
        print(f"{name:>10}: {value:.3f}" if isinstance(value, float) else f"{name:>10}: {value}")
