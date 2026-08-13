# Insurance Contract UI Automation

Fills the contract-creation form via Selenium, verifying every field holds the
value it was given before the form is submitted. If any field is wrong, the run
stops and nothing is submitted.

## Status

The framework is built and tested. **The locators are placeholders** — they
point at guessed element IDs, not your real system, so the end-to-end test
cannot pass until you inspect the real form and correct them (see below).

## Setup

```bash
.venv/bin/pip install -r requirements.txt
cp .env.example .env      # then fill in BASE_URL, APP_USERNAME, APP_PASSWORD
```

## Running

```bash
.venv/bin/python -m pytest tests/test_normalizers.py   # no browser needed
.venv/bin/python -m pytest                             # full suite
```

## What to change when you can see the real form

Everything below is a placeholder. In rough order of importance:

1. **`pages/contract_form_page.py` → `FIELD_SPECS`** — the main one. Each entry
   maps one form field to one attribute of `ContractData`. Fix each locator,
   delete fields that don't exist, add ones that do, and set the right `kind`
   (`text` / `currency` / `date` / `select` / `checkbox`). Set `readonly=True`
   for fields the system calculates for you (e.g. an end date derived from the
   start date) — those get verified but not typed into.
2. **`pages/login_page.py`** — the three login locators and `POST_LOGIN_MARKER`,
   an element that only appears once login has succeeded.
3. **`ContractFormPage.FORM_PATH`** — the URL path to the form. If the form is
   reached by clicking through a menu instead, replace `navigate()` with those
   clicks.
4. **`pages/normalizers.py` → `DATE_ENTRY_FORMAT` / `DATE_READBACK_FORMATS`** —
   only if the real form is day-first (`DD/MM/YYYY`) or similar.
5. **`test_data/contract_data.py` → `SAMPLE_CONTRACT`** — the values to enter.
   Edit these before each run.

To find a locator: open the form in Chrome, press F12, right-click a field →
Inspect, and read its `id`. If fields have no stable `id`, use `By.NAME` or
`By.CSS_SELECTOR` instead.

## How the verification works

After setting each field, the value is read back out of the page and compared
to what was intended. The comparison is on *meaning*, not spelling — a premium
entered as `1200.00` and displayed as `$1,200.00` is a match, and a date typed
as `09/01/2026` that reads back as `2026-09-01` is a match. This matters: a
naive string comparison would report those correct fills as failures.

What still fails, correctly:

- a field that silently truncates input (a `maxlength` shorter than your value)
- a dropdown that didn't take the selection
- a date that landed as a different date
- a field that silently changed case

On failure the run raises `FieldAssertionError` naming the field with expected
vs. actual, saves a screenshot to `screenshots/`, and never reaches submit.

## Safety notes

- `.env` and `screenshots/` are gitignored. Screenshots of a filled contract
  form contain policyholder PII — treat those files as confidential.
- The suite **refuses to run unless `APP_ENV=staging`**. This is deliberate:
  creating real contracts is out of scope until the automation is trusted.
  Removing that guard in `config/settings.py` is a decision to make on purpose,
  not by accident.
- No credentials appear in logs or tracebacks (`Settings.__repr__` masks them),
  and the password field is never read back.

## Not built yet (deliberately)

Post-submit confirmation (checking a contract ID actually appears), UI
validation-message checks, multiple contract types, and reading contract data
from Excel/CSV. See `REQUIREMENTS.md`.
