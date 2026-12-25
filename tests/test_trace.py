"""trace.py is red when a requirement has no proof, and green only when each one has it."""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (Path(__file__).parent.parent
          / "packages/dev-flow-testing/.apm/skills/behavior-driven-development/scripts/trace.py")
PRD = "# Fees\n\n- FR-001: Late fees\n  - FR-001.1: No fee in the grace period\n  - FR-001.2: A fee after it\n"


def case(name, inside=""):
    return f'<testcase name="{name}">{inside}</testcase>'


def report(*cases):
    return f'<testsuites><testsuite>{"".join(cases)}</testsuite></testsuites>'


def trx(name, outcome):
    return ('<TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010"><Results>'
            f'<UnitTestResult testName="{name}" outcome="{outcome}"/></Results></TestRun>')


@pytest.fixture
def trace(tmp_path):
    def run(docs, tests, results, extension="xml"):
        docs = docs if isinstance(docs, dict) else {"prd.md": docs}
        for name, text in {**docs, **{f"tests/{n}": t for n, t in tests.items()}}.items():
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text(text, encoding="utf-8")
        arguments = ["--docs", *docs, "--tests", "tests"]
        if results is not None:
            (tmp_path / f"r.{extension}").write_text(results, encoding="utf-8")
            arguments += ["--results", f"r.{extension}"]
        (tmp_path / "tests").mkdir(exist_ok=True)
        done = subprocess.run([sys.executable, SCRIPT, *arguments], cwd=tmp_path, capture_output=True, text=True,
                              encoding="utf-8")
        return done.returncode, done.stdout + done.stderr
    return run


def py(identifier, name):
    return f'@pytest.mark.req("{identifier}")\ndef test_{name}():\n    pass\n\n\n'


BOTH = {"test_a.py": py("FR-001.1", "grace") + py("FR-001.2", "fee")}


def test_green_when_each_criterion_has_a_test_that_passed(trace):
    assert trace(PRD, BOTH, report(case("test_grace"), case("test_fee")))[0] == 0


@pytest.mark.parametrize("tests, results, message", [
    ({"test_a.py": py("FR-001.1", "grace")}, [case("test_grace")], "NO TEST"),
    (BOTH, [case("test_grace"), case("test_fee", "<failure/>")], "FAILED"),
    (BOTH, [case("test_grace"), case("test_fee", "<skipped/>")], "SKIPPED"),
    (BOTH, [case("test_grace")], "NOT RUN"),
    (BOTH, [case("test_grace"), case("test_fee[1]"), case("test_fee[2]", "<failure/>")], "FAILED"),
    ({"test_a.py": BOTH["test_a.py"] + py("FR-009", "x")}, [case("test_grace"), case("test_fee"), case("test_x")], "FR-009 is not in"),
], ids=["no test", "failed", "skipped", "not run", "one example failed", "unknown id"])
def test_red_when_the_proof_is_missing(trace, tests, results, message):
    status, output = trace(PRD, tests, report(*results))
    assert status == 1
    assert message in output


@pytest.mark.parametrize("name, text, result", [
    ("a.feature", "Feature: F\n\n  @FR-001.1 @FR-001.2\n  Scenario: A late fee\n    Given x\n", case("test_a_late_fee")),
    ("a.test.ts", 'it("FR-001.1 FR-001.2 a late fee", () => {})\n', case("fees &gt; FR-001.1 FR-001.2 a late fee")),
    ("case1/README.md", "# Late\n\nRequirement: FR-001.1, FR-001.2\n", case("test_case[case1]")),
], ids=["gherkin", "typescript", "case folder"])
def test_each_test_format_can_name_a_requirement(trace, name, text, result):
    status, output = trace(PRD, {name: text}, report(result))
    assert status == 0, output


@pytest.mark.parametrize("outcome, status", [("Passed", 0), ("Failed", 1), ("NotExecuted", 1)])
def test_csharp_with_a_trx_report(trace, outcome, status):
    code = '[Trait("Req", "FR-001.1")]\n[Trait("Req", "FR-001.2")]\n[Fact]\npublic void LateFee() { }\n'
    assert trace(PRD, {"FeeTests.cs": code}, trx("Shop.FeeTests.LateFee", outcome), "trx")[0] == status


@pytest.mark.parametrize("name, text", [
    ("test_a.py", "# FR-001.1\n@pytest.mark.parametrize('x', [1])\ndef test_late():\n    pass\n\n\n# FR-001.2: the fee\ndef test_late_fee():\n    pass\n"),
    ("a.test.ts", '// FR-001.1, FR-001.2\nit("late", () => {})\n// FR-001.1\nit("late fee", () => {})\n'),
    ("test_fees.odin", "// FR-001.1\n@(test)\nlate :: proc(t: ^testing.T) {}\n\n// FR-001.2\n@(test)\nlate_fee :: proc(t: ^testing.T) {}\n"),
], ids=["python", "typescript", "odin"])
def test_a_comment_directly_above_a_test_names_its_requirement(trace, name, text):
    status, output = trace(PRD, {name: text}, report(case("test_late" if name.endswith("py") else "late"), case("test_late_fee" if name.endswith("py") else "late fee" if name.endswith("ts") else "late_fee")))
    assert status == 0, output


@pytest.mark.parametrize("text", [
    "# FR-001.1 and FR-001.2 are in another file\n\n\ndef test_x():\n    pass\n",
    "# See FR-001.1 and FR-001.2\ndef test_x():\n    pass\n",
    "# FR-001.1, FR-001.2\nLIMIT = 1\ndef test_x():\n    pass\n",
], ids=["not directly above", "only mentioned", "above other code"])
def test_an_ordinary_comment_is_not_proof(trace, text):
    assert trace(PRD, {"test_a.py": text}, report(case("test_x")))[0] == 1


def test_a_comment_in_the_product_code_is_not_a_test(trace):
    files = {**BOTH, **{f: "# FR-001.1\ndef fee():\n    pass\n" for f in ("fees.py", "latest.py", "inspector.py")}}
    assert trace(PRD, files, report(case("test_grace"), case("test_fee")))[0] == 0


def test_a_scenario_with_an_ignore_tag_is_not_proof(trace):
    text = "Feature: F\n\n  @FR-001.1 @FR-001.2 @ignore\n  Scenario: A late fee\n    Given x\n"
    assert trace(PRD, {"a.feature": text}, report(case("test_a_late_fee")))[0] == 1


def test_a_similar_test_name_is_not_proof(trace):
    assert trace(PRD, BOTH, report(case("test_grace"), case("test_fee_large")))[0] == 1


def test_retired_and_waived_requirements_need_no_test(trace):
    text = PRD.replace("grace period", "grace period (retired in 2.0)").replace("after it", "after it (no test: by hand)")
    assert trace(text, {}, report(case("test_x")))[0] == 0


def test_a_change_spec_retires_a_requirement_of_the_original(trace):
    change = "- FR-001.2: A fee after it (retired in 2.0)\n- FR-001.3: A fee from day 11\n"
    tests = {"test_a.py": py("FR-001.1", "grace") + py("FR-001.3", "eleven")}
    docs = {"change.md": change, "prd.md": PRD}
    assert trace(docs, tests, report(case("test_grace"), case("test_eleven")))[0] == 0
    assert trace(docs, {"test_a.py": py("FR-001.1", "grace")}, report(case("test_grace")))[0] == 1


@pytest.mark.parametrize("docs, results", [("# No IDs\n", report(case("a"))), (PRD, report())], ids=["no ids", "no results"])
def test_nothing_to_compare_is_not_green(trace, docs, results):
    assert trace(docs, BOTH, results)[0] == 1
