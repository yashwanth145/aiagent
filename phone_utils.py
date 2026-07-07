"""Indian phone number validation and normalization."""

import re

# Indian mobile: 10 digits starting with 6-9; landlines vary by STD code.
_MOBILE_PATTERN = re.compile(r"^[6-9]\d{9}$")
_DIGITS_ONLY = re.compile(r"\D")


def extract_digits(phone: str) -> str:
    return _DIGITS_ONLY.sub("", phone or "")


def normalize_indian_phone(phone: str) -> str | None:
    """Return a normalized +91XXXXXXXXXX phone or None if invalid."""
    if not phone or not phone.strip():
        return None

    digits = extract_digits(phone)

    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]

    if len(digits) == 10 and _MOBILE_PATTERN.match(digits):
        return f"+91{digits}"

    # Landline: 8–11 digits after stripping country/leading zero.
    if 8 <= len(digits) <= 11:
        return f"+91{digits}"

    return None


def has_valid_phone(phone: str) -> bool:
    return normalize_indian_phone(phone) is not None
