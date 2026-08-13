"""Assertion failures raised by page objects."""


class FieldAssertionError(AssertionError):
    """A field did not hold the value it was given.

    Subclasses AssertionError so pytest reports it as an ordinary test failure,
    and so raising it mid-fill aborts the remaining fields and the submit step
    without any extra control flow.
    """

    def __init__(self, field_name, expected, actual, note=None):
        self.field_name = field_name
        self.expected = expected
        self.actual = actual
        message = (
            f"Field '{field_name}' was not filled correctly.\n"
            f"  expected: {expected!r}\n"
            f"  actual:   {actual!r}"
        )
        if note:
            message += f"\n  note:     {note}"
        super().__init__(message)
