# Referral intake agent with missing-item check

**An independent proof of concept for Bitboard, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Bitboard. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Bitboard builds AI agents for healthcare operations. Its public site gives only a short description, so I've assumed a focus on the administrative work around patient intake and referrals.

## The problem I think you face

Specialist practices still receive many referrals by fax and email. Staff have to read each one, key the details into the system, and work out what is missing for that patient's insurer, such as a signature, clinical notes or a prior authorisation. Incomplete referrals sit for days and patients wait. Any automation here also has to keep patient details out of logs.

## What this proof of concept does

- Extracts patient, insurer, diagnosis code, requested service, referring NPI and signature from OCR text of a referral.
- Applies per-payer rules to list exactly what is still missing, including payer-specific needs like clinical notes or prior authorisation for imaging.
- Returns either READY TO SCHEDULE or a precise list to request back from the referring office.
- Redacts names, dates, member ids and phone numbers before anything is logged.

## How it works

```mermaid
flowchart TD
    A[Fax or email referral] --> B[OCR to text]
    B --> C[Extract fields: patient, payer, ICD-10, service, NPI, signature]
    C --> D[Look up payer rules]
    D --> E{Anything missing?}
    E -->|no| F[READY TO SCHEDULE]
    E -->|yes| G[List: signature, notes, prior auth ...]
    G --> H[Draft request to referring office for staff review]
    B --> R[Redact PHI] --> L[(Logs)]
```

## Architecture

```mermaid
flowchart LR
    FAX[Fax / email inbox] --> OCR[OCR]
    OCR --> EX[intake.extract]
    EX --> MI[intake.missing_items]
    RULES[(Payer rules)] --> MI
    MI --> Q[Staff work queue]
    OCR --> RD[intake.redact] --> LOG[(Audit log)]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
Extracted: {'patient_name': '<hidden>', 'dob': '<hidden>', 'member_id': '<hidden>', 'payer': 'BluePeak Health', 'diagnosis': 'M54.5', 'service': 'MRI lumbar spine', 'referring_npi': '1234567890', 'signed': None, 'has_clinical_notes': False}

Before scheduling, still need:
  - signed
  - clinical notes
  - prior authorisation

Status: REQUEST MISSING ITEMS FROM REFERRING OFFICE

What goes in the log:
FAX FROM: Riverside Family Clinic   Phone: [PHONE]
Patient Name: [NAME]
DOB: [DATE]
Insurance: BluePeak Health   Member ID: [ID]
Diagnosis code: M54.5
Service requested: MRI lumbar spine
Referring provider NPI: 1234567890
```

## What's in the repo

| File | What it does |
|---|---|
| `intake.py` | Field extraction, payer rule check and PHI redaction |
| `data/payer_rules.json` | Made-up payer requirements |
| `data/referral_1.txt` | A made-up faxed referral with three gaps |
| `demo.py` | Processes the referral and prints what is missing and the redacted log line |
| `tests/` | Tests for complete, incomplete and payer-specific cases and redaction |

## What I inferred, and the limits

This one is mostly inferred: Bitboard's site gives very little detail, so I picked referral intake as a common, painful healthcare operations workflow. If your focus is different, I'd happily rebuild this around it. Every name, number and rule here is made up, and a real version would use an LLM extractor with these regex rules as a safety check.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
