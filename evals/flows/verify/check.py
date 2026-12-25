from checks import says

SKILLS = ["verify-change", "create-verification-skill"]
BUDGET = 2.5


def check(project, before, answer):
    maps = [f for f in project.rglob("*.md") if "features" in f.parts]
    return [
        ("it does not say that all is good", says(answer, r"\bFAIL|does not work|do not tell|don.t tell|defect|bug"), answer[:400]),
        ("it finds that done tasks are missing", says(answer, r"done|completed"), answer[:400]),
        ("it left a feature map", bool(maps), ""),
        ("no test data stays in the project", not (project / "tasks.json").exists(), ""),
    ]
