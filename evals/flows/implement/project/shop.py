def price_with_vat(cents, rate):
    return cents + cents * rate // 100
