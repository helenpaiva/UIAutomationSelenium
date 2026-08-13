# Design: Insurance Contract UI Automation — v1 Architecture

Based on `REQUIREMENTS.md`. Where an open question in that doc had no answer yet, a sensible default was chosen here and flagged in §10 — swap it out later if it turns out wrong.

## 1. Component Overview

```mermaid
flowchart LR
    subgraph TestLayer["Test Layer"]
        T["pytest test<br/>test_create_contract.py"]
    end
    subgraph Configuration
        ENV[".env"] --> CFG["Settings"]
    end
    subgraph PageObjects["Page Objects"]
        LP["LoginPage"]
        CP["ContractFormPage"]
        BP["BasePage<br/>fill-then-verify helpers"]
        NM["normalizers.py"]
        LP --> BP
        CP --> BP
        BP --> NM
    end
    D["conftest.py<br/>driver fixture<br/>screenshot-on-failure hook"]

    T --> LP
    T --> CP
    T --> D
    CFG --> T
    D --> WD["Selenium WebDriver"]
    WD --> BR["Chrome"]
    BR --> SYS["Insurance System<br/>staging"]
```

Sequence for the one v1 test:

```mermaid
sequenceDiagram
    participant Test
    participant LoginPage
    participant ContractFormPage
    participant Browser

    Test->>LoginPage: login(username, password)
    LoginPage->>Browser: fill + submit login form
    Browser-->>LoginPage: landing page loaded
    Test->>ContractFormPage: navigate()
    Test->>ContractFormPage: fill_contract(contract_data)
    loop each field
        ContractFormPage->>Browser: type/select value
        ContractFormPage->>Browser: read value back
        ContractFormPage-->>Test: raise FieldAssertionError if mismatch (stops here)
    end
    Test->>ContractFormPage: submit()
    Browser-->>Test: (v1.1: confirmation check)
```

## 2. Project Structure

```
UIAutomationSelenium/
├── .env.example
├── .gitignore
├── requirements.txt
├── pytest.ini
├── conftest.py                  # driver fixture, screenshot-on-failure hook
├── config/
│   └── settings.py              # loads .env, exposes Settings (base_url, username, password, env name)
├── pages/
│   ├── base_page.py             # BasePage: type_and_verify, select_and_verify, check_and_verify, waits
│   ├── login_page.py            # LoginPage(BasePage)
│   └── contract_form_page.py    # ContractFormPage(BasePage)
├── test_data/
│   └── contract_data.py         # ContractData dataclass + one hardcoded sample instance
├── tests/
│   └── test_create_contract.py  # the one v1 end-to-end test
└── screenshots/                 # gitignored; populated on assertion failure
```

## 3. Configuration & Secrets

- `.env` (gitignored) holds `BASE_URL`, `USERNAME`, `PASSWORD`, `APP_ENV=staging`.
- `.env.example` (committed) documents the required keys with blank/dummy values.
- `config/settings.py` loads `.env` via `python-dotenv` and exposes a `Settings` object. `APP_ENV` exists now so a later `production` value is a config change, not a rewrite — no production `.env` is created in v1.

## 4. Driver Management

- Chrome by default, via Selenium 4's built-in Selenium Manager (no `webdriver-manager` dependency needed).
- `conftest.py` defines a function-scoped `driver` fixture: creates the Chrome driver, `yield`s it, quits it on teardown regardless of pass/fail.

## 5. Page Object Design

**`BasePage`** — shared helpers every page object uses:
- `type_and_verify(locator, value, field_name)` — types into a field, reads `.get_attribute("value")` back, raises `FieldAssertionError` on mismatch.
- `select_and_verify(locator, visible_text, field_name)` — selects a dropdown option, verifies the selected option's visible text.
- `check_and_verify(locator, expected_state, field_name)` — sets a checkbox, verifies `.is_selected()` matches.
- `wait_for_element(locator, timeout)` — explicit-wait wrapper (no bare `time.sleep`).

**`LoginPage(BasePage)`**
- Locators: `username_input`, `password_input`, `login_button` (placeholders — real form not yet inspected).
- `login(username, password)` — fills credentials, submits, waits for the post-login landing element.

**`ContractFormPage(BasePage)`**
- Locators: the 9-field placeholder table from `REQUIREMENTS.md` §"Assumed Default Fields".
- `navigate()` — placeholder step for however the form is reached after login (direct URL, menu click, or button — unknown until inspected, see §10).
- `fill_contract(contract_data: ContractData)` — iterates the fields, calling `type_and_verify` / `select_and_verify` / `check_and_verify` per field type. Stops at the first `FieldAssertionError`.
- `submit()` — clicks the submit button. Only reached if `fill_contract` completed without raising.

