"""models.py - the two kinds of record used everywhere in SubAudit."""
from dataclasses import dataclass
from datetime import date


@dataclass
class Payment:
    """One payment found in a bank statement or in an email receipt."""
    member: str      # family member who paid
    merchant: str    # clean name, e.g. "Netflix"
    amount: float    # in rupees
    day: date
    source: str      # "bank" or "email"


@dataclass
class Subscription:
    """A group of payments that the detector decided is repeating."""
    member: str
    merchant: str
    amount: float        # latest amount charged
    cycle: str           # "weekly", "monthly", "quarterly" or "yearly"
    monthly_cost: float
    last_paid: date
    next_due: date
    score: float         # 0 to 1, how sure the detector is
    times_paid: int
    regularity: float     # share of regular gaps
    stability: float      # share of steady amounts
    sources: str
    unused: bool = False  # the user marks this on the website

    @property
    def key(self):
        return f"{self.member}|{self.merchant}"
