"""extract_rules.py + lexicon.yaml: ≥60 utterances (Devanagari, Hinglish, typos, longest-first pairs)."""
from datetime import datetime, timezone

import pytest

from app.engine.extract_rules import extract

NOW = datetime(2026, 11, 29, tzinfo=timezone.utc)

# (utterance, expected scheme, expected symptom)  — None = must not be set
STORY = [
    ("Meri budhapa pension teen mahine se nahi aayi", "pension_oldage", "stopped"),
    ("meri budapa pinshan tin mahine se nahi ai", "pension_oldage", "stopped"),
    ("मेरी बुढ़ापा पेंशन तीन महीने से नहीं आई", "pension_oldage", "stopped"),
    ("वृद्धावस्था पेंशन बंद हो गई", "pension_oldage", "stopped"),
    ("Pension band hai", "pension_unknown", "stopped"),
    ("pension bund ho gai hai", "pension_unknown", "stopped"),
    ("Meri vidhwa pension do mahine se band ho gayi", "pension_widow", "stopped"),
    ("विधवा पेंशन नहीं आ रही", "pension_widow", "stopped"),
    ("divyang pension ruk gayi hai", "pension_disability", "stopped"),
    ("Meri pension kabhi nahi aayi", "pension_unknown", "never_started"),
    ("Pension sanction hui thi par ek baar bhi paisa nahi aaya", "pension_unknown", "never_started"),
    ("पेंशन मंज़ूर हुई थी पर एक बार भी पैसा नहीं आया", "pension_unknown", "never_started"),
    ("पेंशन कभी नहीं आई", "pension_unknown", "never_started"),
    ("abhi tak nahi aayi pension", "pension_unknown", "never_started"),
    ("Pension aati hai passbook mein, par bank wale nikalne nahi dete", "pension_unknown", "credited_cant_withdraw"),
    ("pension passbook me dikhta hai par nikal nahi rahi", "pension_unknown", "credited_cant_withdraw"),
    ("पेंशन पासबुक में दिखता है पर निकाल नहीं पा रहे", "pension_unknown", "credited_cant_withdraw"),
    ("Pension pehle aati thi, ab nahi aati", "pension_unknown", "stopped"),
    ("pension mein kam paisa aaya", "pension_unknown", "partial"),
    ("Gas cylinder ab poore paise mein mil raha hai, subsidy nahi", "lpg", "lpg_full_price"),
    ("gais silendar ab pure pese me mil raha hai", "lpg", "lpg_full_price"),
    ("Gas ki subsidy nahi mil rahi, poora daam lag raha hai", "lpg", "lpg_full_price"),
    ("गैस सिलेंडर पूरे दाम पर मिल रहा है", "lpg", "lpg_full_price"),
    ("Cylinder mil gaya par gas ki subsidy khate mein nahi aayi", "lpg", "lpg_subsidy_missing"),
    ("गैस की सब्सिडी नहीं आई", "lpg", "lpg_subsidy_missing"),
    ("gas booking band ho gayi hai", "lpg", "lpg_booking_blocked"),
    ("ujjwala ka cylinder book nahi ho raha", "lpg", "lpg_booking_blocked"),
    ("poore daam lag rahe hain", "lpg", "lpg_full_price"),
    ("Inka kisan samman nidhi ka paisa nahi aaya", "pm_kisan", "stopped"),
    ("inka pm kisan ka paisa nahi aa raha", "pm_kisan", "stopped"),
    ("Inki PM kisan ki kisht ruk gayi hai", "pm_kisan", "stopped"),
    ("पीएम किसान की किस्त नहीं आई", "pm_kisan", "stopped"),
    ("2000 ki kisht kabhi nahi aayi", "pm_kisan", "never_started"),
    ("Meri beti ki scholarship ka paisa nahi aaya", "scholarship", "stopped"),
    ("छात्रवृत्ति नहीं आई", "scholarship", "stopped"),
    ("paisa nahi aaya", None, "stopped"),
    ("Cricket ka score kya hua?", None, None),
]


@pytest.mark.parametrize("text,scheme,symptom", STORY)
def test_story_scheme_and_symptom(lex, text, scheme, symptom):
    ex = extract(text, lex, NOW)
    assert (ex.scheme[0] if ex.scheme else None) == scheme
    assert (ex.symptom[0] if ex.symptom else None) == symptom


