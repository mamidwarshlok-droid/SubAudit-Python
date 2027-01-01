"""merchants.py - turns messy bank text into a clean merchant name.

Example: "UPI-AUTOPAY/NETFLIX COM/99120" -> "Netflix"
"""
import re

# pattern to look for : (clean name, category)
KNOWN = {
    r"netflix": ("Netflix", "Video"),
    r"hotstar": ("Hotstar", "Video"),
    r"prime ?video|amazon ?prime": ("Amazon Prime", "Video"),
    r"spotify": ("Spotify", "Music"),
    r"you ?tube": ("YouTube Premium", "Music"),
    r"google ?one": ("Google One", "Cloud"),
    r"icloud|apple\.com": ("Apple", "Cloud"),
}

# SAMPLE family-plan prices per month. Check the official sites and edit these.
FAMILY_PLANS = {
    "Spotify": {"price": 179, "people": 6},
    "YouTube Premium": {"price": 189, "people": 5},
}

NOISE = re.compile(r"\b(upi|autopay|mandate|pos|neft|imps|ach|ecs|payment|to|ref|com|in)\b")


def clean_merchant(text):
    lower = text.lower()
    for pattern, (name, _category) in KNOWN.items():
        if re.search(pattern, lower):
            return name
    # Unknown shop: remove numbers, symbols and common bank words
    words = NOISE.sub(" ", re.sub(r"[^a-z ]", " ", lower)).split()
    return " ".join(words[:2]).title() or "Unknown"


def category_of(merchant):
    for name, category in KNOWN.values():
        if name == merchant:
            return category
    return "Other"
