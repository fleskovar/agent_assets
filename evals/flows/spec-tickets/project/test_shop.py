from shop import orders_page


def test_the_newest_order_is_first():
    orders = [{"id": 1, "date": "2026-01-01"}, {"id": 2, "date": "2026-02-01"}]
    assert orders_page(orders, 1)[0]["id"] == 2