LONGEST_FIRST = [
    # longer phrase wins over the shorter one inside it
    ("kabhi nahi aayi", "symptom", "never_started"),
    ("nahi aayi", "symptom", "stopped"),
    ("khata band ho gaya", "account_closed", "yes"),
    ("pension aana band", "symptom", "stopped"),
    ("budhapa pension", "scheme", "pension_oldage"),
    ("pension", "scheme", "pension_unknown"),
    ("subsidy khate mein nahi aayi", "symptom", "lpg_subsidy_missing"),
    ("nahi pata", "answer", "unknown"),
    ("nahi", "answer", "no"),
    ("hamara bank doosre bank mein mil gaya", "account_closed", "yes"),
    ("doosre bank mein khata khulwaya", "account_changed", "yes"),
    ("woh number band hai", "mobile_linked", "no"),
    ("fail nahi hua", "biometric_failed", "no"),
    ("angootha nahi laga", "biometric_failed", "finger"),
]


@pytest.mark.parametrize("text,what,value", LONGEST_FIRST)
def test_longest_phrase_first(lex, text, what, value):
    ex = extract(text, lex, NOW, question=None)
    if what == "symptom":
        assert ex.symptom and ex.symptom[0] == value
    elif what == "scheme":
        assert ex.scheme and ex.scheme[0] == value
    elif what == "answer":
        assert ex.answer and ex.answer[0] == value
    else:
        assert ex.slots.get(what, (None,))[0] == value


def test_never_started_not_also_stopped(lex):
    ex = extract("pension kabhi nahi aayi", lex)
    assert [h.target.value for h in ex.hits if h.target.kind == "symptom"] == ["never_started"]


def test_khata_band_is_not_symptom_stopped(lex):
    ex = extract("bank wale bole aapka khata band ho gaya hai", lex)
    assert ex.symptom is None and ex.slots["account_closed"][0] == "yes"
    assert ("closed", "khata band ho gaya") in ex.bank_said or "closed" in [t for t, _ in ex.bank_said]


SLOTS = [
    ("Sirf meri", "others_affected", "no"),
    ("sirf meri hi", "others_affected", "no"),
    ("Haan, poore gaon ki", "others_affected", "yes"),
    ("han pure gaon ki ruki hai", "others_affected", "yes"),
    ("सिर्फ मेरी", "others_affected", "no"),
    ("Angootha nahi laga tha e-Mitra pe", "biometric_failed", "finger"),
    ("अंगूठा नहीं लगा था", "biometric_failed", "finger"),
    ("chehra scan nahi hua", "biometric_failed", "face"),
    ("Panchayat wale bole record mein mujhe mrit likh diya hai", "marked_dead_or_moved", "yes"),
    ("Maine naya khata khulwaya tha doosre bank mein", "account_changed", "yes"),
    ("haan, naya khata khulwaya", "account_changed", "yes"),
    ("Aadhaar aur passbook mein naam alag hai", "name_mismatch", "yes"),
    ("koshish ki thi, fail ho gayi", "lpg_auth_done", "tried_failed"),
    ("nahi, woh number band hai", "mobile_linked", "no"),
    ("ekyc nahi hua", "ekyc_done", "no"),
    ("life certificate nahi diya", "life_cert_done", "no"),
    ("jeevan praman ho gaya", "life_cert_done", "yes"),
    ("ज़मीन का रिकॉर्ड नहीं जुड़ा", "land_seeded", "no"),
    ("nahi, purana khata chalu hai", "account_closed", "no"),
]


@pytest.mark.parametrize("text,slot,value", SLOTS)
def test_slot_phrases(lex, text, slot, value):
    assert extract(text, lex, NOW).slots[slot][0] == value


BANK_SAID = [
    ("bank wale bole Aadhaar link karo", "aadhaar"),
    ("बैंक वाले बोले आधार लिंक करो", "aadhaar"),
    ("KYC bolte hain", "kyc"),
    ("kevaisi bolte hai", "kyc"),
    ("केवाईसी करवाओ बोले", "kyc"),
    ("NPCI mapper mein nahi hai", "npci"),
    ("account band bola", "closed"),
    ("naam galat hai bola", "name"),
]


@pytest.mark.parametrize("text,tag", BANK_SAID)
def test_bank_said(lex, text, tag):
    assert tag in [t for t, _ in extract(text, lex).bank_said]


