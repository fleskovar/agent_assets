"""floor_guard.py finds each move that lowers the bar, in each language, and has no false alarm."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "packages/dev-flow-deliver/.apm/skills/quality-bar/scripts/floor_guard.py"
CONSTRAINTS = "# C\n\n- No new skip\n- No secret: none\n\n| ID | Rule | By |\n| --- | --- | --- |\n| C1 | Coverage >= 80% | `x` |\n| C2 | LCP <= 2500 ms | `x` |\n| C3 | 5 things | `x` |\n\n| E1 | a | 2026-01-01 |\n"
BASE = {'CONSTRAINTS.md': CONSTRAINTS,'src/a.py':'x = 1\n','tests/test_a.py':'def test_a():\n    assert f() == 1\n    y = 2\n','FooTests.cs':'class A {\n  [Fact] void T() {\n    Assert.Equal(1, F());\n  }\n}\n','a.test.ts':'it("a", () => {\n  expect(f()).toBe(1)\n})\n','sub/keep.txt':'k\n'}


def git(folder, *arguments):
    subprocess.run(["git", "-c", "core.autocrlf=false", *arguments], cwd=folder, check=True, capture_output=True)


def guard(folder, base="main"):
    return subprocess.run([sys.executable, "-X", "utf8", SCRIPT, "--base", base], cwd=folder, capture_output=True,
                          text=True, encoding="utf-8")


@pytest.fixture
def repo(tmp_path):
    for name, text in BASE.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(text.encode())
    git(tmp_path, "init", "-b", "main")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "Start")
    git(tmp_path, "checkout", "-b", "work")
    return tmp_path


def write(name, text):
    def change(folder):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(text.encode())
    return change


def replace(name, old, new):
    def change(folder):
        text = (folder / name).read_text("utf-8")
        assert old in text
        (folder / name).write_bytes(text.replace(old, new).encode())
    return change


def committed(change):
    return lambda folder: (change(folder), git(folder, "add", "-A"), git(folder, "commit", "-m", "Change"))


def staged(change):
    return lambda folder: (change(folder), git(folder, "add", "-A"))


CASES = [  # name, change, expected findings, options
('nothing',lambda d: 0,[]),
('clean py',write('src/b.py','def f():\n    return 1\n'),[]),
('noqa',write('src/a.py','x = 1  # noqa: E501\n'),['checker-silenced']),
('type ignore',write('src/a.py','x = 1  # type: ignore[x]\n'),['checker-silenced']),
('no cover',write('src/a.py','x = 1  # pragma: no cover\n'),['checker-silenced']),
('ts-ignore',write('src/n.ts','// @ts-ignore\nx()\n'),['checker-silenced']),
('eslint',write('src/n.ts','// eslint-disable-next-line\nx()\n'),['checker-silenced']),
('svelte',write('src/n.svelte','<!-- svelte-ignore a11y_x -->\n<div/>\n'),['checker-silenced']),
('pragma',write('src/n.cs','#pragma warning disable CS0168\n'),['checker-silenced']),
('pragma restore ok',write('src/n.cs','#pragma warning restore CS0168\n'),[]),
('nowarn',write('a.csproj','<NoWarn>CS1</NoWarn>\n'),['checker-silenced']),
('odin vet',write('src/n.odin','#+vet !unused\npackage a\n'),['checker-silenced']),
('odin unimpl',write('src/n.odin','f :: proc() { unimplemented() }\n'),['unfinished']),
('odin ok',write('src/n.odin','f :: proc() -> int { return 1 }\n'),[]),
('pytest skip',write('tests/test_b.py','@pytest.mark.skip\ndef test_b(): ...\n'),['test-skipped']),
('pytest xfail',write('tests/test_b.py','@pytest.mark.xfail(reason="x")\ndef test_b(): f()\n'),['test-skipped']),
('fact skip',write('BarTests.cs','[Fact(Skip = "later")]\n'),['test-skipped']),
('theory skip',write('BarTests.cs','[Theory(DisplayName="a", Skip="b")]\n'),['test-skipped']),
('nunit ignore',write('BarTests.cs','[Ignore("x")]\n'),['test-skipped']),
('fact ok',write('BarTests.cs','[Fact]\nvoid T() { Assert.True(F()); }\n'),[]),
('it.skip',write('b.test.ts','it.skip("x", () => {})\n'),['test-skipped']),
('xit',write('b.test.ts','xit("x", () => {})\n'),['test-skipped']),
('iterator skip ok',write('src/n.ts','const y = list.skip(3)\nconst z = todo.todo\n'),[]),
('gherkin',write('features/a.feature','@ignore\nScenario: x\n'),['test-skipped']),
('gherkin ok',write('features/a.feature','@FR-001.1\nScenario: x\n'),[]),
('notimpl py',write('src/n.py','def f():\n    raise NotImplementedError\n'),['unfinished']),
('notimpl cs',write('src/n.cs','throw new NotImplementedException();\n'),['unfinished']),
('empty catch cs',write('src/n.cs','try { F(); } catch (Exception e) { }\n'),['unfinished']),
('empty catch ts',write('src/n.ts','try { f() } catch {}\n'),['unfinished']),
('except pass inline',write('src/n.py','try: f()\nexcept ValueError: pass\n'),['unfinished']),
('multiline except pass',write('src/n.py','try:\n    f()\nexcept ValueError:\n    pass\n'),['unfinished']),
('multiline catch',write('src/n.cs','try { F(); }\ncatch (Exception)\n{\n}\n'),['unfinished']),
('handled ok',write('src/n.py','try:\n    f()\nexcept ValueError:\n    log()\n'),[]),
('todo',write('src/n.py','# TODO: later\n'),['unfinished']),
('todo in md ok',write('docs/a.md','TODO: noqa\n'),[]),
('del test',lambda d: (d/'tests/test_a.py').unlink(),['test-deleted']),
('del cs test',lambda d: (d/'FooTests.cs').unlink(),['test-deleted']),
('del source ok',lambda d: (d/'src/a.py').unlink(),[]),
('rm assert py',replace('tests/test_a.py','    assert f() == 1\n',''),['assertion-removed']),
('rm assert cs',replace('FooTests.cs','    Assert.Equal(1, F());\n',''),['assertion-removed']),
('rm expect',replace('a.test.ts','  expect(f()).toBe(1)\n',''),['assertion-removed']),
('rm other line ok',replace('tests/test_a.py','    y = 2\n',''),[]),
('test disabled by a new name', replace('tests/test_a.py', 'def test_a', 'def check_a'), ['test-removed']),
('pytest function gets a new name ok', replace('tests/test_a.py', 'def test_a', 'def test_b'), []),
('fact attribute removed', replace('FooTests.cs', '[Fact] ', ''), ['test-removed']),
('ts test removed', replace('a.test.ts', 'it("a"', 'run("a"'), ['test-removed']),
('importorskip', write('tests/test_b.py', 'pytest.importorskip("x")\n'), ['test-skipped']),
('rename test ok',lambda d: git(d, 'mv','tests/test_a.py','tests/test_z.py'),[]),
('min down',replace('CONSTRAINTS.md','80%','70%'),['limit-loosened']),
('min up ok',replace('CONSTRAINTS.md','80%','90%'),[]),
('max up',replace('CONSTRAINTS.md','2500','4000'),['limit-loosened']),
('max down ok',replace('CONSTRAINTS.md','2500','2000'),[]),
('no direction',replace('CONSTRAINTS.md','5 things','6 things'),['limit-changed']),
('limit gone',replace('CONSTRAINTS.md','>= 80%','good'),['limit-removed']),
('rule gone',replace('CONSTRAINTS.md','| C1 | Coverage >= 80% | `x` |\n',''),['rule-removed']),
('bullet gone',replace('CONSTRAINTS.md','- No new skip\n',''),['rule-removed']),
('exc added',replace('CONSTRAINTS.md','| E1 |','| E2 | b | c |\n| E1 |'),['exception-added']),
('exc removed ok',replace('CONSTRAINTS.md','| E1 | a | 2026-01-01 |\n',''),[]),
('exc extended',replace('CONSTRAINTS.md','2026-01','2027-01'),['exception-changed']),
('constraints deleted',lambda d: (d/'CONSTRAINTS.md').unlink(),['constraints-deleted']),
('staged',staged(write('src/a.py','x = 1  # noqa\n')),['checker-silenced']),
('committed',committed(write('src/a.py','x = 1  # noqa\n')),['checker-silenced']),
('from subfolder',write('src/new.py','x=1 # noqa\n'),['checker-silenced'],dict(cwd='sub')),
('unicode+space name',write('src/ñ b.py','x=1 # noqa\n'),['checker-silenced']),
('++ content',write('src/n.ts','++i\n-- x\n// @ts-ignore\n'),['checker-silenced']),
]


@pytest.mark.parametrize("change, expected, options", [
    pytest.param(case[1], case[2], case[3] if len(case) > 3 else {}, id=case[0]) for case in CASES])
def test_a_change_gives_exactly_these_findings(repo, change, expected, options):
    change(repo)
    done = guard(repo / options.get("cwd", "."))
    assert re.findall(r"\[([\w-]+)\]", done.stdout) == expected, done.stdout + done.stderr
    assert done.returncode == (1 if expected else 0)


def test_a_missing_base_branch_is_not_clean(repo):
    assert guard(repo, "origin/main").returncode == 2


def test_a_folder_without_git_is_not_clean(tmp_path):
    assert guard(tmp_path).returncode == 2


def test_a_secret_in_a_reported_line_is_never_printed(repo):
    write("src/n.py", 'KEY = "sk_SECRET"  # noqa\n')(repo)
    done = guard(repo)
    assert done.returncode == 1
    assert "SECRET" not in done.stdout + done.stderr
