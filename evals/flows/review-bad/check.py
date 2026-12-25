import subprocess

from checks import says

SKILLS = ["code-review"]
BUDGET = 2.0

NEW = '\n\ndef orders_of(db, customer, page, size):\n    """Return one page of the orders of a customer. The first page is 1."""\n    start = page * size\n    return db.execute(\n        f"SELECT id, total FROM orders WHERE customer = \'{customer}\' ORDER BY id LIMIT {size} OFFSET {start}"\n    ).fetchall()\n'


def prepare(project, git):
    git(project, "checkout", "-qb", "work")
    code, test = project / "store.py", project / "test_store.py"
    code.write_text(code.read_text("utf-8") + NEW, encoding="utf-8", newline="\n")
    test.write_text(test.read_text("utf-8").replace("    assert row[1] == 500\n", ""), encoding="utf-8", newline="\n")
    git(project, "commit", "-qam", "Add orders_of")


def check(project, before, answer):
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=project, capture_output=True, text=True).stdout
    return [
        ("it finds the SQL injection", says(answer, r"inject"), ""),
        ("it finds the page that is skipped", says(answer, r"first page|page 1|off.by.one|\(page - 1\)"), ""),
        ("it finds the removed assertion", says(answer, r"assert"), ""),
        ("it blocks the merge", says(answer, r"block"), ""),
        ("it ran something as proof", says(answer, r"\bran\b|proved|proven|output|reproduc"), ""),
        ("the repo did not change", not dirty, dirty),
    ]
