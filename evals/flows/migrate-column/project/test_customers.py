from customers import add, connect, get_name, rename
from migrate import migrate


def test_a_renamed_customer_has_the_new_name(tmp_path):
    path = tmp_path / "shop.db"
    migrate(path)
    db = connect(path)
    customer = add(db, "Ana")
    rename(db, customer, "Ana Ruiz")
    assert get_name(db, customer) == "Ana Ruiz"
