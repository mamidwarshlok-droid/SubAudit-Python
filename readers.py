"""readers.py - reads payments from a bank CSV, saved emails, or Gmail.

Gmail is opened in READ-ONLY mode. Nothing is changed, sent or deleted, and
the password is never saved.
"""
import csv
import email
import imaplib
import io
import re
from datetime import date, datetime, timedelta
from email import policy
from email.utils import parseaddr, parsedate_to_datetime
from html import unescape
from pathlib import Path

from merchants import KNOWN, clean_merchant
from models import Payment

DATE_STYLES = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%b-%Y")
MONEY = re.compile(r"(?:₹|\brs\.?|\binr)\s*([\d,]+(?:\.\d{1,2})?)", re.I)
TOTAL = re.compile(r"(?:total|amount paid|amount charged|charged)[^₹\d]{0,40}?"
                   r"(?:₹|\brs\.?|\binr)\s*([\d,]+(?:\.\d{1,2})?)", re.I)
RECEIPT_WORDS = re.compile(r"receipt|invoice|payment|renew|charged|bill", re.I)
NOT_PAID = re.compile(r"fail|declin|unsuccessful|refund|% off|offer", re.I)


def read_date(text):
    for style in DATE_STYLES:
        try:
            return datetime.strptime(text.strip(), style).date()
        except ValueError:
            pass
    raise ValueError(f"Cannot understand the date: {text!r}")


def read_bank_csv(text, default_member="Me"):
    """Needs the columns Date, Description, Debit. Member is optional."""
    rows = csv.DictReader(io.StringIO(text.strip().lstrip("\ufeff")))
    names = {(n or "").strip().lower(): n for n in rows.fieldnames or []}
    for needed in ("date", "description", "debit"):
        if needed not in names:
            raise ValueError("The first line must have: Date, Description, Debit")
    payments = []
    for row in rows:
        debit = (row[names["debit"]] or "").replace(",", "").strip()
        if not debit or float(debit) <= 0:
            continue    # money coming in, not a payment
        member = (row.get(names.get("member", ""), "") or "").strip()
        payments.append(Payment(member or default_member,
                                clean_merchant(row[names["description"]]),
                                float(debit), read_date(row[names["date"]]),
                                "bank"))
    return payments


def email_text(message):
    part = message.get_body(preferencelist=("plain", "html"))
    if part is None:
        return ""
    text = part.get_content()
    if part.get_content_type() == "text/html":
        text = re.sub(r"(?is)<(style|script).*?</\1>", " ", text)
        text = unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", text)


def read_receipt(raw, member):
    """Returns a Payment, or None if this email is not a payment receipt."""
    message = email.message_from_bytes(raw, policy=policy.default)
    subject = str(message["subject"] or "")
    sender_name, sender_address = parseaddr(str(message["from"] or ""))
    if not RECEIPT_WORDS.search(subject) or NOT_PAID.search(subject):
        return None
    body = email_text(message)
    amount = TOTAL.search(body) or MONEY.search(body)
    if not amount or not message["date"]:
        return None
    # Google Play and Apple bill for other apps, so look at all the text
    known = [name for pattern, (name, _c) in KNOWN.items()
             if re.search(pattern, f"{sender_name} {sender_address} {subject} "
                                   f"{body[:1500]}", re.I)]
    merchant = known[0] if known else clean_merchant(sender_name or sender_address)
    return Payment(member, merchant, float(amount.group(1).replace(",", "")),
                   parsedate_to_datetime(str(message["date"])).date(), "email")


def read_email_folder(folder, member):
    found = (read_receipt(f.read_bytes(), member)
             for f in sorted(Path(folder).glob("*.eml")))
    return [p for p in found if p]


def read_gmail(address, app_password, member="Me", days=400, limit=500,
               connect=imaplib.IMAP4_SSL):
    since = (date.today() - timedelta(days=days)).strftime("%Y/%m/%d")
    search = (f"after:{since} subject:(receipt OR invoice OR payment OR "
              f"renewal OR renewed OR charged)")
    box = connect("imap.gmail.com")
    try:
        box.login(address, app_password.replace(" ", ""))
        box.select('"INBOX"', readonly=True)
        _status, data = box.search(None, "X-GM-RAW", f'"{search}"')
        payments = []
        for number in data[0].split()[-limit:]:
            _status, parts = box.fetch(number, "(BODY.PEEK[])")
            raw = next((p[1] for p in parts if isinstance(p, tuple)), None)
            payment = read_receipt(raw, member) if raw else None
            if payment:
                payments.append(payment)
        return payments
    finally:
        box.logout()
