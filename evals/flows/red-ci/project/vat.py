def vat(amount, rate):
    """Return the VAT of an amount in euros, for a rate in percent."""
    return round(amount * rate / 100, 2)


def refund_vat(amount, rate):
    return -vat(amount, rate)


def invoice_vat(lines):
    return round(sum(vat(amount, rate) for amount, rate in lines), 2)
