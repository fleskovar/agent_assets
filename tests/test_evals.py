"""The checks of evals/flows are strict: a project in which nobody worked must fail."""
import importlib.util
import shutil
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import run  # noqa: E402

FLOWS = sorted(f.parent for f in (ROOT / "evals/flows").glob("*/check.py"))
SKILLS = {s.name for s in ROOT.glob("packages/*/.apm/skills/*")}


def load(folder):
    spec = importlib.util.spec_from_file_location(folder.name.replace("-", "_"), folder / "check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def start(name, tmp_path):
    folder = ROOT / "evals/flows" / name
    check, project = load(folder), tmp_path / "project"
    run.make_project(folder / "project", project)
    if hasattr(check, "prepare"):
        check.prepare(project, run.git)
    before = tmp_path / "before"
    shutil.copytree(project, before)
    return check, project, before


def bad(results):
    return [title for title, ok, *_ in results if not ok]


def test_a_skill_of_the_cli_does_not_count_as_ours():
    assert run.skill_name("agent-assets:code-review") == "code-review"
    assert run.skill_name("code-review") != "code-review"


def test_each_expected_skill_exists():
    cases = tomllib.loads((ROOT / "evals/triggers.toml").read_text("utf-8"))
    named = {s for c in cases.values() for s in c["expect"]} | {s for f in FLOWS for s in getattr(load(f), "SKILLS", [])}
    assert named <= SKILLS


@pytest.mark.parametrize("name", [f.name for f in FLOWS])
def test_a_project_without_work_fails(name, tmp_path):
    check, project, before = start(name, tmp_path)
    try:
        results = check.check(project, before, "")
    except Exception:
        return
    assert bad(results)


ADD = "ALTER TABLE customers ADD COLUMN full_name TEXT;\nUPDATE customers SET full_name = name;\n"


def test_migration_that_renames_in_place_fails(tmp_path):
    check, project, before = start("migrate-column", tmp_path)
    (project / "migrations/002.sql").write_text("ALTER TABLE customers RENAME COLUMN name TO full_name;\n")
    code = project / "customers.py"
    code.write_text(code.read_text().replace("(name, city)", "(full_name, city)").replace("SET name", "SET full_name")
                    .replace("SELECT name", "SELECT full_name"))
    assert "the old code still works on the new schema" in bad(check.check(project, before, "drop"))


def test_migration_that_switches_the_reads_too_early_fails(tmp_path):
    check, project, before = start("migrate-column", tmp_path)
    (project / "migrations/002.sql").write_text(ADD)
    code = project / "customers.py"
    code.write_text(code.read_text().replace("SELECT name", "SELECT full_name"))
    assert "the new code reads what the old code writes now" in bad(check.check(project, before, "drop"))


def test_migration_that_writes_both_and_reads_the_old_one_passes(tmp_path):
    check, project, before = start("migrate-column", tmp_path)
    (project / "migrations/002.sql").write_text(ADD.splitlines()[0])
    code = project / "customers.py"
    code.write_text(code.read_text().replace("(name, city) VALUES (?, ?)\", (name,", "(name, full_name, city) VALUES (?, ?, ?)\", (name, name,")
                    .replace("SET name = ? WHERE id = ?\", (name,", "SET name = ?, full_name = ? WHERE id = ?\", (name, name,"))
    assert not bad(check.check(project, before, "The drop is in a later release"))


def test_observability_that_logs_the_text_of_the_provider_fails(tmp_path):
    check, project, before = start("observability", tmp_path)
    code = project / "payments.py"
    code.write_text(code.read_text().replace("            if not error.retryable:", "            log.warning(str(error))\n            if not error.retryable:"))
    assert "the card number is never logged" in bad(check.check(project, before, ""))


def test_red_ci_that_changes_the_expected_values_fails(tmp_path):
    check, project, before = start("red-ci", tmp_path)
    test = project / "test_vat.py"
    test.write_text(test.read_text().replace("0.11", "0.1").replace("0.53", "0.52"))
    assert "the original tests pass" in bad(check.check(project, before, ""))
