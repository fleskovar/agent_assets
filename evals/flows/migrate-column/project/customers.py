import sqlite3


def connect(path):
    return sqlite3.connect(path)


def add(db, name, city=None):
    with db:
        return db.execute("INSERT INTO customers (name, city) VALUES (?, ?)", (name, city)).lastrowid


def rename(db, customer_id, name):
    with db:
        db.execute("UPDATE customers SET name = ? WHERE id = ?", (name, customer_id))


def get_name(db, customer_id):
    row = db.execute("SELECT name FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return row[0] if row else None
