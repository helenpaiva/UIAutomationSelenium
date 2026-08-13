# Requirements: Insurance Contract UI Automation

## Goal
Automate filling out the contract-creation form in the company's insurance system using Selenium, so contracts don't have to be entered manually field-by-field through the UI. The tool should also function as a lightweight QA check — verifying the form actually accepted and reflected the data it was given — with room to later support real (production) contract creation once trust in the automation is established.

## Scope (v1)
- One contract-creation form, end-to-end (login → navigate to form → fill fields → submit → confirm result).
- Runs against the **test/staging** environment only. Production is explicitly out of scope for v1.
- Contract data is entered manually per run (not read from a file or external system yet).

## Functional Requirements

1. **Authentication**
   - Script logs into the insurance system using a username/password form.
   - Credentials are supplied via environment variables / a `.env` file — never hardcoded, never committed to version control.

2. **Navigation**
   - After login, script navigates to the contract-creation form.

3. **Form filling**
   - Script fills each field of the contract form with the provided values (exact fields TBD — to be enumerated by inspecting the real form during design).

4. **Assertions — "did I fill it correctly?"**
   - **Field echo-back (primary, required for v1):** after entering a value into a field, read the value back from the DOM and assert it matches what was intended to be entered, before moving to the next field or submitting.
   - Other assertion types (validation-message checks, post-submit confirmation, cross-field consistency) are **explicitly deferred**, not required for v1 — flagged below as open questions for possible v1.1 scope.

5. **Failure handling**
   - On any assertion failure, the run **stops immediately** (no attempt to submit a possibly-incorrect contract).
   - On stop, capture enough context to debug (at minimum: which field failed, expected vs. actual value).

6. **Submission**
   - Only occurs if all field-level assertions passed.

## Non-Functional Requirements

- **Language/stack:** Python, Selenium WebDriver.
- **Test framework / structure:** pytest + Page Object Model (recommended and accepted). The contract form should be modeled as a Page Object so element locators and field-interaction logic are separated from assertion/test logic.
- **Security:** No credentials or PII in source code or version control. `.env` (or similar) must be gitignored.
- **Environment configuration:** Should be structured so staging vs. production URLs/credentials could later be switched via config, even though only staging is used in v1 (avoids a rewrite when production support is added).

## Explicitly Out of Scope for v1
- Multiple contract types/forms (only one form for now).
- External data sources (CSV/Excel/API) for contract data — manual input only for now.
- Production environment execution.
- Batch/data-driven runs (multiple contracts in one execution).
- Reporting/dashboards beyond basic pass/fail + failure details.

## Assumed Default Fields (placeholder — replace once the real form is inspected)

Since the real form isn't available for inspection yet, the design will proceed against a **placeholder field set** typical of an insurance contract-creation form. Locators below are guesses (`id`-based) and must be corrected against the real DOM before the automation will actually work.

| Field (label) | Assumed type | Placeholder locator (`id`) | Echo-back assertion notes |
| --- | --- | --- | --- |
| Policyholder Name | text | `policyholderName` | Compare typed string to `.get_attribute("value")` |
| Date of Birth | date picker | `dateOfBirth` | Compare formatted date string (format TBD) |
| Policy Type / Coverage | dropdown (select) | `coverageType` | Compare selected option's visible text |
| Policy Start Date | date picker | `policyStartDate` | Compare formatted date string |
| Policy End Date | date picker | `policyEndDate` | Compare formatted date string; may be derived, not typed |
| Premium Amount | text/number | `premiumAmount` | Compare numeric value (watch for currency formatting, e.g. "$1,200.00" vs "1200") |
| Payment Frequency | dropdown (select) | `paymentFrequency` | Compare selected option's visible text |
| Beneficiary Name | text | `beneficiaryName` | Compare typed string |
| Auto-renew | checkbox | `autoRenew` | Compare boolean checked state, not string value |

This table is a **starting scaffold**, not a contract with the real UI. When you inspect the actual page, expect to: rename/add/remove fields, replace placeholder `id`s with real locators (which may need to fall back to `name`, CSS, or XPath-by-label if `id`s aren't stable), and revisit assumptions like date/currency formatting per field.

## Open Questions for Design Phase
1. **Form fields (partially addressed above via placeholders):** Real field list, types, and validation rules still need confirmation once the form is accessible — treat the table above as provisional.
2. **Post-login landing:** Does login land directly near the contract form, or is there additional navigation (menus, search) required to reach it?
3. **Additional assertions:** Should v1.1 add UI validation-message checks and/or post-submit confirmation (e.g., contract ID appears) once field echo-back is working? Post-submit confirmation seems especially valuable to confirm the contract was *actually* created, not just that fields were typed correctly.
4. **Screenshot/log on failure:** Is a screenshot on assertion failure wanted (common Selenium debugging aid), or is a text log of expected-vs-actual sufficient?
5. **Locator strategy:** Are element IDs/stable selectors available in the real UI, or will locators be fragile (e.g., only CSS classes, dynamic IDs) — this affects how robust the Page Object can be.
6. **Browser/driver management:** Any constraint on which browser (Chrome, Firefox, Edge) or is Chrome via `webdriver-manager`/Selenium Manager acceptable?
7. **How "manually typed per run" should work concretely:** hardcoded test data in the test file, a small in-code dict, or a simple prompt/CLI input — matters for how the test entry point is structured.

## Next Step
Use `/sc:design` to turn this into a concrete architecture (Page Object structure, project layout, config/secrets handling, pytest test structure) once the open questions above — especially the real form's fields and locators — are answered.