ANSWERS = [
    ("Haan", "yes"), ("haan ji, sahi hai", "yes"), ("जी हां", "yes"), ("bilkul", "yes"),
    ("Nahi", "no"), ("nahin", "no"), ("नहीं", "no"), ("ji nahi", "no"), ("galat hai", "no"),
    ("Pata nahi", "unknown"), ("pata nai", "unknown"), ("पता नहीं", "unknown"),
    ("Nahi pata, shayad nahi", "unknown"), ("maloom nahi", "unknown"),
]


@pytest.mark.parametrize("text,ans", ANSWERS)
def test_answers(lex, text, ans):
    assert extract(text, lex).answer[0] == ans


def test_hedged_answer_lower_confidence(lex):
    ex = extract("shayad nahi", lex)
    assert ex.answer[0] == "no" and ex.answer[1] < 0.8


CONTROLS = [
    ("dobara", "repeat"), ("Dobara boliye", "repeat"), ("phir se", "repeat"), ("फिर से बोलिए", "repeat"),
    ("wapas", "back"), ("peeche jao", "back"), ("पीछे", "back"),
    ("shuru se", "restart"), ("naya shuru karo", "restart"), ("शुरू से", "restart"),
    ("english mein boliye", "lang_en"), ("hindi mein", "lang_hi"), ("chhodiye", "skip"),
]


@pytest.mark.parametrize("text,ctrl", CONTROLS)
def test_controls_whole_utterance(lex, text, ctrl):
    assert extract(text, lex).control == ctrl


@pytest.mark.parametrize("text", [
    "shuru se hi nahi aayi", "paisa wapas chala gaya", "dobara KYC bola", "phir se band ho gayi pension",
])
def test_controls_not_inside_stories(lex, text):
    assert extract(text, lex).control is None


@pytest.mark.parametrize("text,tag", [
    ("Mera ration card nahi ban raha", "ration"), ("Mujhe naukri chahiye, koi kaam dila do", "job"),
    ("राशन नहीं मिल रहा", "ration"), ("zameen ka jhagda hai", "land_dispute"), ("loan chahiye", "loan"),
])
def test_out_of_scope(lex, text, tag):
    ex = extract(text, lex)
    assert ex.out_of_scope == tag and ex.scheme is None


@pytest.mark.parametrize("text", ["Aaj mausam kaisa rahega?", "Cricket ka score kya hua?"])
def test_off_topic(lex, text):
    ex = extract(text, lex)
    assert ex.off_topic and not ex.has_facts


@pytest.mark.parametrize("text,code", [
    ("Main Odisha se hoon, teen mahine se pension nahi aayi", "odisha"),
    ("mai odisa se hu, tin mahine se pension nahi aai", "odisha"),
    ("मैं ओडिशा से हूं", "odisha"), ("Rajasthan mein rehti hoon", "rajasthan"),
    ("uttar pradesh se hoon", "uttar_pradesh"),
])
def test_state_names(lex, text, code):
    assert extract(text, lex).state_code == code


def test_bank_names_and_previous_bank(lex):
    ex = extract("SBI mein khata hai", lex)
    assert ex.banks == ["State Bank of India"]
    ex = extract("pehle PNB mein khata tha, ab SBI mein naya khata khulwaya", lex)
    assert ex.banks == ["Punjab National Bank", "State Bank of India"]
    assert ex.previous_bank == "Punjab National Bank"
    assert extract("Punjab National Bank mein khata", lex).state_code is None


def test_two_problems(lex):
    ex = extract("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi", lex)
    assert [s for s, _, _ in ex.schemes] == ["pension_unknown", "lpg"]
    assert ex.symptom[0] == "stopped"


def test_since_and_markers(lex):
    ex = extract("mera aadhaar [REDACTED_LAST4:5610] hai, teen mahine se pension nahi aayi", lex, NOW)
    assert ex.since_months == 3


def test_question_phrases_only_in_context(lex):
    assert extract("haan band ho gaya", lex, question="account_closed").qslot[0] == "yes"
    ex = extract("haan band ho gaya", lex)
    assert ex.qslot is None


def test_fuzzy_misspelling(lex):
    ex = extract("vidhava penshan nahi aayi", lex)
    assert ex.scheme[0] == "pension_widow"


def test_deterministic(lex):
    a = extract("Meri budhapa pension teen mahine se nahi aayi", lex, NOW)
    b = extract("Meri budhapa pension teen mahine se nahi aayi", lex, NOW)
    assert a == b
