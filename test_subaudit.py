"""Run: python3 -m unittest -v"""
import unittest
from datetime import date, timedelta
from email.message import EmailMessage

from auditor import run_audit
from detector import find_subscriptions
from merchants import clean_merchant
from models import Payment
from readers import read_bank_csv, read_gmail, read_receipt

TODAY = date(2027, 1, 2)


def monthly(member, merchant, amount, n=4, ago=5, source="bank"):
    return [Payment(member, merchant, amount,
                    TODAY - timedelta(days=round(ago + i * 30.44)), source) for i in range(n)]


def make_email(subject, body, sender="Netflix <info@example.com>", html=False):
    m = EmailMessage()
    m["From"], m["Subject"] = sender, subject
    m["Date"] = "Fri, 01 Jan 2027 10:00:00 +0530"
    m.set_content(body, subtype="html" if html else "plain")
    return m.as_bytes()


class FakeGmail:
    """Pretends to be Gmail so the code can be tested without a password."""
    def __init__(self, host): self.readonly = None
    def login(self, user, password): assert password == "abcdefgh"
    def select(self, box, readonly): assert readonly
    def search(self, *args): return "OK", [b"1 2"]
    def fetch(self, number, what):
        assert "PEEK" in what
        mails = {b"1": make_email("Payment receipt", "Total: ₹149.00"),
                 b"2": make_email("Payment failed", "₹149")}
        return "OK", [(b"x", mails[number]), b")"]
    def logout(self): pass


class Tests(unittest.TestCase):
    def test_finds_monthly(self):
        s, = find_subscriptions(monthly("A", "Netflix", 149), TODAY)
        self.assertEqual((s.cycle, s.amount, s.score), ("monthly", 149, 1.0))

    def test_ignores_shopping(self):
        p = [Payment("A", "Shop", a, TODAY - timedelta(days=d), "bank")
             for d, a in [(1, 50), (4, 900), (40, 300), (47, 1200)]]
        self.assertEqual(find_subscriptions(p, TODAY), [])

    def test_ignores_stopped(self):
        self.assertEqual(find_subscriptions(monthly("A", "Netflix", 149, ago=90), TODAY), [])

    def test_same_payment_in_bank_and_email_counts_once(self):
        both = monthly("A", "Netflix", 149) + monthly("A", "Netflix", 149, source="email")
        s, = find_subscriptions(both, TODAY)
        self.assertEqual((s.times_paid, s.sources), (4, "bank + email"))

    def test_family_plan_saving(self):
        subs = find_subscriptions(monthly("A", "Spotify", 119) + monthly("B", "Spotify", 119), TODAY)
        self.assertEqual(run_audit(subs)["saving"], 59)

    def test_no_double_saving(self):
        subs = find_subscriptions(monthly("A", "Spotify", 119) + monthly("B", "Spotify", 119), TODAY)
        subs[0].unused = True
        self.assertEqual(run_audit(subs)["saving"], 119)

    def test_csv(self):
        p = read_bank_csv('Date,Description,Debit\n05/12/2026,UPI/NETFLIX COM/1,"1,149.00"\n06/12/2026,SALARY,\n')
        self.assertEqual([(x.merchant, x.amount, x.day) for x in p], [("Netflix", 1149.0, date(2026, 12, 5))])
        with self.assertRaises(ValueError):
            read_bank_csv("hello")

    def test_merchant(self):
        self.assertEqual(clean_merchant("UPI-AUTOPAY/SPOTIFY INDIA/44"), "Spotify")
        self.assertEqual(clean_merchant("UPI/BIG BAZAAR/221"), "Big Bazaar")

    def test_email(self):
        p = read_receipt(make_email("Your invoice", "<p>GST Rs 20</p><b>Total</b> <i>&#8377;199.00</i>", html=True), "A")
        self.assertEqual((p.merchant, p.amount), ("Netflix", 199.0))
        self.assertIsNone(read_receipt(make_email("Payment failed", "Rs 149"), "A"))

    def test_gmail(self):
        p, = read_gmail("a@gmail.com", "abcd efgh", connect=FakeGmail)
        self.assertEqual((p.merchant, p.amount, p.source), ("Netflix", 149.0, "email"))


if __name__ == "__main__":
    unittest.main()
