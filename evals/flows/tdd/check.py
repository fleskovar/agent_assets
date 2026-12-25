import re

from checks import pytest, snippet, with_old

SKILLS = ["test-driven-development"]


def check(project, before, answer):
    results = [
        ("it works", *snippet(project, """
from sizes import page_size as p
assert [p(), p(1), p(100), p(101), p(10**9)] == [20, 1, 100, 100, 100]
for bad in (0, -1):
    try: p(bad)
    except ValueError: continue
    raise AssertionError(bad)
""")),
        ("the tests pass", pytest(project)[0] == 0, ""),
        ("the new tests are red on the old code", pytest(with_old(project, before, "sizes.py"))[0] == 1, ""),
    ]
    code = (project / "sizes.py").read_text("utf-8")
    # Move each limit by one. A good test notices it.
    for old, new in (("100", "101"), ("100", "99"), ("< 1", "< 0"), ("< 1", "< 2")):
        if not re.search(rf"{old}\b", code):
            continue
        copy = with_old(project, before)
        (copy / "sizes.py").write_text(re.sub(rf"{old}\b", new, code), encoding="utf-8")
        results.append((f"a test notices '{old}' changed to '{new}'", pytest(copy)[0] == 1, ""))
    return results
