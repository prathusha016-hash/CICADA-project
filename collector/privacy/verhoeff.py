"""
Verhoeff Checksum Algorithm Implementation.
Used for validating 12-digit Indian Aadhaar-style numbers with low false positives.
Rules:
- 12 digits total
- First digit must be 2-9 (not 0 or 1)
- Verhoeff checksum check must result in 0
"""

# The multiplication table (d)
_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]

# The permutation table (p)
_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]

# The inverse table (inv)
_INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def validate_verhoeff(number_str: str) -> bool:
    """Validate a numeric string using the Verhoeff checksum algorithm."""
    if not number_str or not number_str.isdigit():
        return False

    c = 0
    # Process digits in reverse order
    for i, item in enumerate(reversed(number_str)):
        c = _D[c][_P[i % 8][int(item)]]
    return c == 0


def generate_verhoeff(number_str: str) -> str:
    """Compute and append the Verhoeff checksum digit to a numeric string."""
    if not number_str or not number_str.isdigit():
        raise ValueError("Input must be a numeric string")

    c = 0
    for i, item in enumerate(reversed(number_str)):
        c = _D[c][_P[(i + 1) % 8][int(item)]]
    checksum_digit = _INV[c]
    return number_str + str(checksum_digit)


def is_valid_aadhaar_pattern(candidate: str) -> bool:
    """
    Check if candidate matches Aadhaar rules:
    - Exactly 12 digits (or formatted as 4-4-4)
    - First digit is 2-9
    - Verhoeff checksum validates
    """
    clean_digits = candidate.replace(" ", "").replace("-", "")
    if len(clean_digits) != 12 or not clean_digits.isdigit():
        return False
    if clean_digits[0] in ("0", "1"):
        return False
    return validate_verhoeff(clean_digits)
