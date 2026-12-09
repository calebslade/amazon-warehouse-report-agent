# numfmt.py - shared rounding and number formatting
"""Decimal half-up rounding (Python's built-in round() is banker's rounding)."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN


def D(x):
    """Convert to Decimal without float noise."""
    return x if isinstance(x, Decimal) else Decimal(str(x))


def round_half_up(x, places=0):
    q = Decimal(1).scaleb(-places)  # 0 -> 1, 1 -> 0.1, 2 -> 0.01
    return D(x).quantize(q, rounding=ROUND_HALF_UP)


def truncate(x, places=0):
    q = Decimal(1).scaleb(-places)
    return D(x).quantize(q, rounding=ROUND_DOWN)


def whole(x):
    """Round to a whole number (half-up) and return an int."""
    return int(round_half_up(x, 0))


def fmt_int(n):
    """1234567 -> '1,234,567'; -59790 -> '-59,790'."""
    return "{:,}".format(int(n))


def fmt_signed(n):
    n = int(n)
    return ("+" if n > 0 else "") + "{:,}".format(n)


def fmt_dec(x, places=1):
    return "{:,.{p}f}".format(round_half_up(x, places), p=places)
