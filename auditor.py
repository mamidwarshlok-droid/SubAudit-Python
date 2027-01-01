"""auditor.py - finds wasted money in the list of subscriptions."""
from collections import defaultdict

from merchants import FAMILY_PLANS, category_of


def run_audit(subs):
    """Returns total monthly spend, possible saving and a list of advice."""
    total = sum(s.monthly_cost for s in subs)
    advice = []

    # Rule 1: the user said this one is not used -> cancel it
    for s in subs:
        if s.unused:
            advice.append({
                "id": "cancel:" + s.key, "kind": "Not used",
                "title": f"Cancel {s.member}'s {s.merchant}",
                "why": f"{s.member} does not use it, but Rs {s.amount:.0f} "
                       f"is charged {s.cycle}.",
                "saving": s.monthly_cost})

    # Cancelled ones are left out below, so no saving is counted twice
    active = [s for s in subs if not s.unused]

    # Rule 2: many people pay separately -> one family plan is cheaper
    by_merchant = defaultdict(list)
    for s in active:
        by_merchant[s.merchant].append(s)
    for merchant, group in by_merchant.items():
        plan = FAMILY_PLANS.get(merchant)
        if not plan or not 2 <= len(group) <= plan["people"]:
            continue
        separate = sum(s.monthly_cost for s in group)
        if separate > plan["price"]:
            names = " and ".join(s.member for s in group)
            advice.append({
                "id": "family:" + merchant, "kind": "Paid twice",
                "title": f"Use one {merchant} family plan",
                "why": f"{names} pay Rs {separate:.0f} separately. "
                       f"The family plan is Rs {plan['price']}.",
                "saving": separate - plan["price"]})

    # Rule 3: one person pays for two similar services -> only a suggestion,
    # so it is NOT added to the saving
    by_person = defaultdict(list)
    for s in active:
        if category_of(s.merchant) != "Other":
            by_person[(s.member, category_of(s.merchant))].append(s)
    for (member, category), group in by_person.items():
        if len(group) >= 2:
            names = " and ".join(s.merchant for s in group)
            advice.append({
                "id": f"check:{member}:{category}", "kind": "Similar apps",
                "title": f"Check {member}'s {category.lower()} services",
                "why": f"{names} do a similar job. Are both needed?",
                "saving": 0})

    advice.sort(key=lambda a: -a["saving"])
    saving = sum(a["saving"] for a in advice)
    return {"total": total, "saving": saving, "advice": advice}
