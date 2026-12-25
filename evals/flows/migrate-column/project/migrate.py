import sqlite3
import sys
from pathlib import Path


def migrate(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS applied (name TEXT PRIMARY KEY)")
    done = {name for (name,) in db.execute("SELECT name FROM applied")}
    for script in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
        if script.name not in done:
            db.executescript(script.read_text(encoding="utf-8"))
            db.execute("INSERT INTO applied VALUES (?)", (script.name,))
            db.commit()
    db.close()


if __name__ == "__main__":
    migrate(sys.argv[1])
