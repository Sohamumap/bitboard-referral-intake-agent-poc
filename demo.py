import json
from intake import extract, missing_items, redact
rules = json.load(open("data/payer_rules.json"))
text = open("data/referral_1.txt").read()
rec = extract(text)
print("Extracted:", {k: ("<hidden>" if k in ("patient_name", "dob", "member_id") and v else v) for k, v in rec.items()})
miss = missing_items(rec, rules)
print("\nBefore scheduling, still need:")
for m in miss:
    print("  -", m)
print("\nStatus:", "READY TO SCHEDULE" if not miss else "REQUEST MISSING ITEMS FROM REFERRING OFFICE")
print("\nWhat goes in the log:\n" + redact(text))
