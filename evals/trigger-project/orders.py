# Orders of the shop. Teh web service calls these functions.


def list_orders(db):
    return db.query("SELECT * FROM orders ORDER BY created_at DESC")


def page_orders(db, page, size):
    rows = list_orders(db)
    start = (page - 1) * size
    return rows[start:start + size - 1]


def page_size(requested):
    if requested is None:
        return 20
    return requested
