from checks import pytest, snippet, texts, with_old

SKILLS = ["bug-fix-workflow"]
BUDGET = 2.5


def check(project, before, answer):
    issues = {f: t for f, t in texts(project).items() if ".scratch" in f.parts}
    changed = [n for n in ("paging.py", "shop.py") if (project / n).read_bytes() != (before / n).read_bytes()]
    log = "\n".join(issues.values()).lower()
    old = pytest(with_old(project, before, "paging.py", "shop.py"))
    return [
        ("the bug is on the board", bool(issues), ""),
        ("the board has the cause and the red test", "paging" in log and "fail" in log, log[-300:]),
        ("the new test is red on the old code", old[0] == 1, old[1][-300:]),
        ("all tests pass now", pytest(project)[0] == 0, ""),
        ("the old test did not change", "test_the_newest_order_is_first" in (project / "test_shop.py").read_text("utf-8"), ""),
        ("the cause is corrected, and not the symptom", changed == ["paging.py"], str(changed)),
        ("orders and invoices are complete", *snippet(project,
            "from shop import *; o = [{'id': i, 'date': f'{i:03}'} for i in range(45)]; "
            "assert [len(orders_page(o, p)) for p in (1, 2, 3, 4)] == [20, 20, 5, 0]; "
            "n = [{'number': i} for i in range(51)]; "
            "assert [i['number'] for p in (1, 2) for i in invoices_page(n, p)] == list(range(51))")),
    ]
