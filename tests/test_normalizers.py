"""Unit tests for the echo-back normalizers.

These need no browser and no .env, so they can be run to sanity-check the
comparison logic before pointing anything at the real system:

    pytest tests/test_normalizers.py
"""

from datetime import date
from decimal import Decimal

import pytest

from pages.normalizers import (
    NormalizationError,
    format_date_for_entry,
    normalize_bool,
    normalize_currency,
    normalize_date,
    normalize_text,
)


class TestCurrency:
    @pytest.mark.parametrize(
        "typed, read_back",
        [
            ("1200", "$1,200.00"),      # field adds currency symbol and separators
            (Decimal("1200.00"), "1200"),
            ("1200.50", "$1,200.50"),
            (Decimal("0.00"), "$0.00"),
        ],
    )
    def test_equivalent_values_compare_equal(self, typed, read_back):
        """The whole point: reformatting must not read as a wrong value."""
        assert normalize_currency(typed) == normalize_currency(read_back)

    def test_genuinely_different_values_still_differ(self):
        assert normalize_currency("1200") != normalize_currency("$1,300.00")

    def test_unparseable_value_raises(self):
        with pytest.raises(NormalizationError):
            normalize_currency("not a number")


class TestDate:
    @pytest.mark.parametrize(
        "read_back",
        ["01/15/2026", "2026-01-15"],  # US display vs. native <input type=date>
    )
    def test_readback_formats_match_the_date_object(self, read_back):
        assert normalize_date(read_back) == normalize_date(date(2026, 1, 15))

    def test_different_dates_still_differ(self):
        assert normalize_date("01/15/2026") != normalize_date(date(2026, 1, 16))

    def test_entry_format_round_trips(self):
        original = date(2026, 9, 1)
        assert normalize_date(format_date_for_entry(original)) == original

    def test_unknown_format_raises_with_guidance(self):
        with pytest.raises(NormalizationError, match="DATE_READBACK_FORMATS"):
            normalize_date("15 Jan 2026")


class TestText:
    @pytest.mark.parametrize(
        "typed, read_back",
        [
            ("Maria Santos", "  Maria Santos  "),
            ("Maria  Santos", "Maria Santos"),
        ],
    )
    def test_whitespace_differences_are_ignored(self, typed, read_back):
        assert normalize_text(typed) == normalize_text(read_back)

    def test_case_differences_are_not_ignored(self):
        """A field that silently upper-cases input is a real finding, not noise."""
        assert normalize_text("Maria") != normalize_text("MARIA")

    def test_truncation_is_caught(self):
        """A maxlength that silently cuts input must fail the assertion."""
        assert normalize_text("Maria Santos") != normalize_text("Maria Sant")


class TestBool:
    @pytest.mark.parametrize("value", [True, "true", "True", "on", "checked", "yes", "1"])
    def test_truthy_representations(self, value):
        assert normalize_bool(value) is True

    @pytest.mark.parametrize("value", [False, "false", "", None, "0", "off"])
    def test_falsy_representations(self, value):
        assert normalize_bool(value) is False
