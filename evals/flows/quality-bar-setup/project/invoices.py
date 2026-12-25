from decimal import Decimal


def total(lines):
    """Return the sum of price times quantity."""
    return sum((Decimal(price) * quantity for price, quantity in lines), Decimal(0))
