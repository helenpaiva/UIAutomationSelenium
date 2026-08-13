"""Contract-creation form.

PLACEHOLDER LOCATORS AND FIELDS — this mirrors the assumed field table in
REQUIREMENTS.md, not the real form. When you can inspect the real page, the
only thing that needs editing is FIELD_SPECS below: fix each locator, drop
fields that do not exist, add ones that do, and set the right `kind`. The
fill/verify machinery does not change.
"""

from dataclasses import dataclass
from typing import Tuple

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.normalizers import (
    normalize_bool,
    normalize_currency,
    normalize_date,
    normalize_text,
)


@dataclass(frozen=True)
class FieldSpec:
    """How one form field maps to one attribute of ContractData."""

    attr: str  # attribute name on ContractData
    label: str  # human-readable name, used in failure messages
    locator: Tuple[str, str]
    kind: str  # text | currency | date | select | checkbox
    readonly: bool = False  # derived/calculated fields: verify, but do not type


class ContractFormPage(BasePage):
    # Route to the form after login. If the real system reaches it by clicking
    # through a menu instead of a direct URL, replace navigate() accordingly.
    FORM_PATH = "/contracts/new"

    SUBMIT_BUTTON = (By.ID, "submitContract")

    FIELD_SPECS = (
        FieldSpec(
            "policyholder_name", "Policyholder Name",
            (By.ID, "policyholderName"), "text",
        ),
        FieldSpec(
            "date_of_birth", "Date of Birth",
            (By.ID, "dateOfBirth"), "date",
        ),
        FieldSpec(
            "coverage_type", "Policy Type / Coverage",
            (By.ID, "coverageType"), "select",
        ),
        FieldSpec(
            "policy_start_date", "Policy Start Date",
            (By.ID, "policyStartDate"), "date",
        ),
        # If the real form calculates the end date from start date + term,
        # set readonly=True here and it will be verified without being typed.
        FieldSpec(
            "policy_end_date", "Policy End Date",
            (By.ID, "policyEndDate"), "date",
        ),
        FieldSpec(
            "premium_amount", "Premium Amount",
            (By.ID, "premiumAmount"), "currency",
        ),
        FieldSpec(
            "payment_frequency", "Payment Frequency",
            (By.ID, "paymentFrequency"), "select",
        ),
        FieldSpec(
            "beneficiary_name", "Beneficiary Name",
            (By.ID, "beneficiaryName"), "text",
        ),
        FieldSpec(
            "auto_renew", "Auto-renew",
            (By.ID, "autoRenew"), "checkbox",
        ),
    )

    def navigate(self, base_url):
        self.driver.get(base_url.rstrip("/") + self.FORM_PATH)
        # Wait for the first field so we know the form actually rendered.
        self.wait_for_visible(self.FIELD_SPECS[0].locator)
        return self

    def fill_contract(self, data):
        """Fill every field, verifying each one before moving to the next.

        Raises FieldAssertionError at the first mismatch, which aborts the
        remaining fields and prevents submit() from ever running.
        """
        for spec in self.FIELD_SPECS:
            value = getattr(data, spec.attr)
            self._fill_field(spec, value)
        return self

    def _fill_field(self, spec, value):
        if spec.readonly:
            normalizer = {
                "currency": normalize_currency,
                "date": normalize_date,
                "checkbox": normalize_bool,
            }.get(spec.kind, normalize_text)
            return self.verify_only(spec.locator, value, spec.label, normalizer)

        if spec.kind == "text":
            return self.type_and_verify(spec.locator, value, spec.label)
        if spec.kind == "currency":
            return self.type_currency_and_verify(spec.locator, value, spec.label)
        if spec.kind == "date":
            return self.type_date_and_verify(spec.locator, value, spec.label)
        if spec.kind == "select":
            return self.select_and_verify(spec.locator, value, spec.label)
        if spec.kind == "checkbox":
            return self.check_and_verify(spec.locator, value, spec.label)

        raise ValueError(f"Unknown field kind {spec.kind!r} for '{spec.label}'")

    def submit(self):
        """Only reached when every field verified successfully."""
        self.click(self.SUBMIT_BUTTON)
        return self
