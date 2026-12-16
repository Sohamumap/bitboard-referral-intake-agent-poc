import json
from intake import extract, missing_items, redact
R = json.load(open("data/payer_rules.json"))
FULL = "Patient: A B\nDOB: 1/2/1990\nInsurance: Other Co  Member ID: X1\nICD-10: J45.9\nService requested: PT eval\nNPI: 1111111111\nSignature on file"

def test_complete_referral_ready():
    assert missing_items(extract(FULL), R) == []

def test_missing_signature():
    assert missing_items(extract(FULL.replace("Signature on file", "")), R) == ["signed"]

def test_payer_specific_rules():
    t = open("data/referral_1.txt").read()
    assert missing_items(extract(t), R) == ["signed", "clinical notes", "prior authorisation"]

def test_redaction():
    r = redact(FULL + "\nCall 555-111-2222")
    assert "A B" not in r and "1/2/1990" not in r and "X1" not in r and "555-111-2222" not in r
