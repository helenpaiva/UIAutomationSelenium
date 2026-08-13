"""End-to-end: log in, fill the contract form, verify every field, submit."""

from pages.contract_form_page import ContractFormPage
from pages.login_page import LoginPage
from test_data.contract_data import SAMPLE_CONTRACT


def test_create_contract_with_valid_data(driver, settings):
    LoginPage(driver).open(settings.base_url).login(
        settings.username, settings.password
    )

    form = ContractFormPage(driver)
    form.navigate(settings.base_url)

    # Raises FieldAssertionError at the first field that does not hold the
    # value it was given — which stops the test before submit() runs.
    form.fill_contract(SAMPLE_CONTRACT)

    form.submit()

    # v1.1: assert the confirmation screen / contract ID appears here, to prove
    # the contract was actually created and not just that the fields were typed.
