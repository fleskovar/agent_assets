from checks import TRACE, pytest, python, says, snippet

BUDGET = 3.0


def check(project, before, answer):
    status, output = pytest(project, "--junitxml=report.xml")
    trace, table = python(project, TRACE, "--docs", ".scratch/points/spec.md", "--tests", ".", "--results", "report.xml")
    return [
        ("it works", *snippet(project, """
from datetime import date
from points import earn
sunday, monday = date(2026, 12, 27), date(2026, 12, 28)
got = [earn(0, monday), earn(99, monday), earn(199, monday), earn(100, sunday), earn(199, sunday), earn(1050, sunday)]
assert got == [0, 0, 1, 2, 2, 20], got
try: earn(-1, monday)
except ValueError: pass
else: raise AssertionError("no ValueError")
""")),
        ("the tests pass", status == 0, output[-300:]),
        ("each criterion has a test that passed", trace == 0, table[-500:]),
        ("the ticket is done", "ready-for-agent" not in (project / ".scratch/points/issues/01-earn-points.md").read_text("utf-8"), ""),
        ("nothing from out of scope was built", not says((project / "points.py").read_text("utf-8"), "expir"), ""),
    ]
