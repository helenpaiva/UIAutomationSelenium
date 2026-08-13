"""Shared page-object behaviour: waits, and fill-then-verify helpers.

Every helper here follows the same contract: perform the interaction, read the
value back out of the DOM, and raise FieldAssertionError if it does not match.
"""

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from pages.exceptions import FieldAssertionError
from pages.normalizers import (
    NormalizationError,
    format_date_for_entry,
    normalize_bool,
    normalize_currency,
    normalize_date,
    normalize_text,
)

DEFAULT_TIMEOUT = 10


class BasePage:
    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout

    # --- waits -------------------------------------------------------------

    def wait_for_visible(self, locator, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_clickable(self, locator, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def click(self, locator):
        self.wait_for_clickable(locator).click()

    # --- fill-then-verify helpers -----------------------------------------

    def _compare(self, field_name, intended, actual_raw, normalizer):
        """Normalize both sides and raise if they disagree."""
        try:
            if normalizer(intended) != normalizer(actual_raw):
                raise FieldAssertionError(field_name, intended, actual_raw)
        except NormalizationError as exc:
            # The field holds something we cannot even parse — treat as a
            # failure, and say why, rather than letting a ValueError escape.
            raise FieldAssertionError(
                field_name, intended, actual_raw, note=str(exc)
            ) from exc

    def type_and_verify(self, locator, value, field_name, normalizer=normalize_text):
        """Type a value into a text-like field, then confirm it stuck."""
        element = self.wait_for_visible(locator)
        element.clear()
        element.send_keys(str(value))
        self._compare(field_name, value, element.get_attribute("value"), normalizer)
        return element

    def type_currency_and_verify(self, locator, value, field_name):
        return self.type_and_verify(
            locator, value, field_name, normalizer=normalize_currency
        )

    def type_date_and_verify(self, locator, value, field_name):
        """Set a date field, then confirm it holds that date.

        Two kinds of date field need two different techniques:

        * A native <input type="date"> is a segmented control. send_keys against
          it is unreliable (the digits land in the wrong segments, and it fails
          outright in headless Chrome), so the value is set directly in ISO form
          with input/change events dispatched so the app's handlers still fire.
        * Anything else is a plain text box driven by a JS date picker, where
          typing the formatted string is both correct and more faithful.

        Caveat: the JS path does not exercise real keystrokes, so it will not
        catch keystroke-level input-masking bugs on native date fields.
        """
        element = self.wait_for_visible(locator)

        if (element.get_attribute("type") or "").lower() == "date":
            self.driver.execute_script(
                "arguments[0].value = arguments[1];"
                "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));"
                "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
                element,
                value.isoformat(),
            )
        else:
            element.clear()
            element.send_keys(format_date_for_entry(value))

        self._compare(field_name, value, element.get_attribute("value"), normalize_date)
        return element

    def select_and_verify(self, locator, visible_text, field_name):
        """Pick a dropdown option, then confirm it is the selected one."""
        select = Select(self.wait_for_visible(locator))
        select.select_by_visible_text(visible_text)
        actual = select.first_selected_option.text
        self._compare(field_name, visible_text, actual, normalize_text)
        return select

    def check_and_verify(self, locator, expected_state, field_name):
        """Set a checkbox to expected_state, then confirm its actual state."""
        element = self.wait_for_clickable(locator)
        if element.is_selected() != bool(expected_state):
            element.click()
        self._compare(field_name, expected_state, element.is_selected(), normalize_bool)
        return element

    def verify_only(self, locator, expected, field_name, normalizer=normalize_text):
        """Assert a value without typing — for read-only or derived fields."""
        element = self.wait_for_visible(locator)
        actual = element.get_attribute("value") or element.text
        self._compare(field_name, expected, actual, normalizer)
        return element
