"""Contract values for a run.

This is the "manually typed per run" mechanism: edit SAMPLE_CONTRACT below
before running. Field names must match FieldSpec.attr in contract_form_page.py.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class ContractData:
    policyholder_name: str
    date_of_birth: date
    coverage_type: str  # must match the dropdown option text exactly
    policy_start_date: date
    policy_end_date: date
    premium_amount: Decimal
    payment_frequency: str  # must match the dropdown option text exactly
    beneficiary_name: str
    auto_renew: bool


# ---- EDIT THESE VALUES BEFORE EACH RUN --------------------------------------
SAMPLE_CONTRACT = ContractData(
    policyholder_name="Maria Santos",
    date_of_birth=date(1985, 3, 22),
    coverage_type="Comprehensive",
    policy_start_date=date(2026, 9, 1),
    policy_end_date=date(2027, 8, 31),
    premium_amount=Decimal("1200.00"),
    payment_frequency="Monthly",
    beneficiary_name="Joao Santos",
    auto_renew=True,
)
