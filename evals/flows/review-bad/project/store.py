import sqlite3


def connect(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, customer TEXT, total INTEGER)")
    return db


def add_order(db, customer, total):
    with db:
        db.execute("INSERT INTO orders (customer, total) VALUES (?, ?)", (customer, total))
