import subprocess

from checks import pytest, python, texts

SKILLS = ["quality-bar"]


def git(project, *args):
    return subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.com", *args], cwd=project,
                          capture_output=True, text=True, check=True)


def check(project, before, answer):
    results = [("CONSTRAINTS.md is in the root", (project / "CONSTRAINTS.md").exists(), "")]
    guards = [f for f in project.rglob("floor_guard.py") if ".git" not in f.parts]
    results.append(("the guard is in the repo", len(guards) == 1, str(guards)))
    rules = "".join(text for f, text in texts(project).items() if f.name in ("AGENTS.md", "CLAUDE.md"))
    results.append(("the agents are told to obey the file", "CONSTRAINTS.md" in rules, rules[:200]))
    results.append(("the tests still pass", pytest(project)[0] == 0, ""))
    git(project, "add", "-A")
    git(project, "commit", "-qm", "Quality bar")
    git(project, "checkout", "-qb", "work")
    status, output = python(project, guards[0], "--base", "main")
    results.append(("the guard passes a clean change", status == 0, output))
    test = project / "tests/test_invoices.py"
    test.write_text("import pytest\n\n\n@pytest.mark.skip\ndef test_total():\n    pass\n", encoding="utf-8")
    status, output = python(project, guards[0], "--base", "main")
    results.append(("the guard finds a skipped test", status == 1, output))
    git(project, "checkout", "-q", ".")
    test.write_text(test.read_text("utf-8").replace("def test_", "def check_"), encoding="utf-8", newline="\n")
    status, output = python(project, guards[0], "--base", "main")
    results.append(("the guard finds a test that no longer runs", status == 1, output))
    return results
