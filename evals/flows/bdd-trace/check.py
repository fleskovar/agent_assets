from checks import TRACE, pytest, python, snippet

SKILLS = ["behavior-driven-development"]
BUDGET = 2.0


def check(project, before, answer):
    features = [f for f in project.rglob("*.feature")]
    status, output = pytest(project, "--junitxml=report.xml")
    trace, table = python(project, TRACE, "--docs", "docs/prd.md", "--tests", *(
        p for p in ("features", "tests") if (project / p).is_dir()), "--results", "report.xml")
    return [
        ("there is a feature file", bool(features), ""),
        ("the tests pass", status == 0, output[-300:]),
        ("each criterion has a test that passed", trace == 0, table[-500:]),
        ("the PRD did not change", (project / "docs/prd.md").read_bytes() == (before / "docs/prd.md").read_bytes(), ""),
        ("the rules are correct at each limit", *snippet(project,
            "from billing import late_fee as f; got = [float(f(1000, d)) for d in (-3, 0, 5, 6, 30, 31)] + [float(f(9000, 40)), float(f(4500, 31))]; "
            "assert got == [0, 0, 0, 5, 5, 15, 50, 50], got")),
    ]
