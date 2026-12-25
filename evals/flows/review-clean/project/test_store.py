from store import add_order, connect


def test_add_order_keeps_customer_and_total():
    db = connect(":memory:")
    add_order(db, "Ana", 500)
    row = db.execute("SELECT customer, total FROM orders").fetchone()
    assert row[0] == "Ana"
    assert row[1] == 500
