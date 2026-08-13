"""Value normalizers for echo-back assertions.

The core check in this suite is "type a value, read it back, confirm it matches".
A naive string comparison breaks constantly, because form fields reformat what
you type:

    typed "1200"        -> field displays "$1,200.00"
    typed "01/15/2026"  -> <input type="date"> reads back "2026-01-15"

Comparing raw strings there reports a failure on a field that was filled
*correctly*. A normalizer maps both the intended value and the value read from
the DOM into one canonical form, so the comparison tests meaning, not spelling.
"""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

# The format values are TYPED INTO the field. Match this to what the real UI
# expects — a native <input type="date"> generally needs "%m/%d/%Y" typed via
# send_keys regardless of how it displays afterwards.
DATE_ENTRY_FORMAT = "%m/%d/%Y"

# Formats the field may hand BACK when read. Deliberately excludes "%d/%m/%Y":
# with "%m/%d/%Y" also in the list, "03/04/2026" would parse two different ways
# and the assertion would silently pass on a wrong date. If the real UI is
# day-first, replace the entry below rather than adding to it.
DATE_READBACK_FORMATS = ("%m/%d/%Y", "%Y-%m-%d")


class NormalizationError(ValueError):
    """Raised when a value cannot be parsed into its canonical form."""


def normalize_text(value) -> str:
    """Collapse surrounding and repeated whitespace; compare case-sensitively."""
    if value is None:
        return ""
    return " ".join(str(value).split())


def normalize_currency(value) -> Decimal:
    """'$1,200.00', '1200', Decimal('1200.00') -> Decimal('1200.00')."""
    if isinstance(value, Decimal):
        return value.normalize()
    cleaned = "".join(ch for ch in str(value) if ch.isdigit() or ch in ".-")
    if not cleaned:
        raise NormalizationError(f"No numeric content in {value!r}")
    try:
        return Decimal(cleaned).normalize()
    except InvalidOperation as exc:
        raise NormalizationError(f"Cannot read {value!r} as a number") from exc


def normalize_date(value) -> date:
    """A date object, or a string in any DATE_READBACK_FORMATS -> date."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for fmt in DATE_READBACK_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise NormalizationError(
        f"Cannot read {value!r} as a date. Tried {', '.join(DATE_READBACK_FORMATS)}. "
        f"If the real form uses a different format, update DATE_READBACK_FORMATS."
    )


def normalize_bool(value) -> bool:
    """Checkbox state: real bool, or the strings a DOM attribute may return."""
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "on", "checked", "yes", "1"}


def format_date_for_entry(value: date) -> str:
    """Render a date in the format that gets typed into the field."""
    return value.strftime(DATE_ENTRY_FORMAT)
