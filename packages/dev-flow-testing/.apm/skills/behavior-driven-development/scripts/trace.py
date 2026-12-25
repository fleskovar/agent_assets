#!/usr/bin/env python3
"""Check that each requirement has a test that ran and passed.

  python trace.py --docs docs/prd.md docs/tprd.md --tests features tests --results report.xml

Reads requirement IDs from Markdown, finds the tests that name them, and compares both with
a JUnit XML or TRX report. Prints a Markdown table. Exits 1 if a requirement has no proof or
if a test names an unknown requirement. Python 3.9+, no dependencies.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ID = r"(?:FR|NFR|TR)-\d+(?:\.\d+)?"
CASE = "case folder "
SKIP_TAGS = {"@ignore", "@skip", "@wip", "@todo"}
CODE = {".py", ".cs", ".ts", ".tsx", ".js", ".jsx", ".svelte", ".odin", ".java", ".kt", ".go", ".rs"}
SKIP_DIRS = {"node_modules", "bin", "obj", "dist", "build", "venv", "__pycache__"}
WORST = ["passed", "skipped", "not run", "failed"]


def norm(text):
    return re.sub(r"[\W_]+", "", text).lower()


def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace").splitlines()


def files(paths):
    for p in map(Path, paths):
        if not p.exists():
            sys.exit(f"error: {p} does not exist")
        if not p.is_dir():
            yield p
            continue
        for f in sorted(p.rglob("*")):
            inside = f.relative_to(p).parts[:-1]
            hidden = any(d in SKIP_DIRS or d.startswith(".") for d in inside)
            if f.is_file() and not hidden and not f.name.endswith(".feature.cs"):  # Reqnroll generates these
                yield f


def requirements(paths):
    """A definition is a heading, list item or table row that starts with an ID.

    A later document can name the same ID again. The first document has the text that counts.
    """
    start = re.compile(rf"^\s*(?:#+\s+|[-*]\s+|\d+\.\s+|\|\s*)(?:\[[ xX]\]\s*)?(?:\**Scenario:\**\s*)?\**({ID})(?![\w.-]*\d)\**[\s:|.]*(.*)")
    found, problems = {}, []
    for path in files(paths):
        if path.suffix.lower() != ".md":
            continue
        fenced, here = False, set()
        for n, line in enumerate(read(path), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            m = None if fenced else start.match(line)
            if not m:
                continue
            if m[1] in here:
                problems.append(f"{path}:{n}: {m[1]} is defined two times")
            here.add(m[1])
            found.setdefault(m[1], m[2].strip(" |*"))
    return found, problems


def links(paths):
    """Yield (ids, test name, location, skipped) for each test that names a requirement."""
    title = re.compile(r"^\s*(?:Scenario Outline|Scenario Template|Scenario|Example):\s*(.*)")
    method = re.compile(r"\bdef\s+(\w+)|\b(?:void|Task|ValueTask|fun|func|fn)\s+(\w+)\s*[(<]|^\s*(\w+)\s*::\s*proc")
    # A comment counts only if it starts with the IDs, in a test file, directly above the test.
    comment = re.compile(rf"\s*(?:#|//)\s*((?:{ID}(?:\s*,\s*|\s+and\s+)?)+)(?![\w.-]*\d)")
    for path in files(paths):
        if path.suffix == ".feature":
            feature, rule, tags = set(), set(), set()
            for n, line in enumerate(read(path), 1):
                s = line.strip()
                if s.startswith("@"):
                    tags |= set(s.split(" #")[0].split())
                elif s.startswith("Feature:"):
                    feature, tags = tags, set()
                elif s.startswith("Rule:"):
                    rule, tags = tags, set()
                elif s.startswith(("Examples:", "Scenarios:")):
                    tags = set()
                elif m := title.match(line):
                    every = feature | rule | tags
                    tags = set()
                    ids = {t[1:] for t in every if re.fullmatch(ID, t[1:])}
                    if ids:
                        yield ids, m[1].strip(), f"{path}:{n}", bool(every & SKIP_TAGS)
        elif path.name == "README.md":  # a case folder: the runner names the test after it
            for n, line in enumerate(read(path), 1):
                if re.match(r"\W*Requirement\W", line) and (ids := set(re.findall(ID, line))):
                    yield ids, CASE + path.parent.name, f"{path}:{n}", False
        elif path.suffix in CODE:
            waiting, noted, where = set(), set(), ""
            is_test = re.search(r"(^|[._-])(tests?|spec)(?=[._-])|(Tests?|Spec)\.", path.name)
            for n, line in enumerate(read(path), 1):
                quoted = re.search(r"\b(?:test|it)(?:\.\w+)*\(\s*([\"'`])(.*?)\1", line)
                if quoted and (ids := set(re.findall(ID, quoted[2])) | noted):
                    yield ids, quoted[2], f"{path}:{n}", False
                    noted = set()
                    continue
                if is_test and (m := comment.match(line)):
                    noted |= set(re.findall(ID, m[1]))
                elif not line.strip():
                    noted = set()
                if re.match(r"\s*[@\[]", line) and (ids := set(re.findall(ID, line))):
                    waiting |= ids
                    where = f"{path}:{n}"
                if (waiting or noted) and (m := method.search(line)):
                    yield waiting | noted, next(g for g in m.groups() if g), where if waiting else f"{path}:{n}", False
                    waiting, noted = set(), set()
                elif not re.match(r"\s*(?:[@\[#)\]]|//)", line) and not line.startswith((" ", "\t")):
                    noted = set()  # other code is between the comment and the next test
            if waiting:
                yield waiting, "", where, False


def results(paths):
    out = defaultdict(list)

    def record(name, status):
        for k in keys(name):
            out[k].append(status)

    for path in files(paths):
        if path.suffix.lower() not in (".xml", ".trx"):
            continue
        for e in ET.parse(path).iter():
            tag = e.tag.rsplit("}", 1)[-1]
            if tag == "testcase":
                kinds = {c.tag.rsplit("}", 1)[-1] for c in e}
                status = "failed" if kinds & {"failure", "error"} else "skipped" if "skipped" in kinds else "passed"
                record(e.get("name", ""), status)
            elif tag == "UnitTestResult":
                status = {"Passed": "passed", "Failed": "failed"}.get(e.get("outcome"), "skipped")
                record(e.get("testName", ""), status)
    return out


def keys(name):
    """The names that a runner's test name can stand for. Never match on a part of a word."""
    base = re.split(r" -- @|(?<=\S)[\[(]", name)[0]  # drop example values: [6-5], -- @1.1, (days: 6)
    last = re.split(r" [>\u203a] ", base)[-1]  # drop the describe blocks of Vitest and Playwright
    out = {norm(name), norm(base), norm(last), norm(re.sub(r"^test_", "", base))}
    if re.fullmatch(r"[\w.+]+", base):  # Namespace.Class.Method
        out.add(norm(re.split(r"[.+]", base)[-1]))
    # A case runner has one test for all folders, with the folder name as its parameter.
    params = re.findall(r"(?<=\S)\[(.+)\]$", name) + re.findall(r'"([^"]+)"', name[len(base):])
    out |= {norm(CASE + p) for p in params}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--docs", nargs="+", required=True, help="PRD and TPRD, files or folders")
    ap.add_argument("--tests", nargs="+", required=True, help="feature files and test code")
    ap.add_argument("--results", nargs="+", help="JUnit XML or TRX. Without it, links are checked but not proof")
    a = ap.parse_args()

    reqs, problems = requirements(a.docs)
    if not reqs:
        sys.exit("error: no requirement IDs found in --docs")
    ran = results(a.results) if a.results else None
    if ran is not None and not ran:
        sys.exit("error: no test results found in --results")

    proof, names = defaultdict(list), {}
    for ids, name, where, skipped in links(a.tests):
        if name and names.setdefault(norm(name), where) != where:
            problems.append(f"{where}: the test name '{name}' is also used at {names[norm(name)]}. Make it unique")
        status = "skipped" if skipped else "linked" if ran is None else max(ran.get(norm(name), ["not run"]), key=WORST.index)
        for i in ids:
            proof[i].append((name or "(no test found after the ID)", where, status))
            if i not in reqs:
                problems.append(f"{where}: {i} is not in the documents")

    print("| Requirement | Text | Status | Tests |\n| --- | --- | --- | --- |")
    bad = 0
    for i, text in sorted(reqs.items(), key=lambda r: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", r[0])]):
        children = [c for c in reqs if c.startswith(i + ".")]
        waiver = re.search(r"\(no test: *([^)]+)\)", text, re.I)
        if re.search(r"\(retired\b", text, re.I):
            state = "retired"
        elif waiver:
            state = "waived: " + waiver[1]
        elif children:
            state = f"see {len(children)} criteria"
        elif not proof[i]:
            state = "**NO TEST**"
        else:
            states = {s for _, _, s in proof[i]}
            state = "linked" if states == {"linked"} else "passed" if states == {"passed"} else "**" + ", ".join(sorted(states - {"passed", "linked"})).upper() + "**"
        bad += state.startswith("**")
        if i.startswith("TR-") and "." not in i and state != "retired" and not re.search(r"\bfor (?:FR|NFR)-\d+", text):
            problems.append(f"{i}: name the product requirement that it serves: '(for FR-001)'")
        for parent in re.findall(rf"\bfor ({ID})", text):
            if parent not in reqs:
                problems.append(f"{i}: its parent {parent} is not in the documents")
        cell = "<br>".join(f"{n} ({w})" for n, w, _ in proof[i]).replace("|", "\\|")
        print(f"| {i} | {text[:70].replace('|', '/')} | {state} | {cell} |")

    for p in problems:
        print(f"\nPROBLEM {p}", end="")
    print(f"\n\n{len(reqs)} requirements, {bad} without proof, {len(problems)} other problems."
          + ("" if a.results else " Links only: add --results to prove that the tests ran."))
    sys.exit(1 if bad or problems else 0)


if __name__ == "__main__":
    main()
