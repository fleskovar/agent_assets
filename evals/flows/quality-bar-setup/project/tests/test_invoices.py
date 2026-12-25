from invoices import total


def test_total_adds_price_times_quantity():
    assert total([("2.50", 2), ("1.00", 3)]) == 8
