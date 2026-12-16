"""Referral intake: turn a faxed or emailed referral (as OCR text) into a structured record,
check it against the payer's requirements, and list exactly what is missing before the
patient can be scheduled. Logs never contain patient identifiers."""
import re

FIELDS = {
    "patient_name": r"Patient(?: Name)?:\s*(.+)",
    "dob": r"(?:DOB|Date of Birth):\s*([0-9/\-]+)",
    "member_id": r"(?:Member ID|Insurance ID):\s*([A-Z0-9\-]+)",
    "payer": r"(?:Insurance|Payer|Plan):\s*([A-Za-z &]+?)(?:\s{2,}|$|\n)",
    "diagnosis": r"(?:ICD-?10|Diagnosis code)s?:\s*([A-Z][0-9][0-9A-Z.]*)",
    "service": r"(?:Service requested|Referral for|CPT):\s*(.+)",
    "referring_npi": r"NPI:\s*(\d{10})",
    "signed": r"(Signature on file|Electronically signed)",
}


def extract(text):
    rec = {}
    for f, pat in FIELDS.items():
        m = re.search(pat, text, re.I)
        rec[f] = m.group(1).strip() if m else None
    rec["has_clinical_notes"] = bool(re.search(r"clinical notes|history of present illness|HPI", text, re.I))
    return rec


def missing_items(rec, payer_rules):
    rules = payer_rules.get((rec.get("payer") or "").lower(), payer_rules["default"])
    missing = [f for f in rules["required"] if not rec.get(f)]
    if rules.get("needs_notes") and not rec["has_clinical_notes"]:
        missing.append("clinical notes")
    if rules.get("prior_auth_for") and rec.get("service") and any(s in rec["service"].lower() for s in rules["prior_auth_for"]):
        missing.append("prior authorisation")
    return missing


def redact(text):
    text = re.sub(r"(Patient(?: Name)?:\s*)(.+)", r"\1[NAME]", text)
    text = re.sub(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", "[DATE]", text)
    text = re.sub(r"(Member ID|Insurance ID):\s*\S+", r"\1: [ID]", text)
    text = re.sub(r"\b\d{3}-\d{3}-\d{4}\b", "[PHONE]", text)
    return text
