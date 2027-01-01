"""sample_data.py - makes a made-up family's data for the demo.

Dates are counted back from today, so the demo always looks current.
"""
from datetime import date, datetime, time, timedelta
from email.message import EmailMessage
from pathlib import Path

DATA = Path(__file__).parent / "data"

# member, bank text, amount, days since last payment, number of payments
REPEATING = [
    ("Rahul", "UPI-AUTOPAY/SPOTIFY INDIA/4410", 119, 12, 6),
    ("Rahul", "UPI-AUTOPAY/NETFLIX COM/9921", 149, 25, 6),
    ("Priya", "UPI-AUTOPAY/SPOTIFY INDIA/7781", 119, 5, 6),
    ("Priya", "CARD MANDATE YOUTUBE PREMIUM", 149, 18, 6),
    ("Neha", "UPI-AUTOPAY/HOTSTAR/5512", 149, 28, 6),
    ("Neha", "CARD MANDATE GOOGLE ONE", 130, 9, 6),
]
# Ordinary shopping: these should NOT be detected
ORDINARY = [
    ("Amit", "UPI/BIG BAZAAR/221", [(3, 1840), (11, 620), (35, 2310), (41, 455)]),
    ("Neha", "UPI/SWIGGY/8871", [(2, 310), (6, 540), (20, 275), (27, 810), (58, 420)]),
    ("Amit", "POS INDIAN OIL", [(8, 2000), (29, 1500), (66, 2000)]),
]


def make_sample_data(today=None):
    today = today or date.today()
    rows = []
    for member, text, amount, ago, times in REPEATING:
        for n in range(times):
            rows.append((today - timedelta(days=round(ago + n * 30.44)),
                         text, amount, member))
    for member, text, items in ORDINARY:
        rows += [(today - timedelta(days=d), text, a, member) for d, a in items]
    rows.sort()
    lines = ["Date,Description,Debit,Member"]
    lines += [f"{d.isoformat()},{t},{a},{m}" for d, t, a, m in rows]
    DATA.mkdir(exist_ok=True)
    (DATA / "bank_statement.csv").write_text("\n".join(lines) + "\n",
                                             encoding="utf-8")

    folder = DATA / "emails"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.eml"):
        old.unlink()
    # Amit's Amazon Prime appears ONLY in email
    for n in range(4):
        save_email(folder / f"prime_{n}.eml", "Amazon Prime",
                   "Your Prime membership payment receipt",
                   "Thank you. Total: Rs 299.00 was charged for Amazon Prime.",
                   today - timedelta(days=round(20 + n * 30.44)))
    save_email(folder / "advert.eml", "Mega Sale", "50% off - special offer",
               "Shop now and get shoes at Rs 999 only!", today)
    save_email(folder / "failed.eml", "Netflix", "Your payment failed",
               "We could not charge Rs 149.", today)


def save_email(path, sender, subject, body, day):
    m = EmailMessage()
    m["From"] = f"{sender} <noreply@example.com>"
    m["To"] = "amit@example.com"
    m["Subject"] = subject
    m["Date"] = datetime.combine(day, time(10, 0)).astimezone()
    m.set_content(body)
    path.write_bytes(m.as_bytes())


if __name__ == "__main__":
    make_sample_data()
    print("Sample data made in", DATA)
