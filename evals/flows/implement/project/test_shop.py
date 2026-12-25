from shop import price_with_vat


def test_vat_is_added():
    assert price_with_vat(100, 21) == 121
