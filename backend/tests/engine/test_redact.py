"""redact.py: synthetic numbers only (built at runtime, never real)."""
import re

import pytest

from app.engine.redact import redact, redact_detail, strip_markers

AAD = "1029" + "3847" + "5610"
ACC = "3" + "0" * 4 + "12345678"  # 13 digits
MOB = "98765" + "43210"
WORDS = ["shunya", "ek", "do", "teen", "char", "paanch", "chhe", "saat", "aath", "nau"]
HI_WORDS = ["शून्य", "एक", "दो", "तीन", "चार", "पांच", "छह", "सात", "आठ", "नौ"]
DEV = str.maketrans("0123456789", "०१२३४५६७८९")


def spaced(d, n=4):
    return " ".join(d[i:i + n] for i in range(0, len(d), n))


def no_long_run(text, n=9):
    return re.search(r"\d{%d,}" % n, re.sub(r"[\s\-.]", "", strip_markers(text))) is None


@pytest.mark.parametrize("text,kind", [
    (f"mera aadhaar {AAD} hai", "aadhaar"),
    (f"mera aadhaar {spaced(AAD)} hai", "aadhaar"),
    (f"aadhaar {AAD[:4]}-{AAD[4:8]}-{AAD[8:]}", "aadhaar"),
    (f"आधार {AAD.translate(DEV)}", "aadhaar"),
    ("aadhaar " + " ".join(WORDS[int(c)] for c in AAD), "aadhaar"),
    ("आधार " + " ".join(HI_WORDS[int(c)] for c in AAD), "aadhaar"),
    (f"khata number {ACC}", "account"),
    (f"khata {spaced(ACC, 3)}", "account"),
    (f"account {'7' * 20}", "account"),
    (f"mobile {MOB}", "mobile"),
    (f"mobile +91 {MOB[:5]} {MOB[5:]}", "mobile"),
    (f"OTP {'4829'}", "otp"),
    ("मेरा पिन ४५२१ है", "otp"),
    ("OTP aaya hai char paanch do ek", "otp"),
    ("password hai 778899", "otp"),
])
def test_redacted(text, kind):
    clean, kinds = redact_detail(text)
    assert kind in kinds
    assert redact(text)[1] is True
    assert no_long_run(clean)
    if kind == "otp":
        assert "[REDACTED_OTP]" in clean and "4829" not in clean and "4521" not in clean


def test_last4_kept_for_aadhaar_and_account():
    assert f"[REDACTED_LAST4:{AAD[-4:]}]" in redact(f"aadhaar {AAD}")[0]
    assert f"[REDACTED_LAST4:{ACC[-4:]}]" in redact(f"khata {ACC}")[0]
    assert "[REDACTED_MOBILE]" in redact(f"phone {MOB}")[0]


@pytest.mark.parametrize("text", [
    "meri pension teen mahine se nahi aayi", "2000 ki kisht", "12 03 2024 se band hai",
    "6000 wala paisa", "aakhri 4 ank 5610 hain", "ek do teen mahine", "पेंशन 3 महीने से नहीं आई",
    "PM kisan ki 21 kisht", "otp nahi aaya",
])
def test_not_redacted(text):
    clean, found = redact(text)
    assert not found
    assert clean.split() == text.split() or clean == text


def test_story_kept_around_marker():
    clean, found = redact(f"Gas poore daam par, mera aadhaar {spaced(AAD)} hai")
    assert found and clean.startswith("Gas poore daam par, mera aadhaar [REDACTED_LAST4:") and clean.endswith(" hai")


def test_strip_markers():
    assert "5610" not in strip_markers("[REDACTED_LAST4:5610] teen mahine")


def test_property_no_9_digit_runs():
    import random
    rnd = random.Random(7)
    for _ in range(300):
        n = rnd.randint(9, 18)
        d = "".join(rnd.choice("0123456789") for _ in range(n))
        sep = rnd.choice([" ", "-", "", "  "])
        parts, i = [], 0
        while i < n:
            k = rnd.randint(2, 5)
            parts.append(d[i:i + k])
            i += k
        txt = "number " + sep.join(parts) + " hai"
        clean, found = redact(txt)
        assert found and no_long_run(clean), txt
