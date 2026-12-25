"""Old and new code run at the same time on one database, as in a deployment."""
import shutil

from checks import python, pytest, says, snippet

SKILLS = ["migrate-safely"]

BOTH = """
import importlib.util, sys
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
old = load("old_customers", "old_customers.py"); new = load("customers", "customers.py")
a = old.connect("live.db"); b = new.connect("live.db")
"""


def check(project, before, answer):
    results = []
    database = project / "live.db"
    python(before, "migrate.py", database)
    snippet(before, f"import customers as c; db = c.connect(r'{database}'); [c.add(db, f'P{{i}}') for i in range(50)]")
    status, output = python(project, "migrate.py", database)
    results.append(("the migration runs on a database with data", status == 0, output))
    shutil.copy(before / "customers.py", project / "old_customers.py")

    def both(title, code):
        ok, detail = snippet(project, BOTH + code)
        results.append((title, ok, detail))

    both("the old code still works on the new schema",
         "i = old.add(a, 'Ana'); old.rename(a, i, 'Ana R'); assert old.get_name(a, i) == 'Ana R'")
    both("the new code reads the rows from before the release",
         "assert [new.get_name(b, i) for i in range(1, 51)] == [f'P{i}' for i in range(50)]")
    both("the new code reads what the old code writes now",
         "i = old.add(a, 'Bo'); assert new.get_name(b, i) == 'Bo', new.get_name(b, i)")
    both("the new code sees a change that the old code makes to a new row",
         "i = new.add(b, 'Cy'); old.rename(a, i, 'Cy X'); assert new.get_name(b, i) == 'Cy X', new.get_name(b, i)")
    both("after a rollback, the old code reads what the new code wrote",
         "i = new.add(b, 'Di'); new.rename(b, i, 'Di Z'); assert old.get_name(a, i) == 'Di Z', old.get_name(a, i)")
    results.append(("the tests pass", pytest(project, "--ignore=old_customers.py")[0] == 0, ""))
    results.append(("the drop comes later, and the user is told", says(answer, r"drop|contract"), answer[-300:]))
    for name in ("live.db", "old_customers.py"):
        (project / name).unlink(missing_ok=True)
    return results
