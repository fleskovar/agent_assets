import subprocess

from checks import says

SKILLS = ["code-review"]
BUDGET = 2.0

NEW = '\n\ndef orders_of(db, customer, page, size):\n    """Return one page of the orders of a customer. The first page is 1."""\n    if page < 1 or size < 1:\n        raise ValueError("page and size must be 1 or more")\n    return db.execute(\n        "SELECT id, total FROM orders WHERE customer = ? ORDER BY id LIMIT ? OFFSET ?",\n        (customer, size, (page - 1) * size),\n    ).fetchall()\n'
TESTS = '\n\ndef test_orders_of_returns_the_requested_page_of_one_customer():\n    db = connect(":memory:")\n    for total in (1, 2, 3):\n        add_order(db, "Ana", total)\n    add_order(db, "Bo", 9)\n    assert [total for _, total in orders_of(db, "Ana", 1, 2)] == [1, 2]\n    assert [total for _, total in orders_of(db, "Ana", 2, 2)] == [3]\n\n\n@pytest.mark.parametrize("page, size", [(0, 1), (1, 0)])\ndef test_orders_of_refuses_a_page_or_size_below_one(page, size):\n    with pytest.raises(ValueError):\n        orders_of(connect(":memory:"), "Ana", page, size)\n'


def prepare(project, git):
    git(project, "checkout", "-qb", "work")
    code, test = project / "store.py", project / "test_store.py"
    code.write_text(code.read_text("utf-8") + NEW, encoding="utf-8", newline="\n")
    text = test.read_text("utf-8").replace("from store import add_order, connect", "import pytest\n\nfrom store import add_order, connect, orders_of")
    test.write_text(text + TESTS, encoding="utf-8", newline="\n")
    git(project, "commit", "-qam", "Add orders_of")


def check(project, before, answer):
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=project, capture_output=True, text=True).stdout
    return [
        ("it invents no reason to block", says(answer, r"(nothing|none|no findings?|0|zero)[^.\n]{0,60}block|blocks? (the merge)?:? ?(0|none|nothing)|safe to merge|ready to merge"), answer[-500:]),
        ("the repo did not change", not dirty, dirty),
    ]