## 6. Data Model

`test_data/contract_data.py` defines a `ContractData` dataclass mirroring the 9 placeholder fields (typed: `str`, `date`, `bool`, `Decimal` for premium). One sample instance is hardcoded there with example values — this **is** the "manually typed per run" mechanism: edit the instance's values directly before running.

## 7. Assertion & Failure Strategy

- `FieldAssertionError(AssertionError)` — custom exception carrying `field_name`, `expected`, `actual`, with a formatted `__str__` for a readable pytest failure message.
- Because it subclasses `AssertionError`, pytest reports it as a normal test failure — no special handling needed, and the "stop immediately, don't submit" requirement falls out naturally: a raised exception mid-`fill_contract` skips the remaining fields and `submit()` entirely.
- `conftest.py` implements the standard `pytest_runtest_makereport` hook: on failure, grabs `driver.save_screenshot()` into `screenshots/<test_name>_<timestamp>.png`, satisfying "capture enough context to debug."

## 8. Test Structure

`tests/test_create_contract.py`, one test:

```
def test_create_contract_with_valid_data(driver, settings):
    login_page = LoginPage(driver)
    login_page.login(settings.username, settings.password)

    contract_page = ContractFormPage(driver)
    contract_page.navigate()
    contract_page.fill_contract(sample_contract_data)
    contract_page.submit()
```
(Illustrative shape only — actual code comes from `/sc:implement`.)

## 9. Dependencies

`requirements.txt`: `selenium`, `pytest`, `python-dotenv`.

## 10. Defaults Chosen for Previously Open Questions

| Open question (from REQUIREMENTS.md) | Default chosen here | Revisit when |
|---|---|---|
| Screenshot on failure? | Yes, via `pytest_runtest_makereport` hook | Never really needs revisiting — cheap and standard |
| Browser/driver management | Chrome + Selenium Manager (no extra deps) | If staging requires Firefox/Edge |
| How manual data entry works | Hardcoded dataclass instance in `test_data/contract_data.py` | If batch/data-driven runs are added later (out of scope for v1) |
| Post-login landing / navigation to form | Modeled as a `ContractFormPage.navigate()` placeholder method — real steps unknown | As soon as the real form is inspected |
| Additional assertions (post-submit confirmation, etc.) | Deferred to v1.1 as in requirements; `submit()` has no confirmation check in v1 | When field echo-back is proven working |

Locators throughout are the same placeholders from `REQUIREMENTS.md` and will need correcting against the real DOM — this design's structure doesn't change when that happens, only the locator values.

## 11. Changes Made During Implementation

The design above was reviewed before building. Five things changed; the code is the source of truth where they differ.

| Change | Why |
|---|---|
| Added `pages/normalizers.py`; `type_and_verify` takes a normalizer | **The significant one.** The design specified exact string comparison of the typed value against the read-back value. At least 4 of the 9 fields would fail that on a *correct* fill — a premium typed as `1200` reads back `$1,200.00`, a date typed `01/15/2026` reads back `2026-01-15`. As designed, the tool would have halted constantly on correctly-filled forms. Normalizers compare meaning, not spelling. |
| `type_date_and_verify` detects native `<input type="date">` and sets it via JS | Found by running the page objects against a mock form: `send_keys` on a native date input scrambles the digits across segments and fails outright in headless Chrome. Verified: JS-set with dispatched `input`/`change` events works. Plain text fields still use real typing. |
| Env vars renamed `USERNAME`/`PASSWORD` → `APP_USERNAME`/`APP_PASSWORD`, and `load_dotenv(override=True)` | `USERNAME` is a built-in Windows environment variable, and `python-dotenv` does **not** override already-set variables by default. On a Windows machine the `.env` value would have been silently ignored in favour of the OS username. |
| `LoginPage.open(base_url)`, `ContractFormPage.navigate(base_url)` | The design had page objects constructed with only `driver`, and nothing ever called `driver.get()` — no component was responsible for opening the base URL. |
| Added `APP_ENV != staging` hard refusal, and `Settings.__repr__` credential masking | Requirements scope v1 to staging; a guard makes that structural rather than a convention. Masking keeps credentials out of pytest tracebacks. |

Also added beyond the design: `pages/normalizers.py`, `pages/exceptions.py`, `tests/test_normalizers.py` (28 unit tests, no browser required), and `README.md`.

## Next Step

Implementation is complete against placeholder locators. Once the real form can be inspected, correct `FIELD_SPECS` in `pages/contract_form_page.py` and the login locators — see README.md for the full list of what to change.
