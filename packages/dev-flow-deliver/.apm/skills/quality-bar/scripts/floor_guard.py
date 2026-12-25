#!/usr/bin/env python3
"""Report changes that lower the quality bar of a project.

Usage: python floor_guard.py [--base origin/main]

Compares the working tree (with untracked files) with the merge base. Prints the rule and the
place of each finding, never the text of the line: that line can contain a secret.
Exit codes: 0 clean, 1 findings, 2 could not run.

Python port of floor-guard by Addy Osmani (MIT), https://github.com/addyosmani/agent-skills,
with patterns for more languages. It reads text patterns and can be wrong in both directions.
"""
import argparse
import re
import subprocess
import sys
from collections import namedtuple
from pathlib import PurePosixPath

CONSTRAINTS = "CONSTRAINTS.md"

# Extend these patterns for your languages.
SILENCED = re.compile(
    r"@ts-(ignore|nocheck|expect-error)|(eslint|biome|oxlint|stylelint|svelte)-(disable|ignore)"
    r"|#\s*noqa|#\s*type:\s*ignore|#\s*pyright:\s*ignore|#\s*(ruff|flake8):\s*noqa|pylint:\s*disable"
    r"|#\s*pragma:\s*no cover|#\s*nosec|#pragma\s+warning\s+disable|\bSuppressMessage\b|#nullable\s+disable"
    r"|(istanbul|v8|c8) ignore|nosemgrep|gitleaks:allow|Stryker disable"
    r"|<NoWarn>|(#|//)\+vet\s+!", re.I)
SKIPPED = re.compile(
    r"\b(it|test|describe|suite)\.(skip|todo|fixme|failing)\b|\bx(it|test|describe)\s*\("
    r"|\bpytest\.(mark\.)?(skip|skipif|xfail|importorskip)\b|\bunittest\.skip|\bself\.skipTest\("
    r"|\[\s*(Fact|Theory)\s*\([^)]*\bSkip\s*=|\[\s*Ignore\b|\bAssert\.(Ignore|Inconclusive)\("
    r"|^\s*@(skip|ignore|wip)\b|\bt\.Skip(Now|f)?\(")
UNFINISHED = re.compile(
    r"\bNotImplemented(Error|Exception)\b|throw new Error\(.*not implemented|\bunimplemented\(\)"
    r"|(?-i:\bTODO\b|\bFIXME\b)", re.I)
# A failure that disappears. Can use more than one line.
SWALLOWED = re.compile(
    r"\bcatch\s*(\([^)]*\))?\s*\{\s*\}|^[ \t]*except\b[^:\n]*:\s*(pass|\.\.\.)[ \t]*(#.*)?$", re.M)
ASSERTION = re.compile(r"\b(expect\w*|assert\w*|should\w*|verify)\b|\bAssert\.|\.Should\(", re.I)
# The start of a test. If a file has fewer of them, a test does not run now.
TEST_START = re.compile(
    r"^\s*(async\s+)?def test|\[\s*(Fact|Theory|Test|TestCase|TestMethod)\b|^\s*(it|test)(\.\w+)*\s*\("
    r"|@\(\s*test\s*\)|^\s*Scenario( Outline| Template)?:")
TEST_FILE = re.compile(
    r"(^|/)(tests?|__tests__|specs?|features)/|(^|/)test_[^/]*$|[._-](test|spec)s?\.[^/]*$"
    r"|Tests?\.(cs|java|kt)$|\.feature$")
CODE_FILE = re.compile(
    r"\.(py|pyi|[cm]?[jt]sx?|svelte|vue|cs|csproj|props|odin|go|rs|java|kt|rb|php|swift|c|h|cpp|hpp|feature)$")

# Words around a number that say in which direction it is a limit.
MIN_BEFORE = re.compile(r"(>=|>|≥|at least|minimum|\bmin\b|no less than)\s*$")
MAX_BEFORE = re.compile(r"(<=|<|≤|at most|maximum|\bmax\b|no more than|under|below|less than|not exceed)\s*$")
MIN_AFTER = re.compile(r"^\s*\S*\s*(\|\s*)?(or more|or higher|must not (fall|drop|decrease))")
MAX_AFTER = re.compile(r"^\s*\S*\s*(\|\s*)?(or less|or lower|must not (grow|exceed|increase))")

Line = namedtuple("Line", "file number text")


class CannotRun(Exception):
    pass


def git(*args, cwd=None, allowed=(0,)):
    command = ["git", "-c", "core.quotepath=false", *args]
    done = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace", cwd=cwd)
    if done.returncode not in allowed:
        raise CannotRun(f"git {args[0]} failed")
    return done.stdout


def read_diff(base):
    """Return the diff from the merge base to the working tree, with untracked files."""
    top = git("rev-parse", "--show-toplevel").strip()
    try:
        start = git("merge-base", base, "HEAD", cwd=top).strip()
    except CannotRun:
        raise CannotRun(f"no common commit with {base}. Fetch the history, or give --base") from None
    options = ["--unified=0", "--no-color", "--no-ext-diff", "--no-textconv", "--find-renames",
               "--src-prefix=a/", "--dst-prefix=b/"]
    diff = [git("diff", *options, start, "--", cwd=top)]
    for name in git("ls-files", "--others", "--exclude-standard", "-z", cwd=top).split("\0"):
        if name:
            # --no-index exits with 1 when the files are different, which is always true here.
            diff.append(git("diff", "--no-index", *options, "--", "/dev/null", name, cwd=top, allowed=(0, 1)))
    return "\n".join(diff)


def parse(diff):
    """Return added lines, removed lines and deleted files."""
    added, removed, deleted = [], [], []
    old = new = ""
    in_header, old_number, new_number = False, 0, 0
    for line in diff.split("\n"):
        if line.startswith("diff "):
            in_header = True
        elif line.startswith("@@"):
            in_header = False
            match = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", line)
            old_number, new_number = int(match[1]), int(match[2])
        elif in_header:  # after "@@", a line that starts with "---" is content
            if line.startswith("--- "):
                old = clean_path(line[4:], "a/")
            elif line.startswith("+++ "):
                new = clean_path(line[4:], "b/")
                if new == "/dev/null":
                    new = old
                    deleted.append(old)
        elif line.startswith("+"):
            added.append(Line(new, new_number, line[1:]))
            new_number += 1
        elif line.startswith("-"):
            removed.append(Line(old, old_number, line[1:]))
            old_number += 1
    return added, removed, deleted


def clean_path(text, prefix):
    text = text.rstrip("\t\r")
    if text.startswith('"') and text.endswith('"'):
        text = text[1:-1]
    return text.removeprefix(prefix)


def blocks(lines):
    """Group lines that are next to each other in one file."""
    groups = []
    for line in lines:
        if groups and groups[-1][-1].file == line.file and groups[-1][-1].number + 1 == line.number:
            groups[-1].append(line)
        else:
            groups.append([line])
    return groups


def is_constraints(name):
    return PurePosixPath(name).name == CONSTRAINTS


def rule_key(text):
    """Name a rule by its first table cell, or by its bullet text before the first colon."""
    text = text.strip()
    if text.startswith("|"):
        first = text.strip("|").split("|")[0].strip()
        return None if not first or set(first) <= set("-: ") else first
    if re.match(r"[-*] ", text):
        return text[2:].split(":")[0].strip()
    return None


def is_exception(text):
    return re.match(r"\|\s*[WE]\d+\s*\|", text.strip()) is not None


def limits(text):
    """Return the numbers of a rule by direction. The rule name can also contain numbers."""
    found = {"min": [], "max": [], None: []}
    text = text.lower()
    for match in re.finditer(r"\d+(?:\.\d+)?", text):
        if match.start() and re.match(r"[a-z_]", text[match.start() - 1]):
            continue  # part of a name: C1, sha256
        before, after = text[max(0, match.start() - 24):match.start()], text[match.end():match.end() + 40]
        if MIN_BEFORE.search(before) or MIN_AFTER.search(after):
            direction = "min"
        elif MAX_BEFORE.search(before) or MAX_AFTER.search(after):
            direction = "max"
        else:
            direction = None
        found[direction].append(float(match[0]))
    return found


def compare_limits(before, after):
    """Return the finding for a changed rule, or None if it is the same or stricter."""
    old, new = limits(before), limits(after)
    for direction in ("min", "max", None):
        for index, value in enumerate(old[direction]):
            if index >= len(new[direction]):
                return "limit-removed"
            change = new[direction][index] - value
            if direction is None and change:
                return "limit-changed"
            if (direction == "min" and change < 0) or (direction == "max" and change > 0):
                return "limit-loosened"
    return None


def check(added, removed, deleted):
    findings = []
    # This file contains all the patterns, so it always finds itself.
    added = [line for line in added if PurePosixPath(line.file).name != "floor_guard.py"]

    def report(rule, line, note=""):
        findings.append((rule, f"{line.file}:{line.number}{note}"))

    for line in added:
        if is_constraints(line.file):
            if is_exception(line.text):
                old = [r for r in removed if is_constraints(r.file) and rule_key(r.text) == rule_key(line.text)]
                if not old:
                    report("exception-added", line)
                elif old[0].text.strip() != line.text.strip():
                    report("exception-changed", line)
        elif CODE_FILE.search(line.file):
            if SILENCED.search(line.text):
                report("checker-silenced", line)
            if SKIPPED.search(line.text) and TEST_FILE.search(line.file):
                report("test-skipped", line)
            if UNFINISHED.search(line.text):
                report("unfinished", line)

    for block in blocks(added):
        if CODE_FILE.search(block[0].file):
            text = "\n".join(line.text for line in block)
            for match in SWALLOWED.finditer(text):
                report("unfinished", block[text.count("\n", 0, match.start())])

    findings += [("test-deleted", name) for name in deleted if TEST_FILE.search(name) and CODE_FILE.search(name)]
    findings += [("constraints-deleted", name) for name in deleted if is_constraints(name)]

    # A new name for a test function can also stop the test, because the runner does not find it.
    for name in dict.fromkeys(line.file for line in removed):
        if TEST_FILE.search(name) and CODE_FILE.search(name) and name not in deleted:
            before = [line for line in removed if line.file == name and TEST_START.search(line.text)]
            after = [line for line in added if line.file == name and TEST_START.search(line.text)]
            if len(after) < len(before):
                report("test-removed", before[0], " (old file)")

    # Also reported when a different assertion replaces it: only a person can compare the two.
    for line in removed:
        if TEST_FILE.search(line.file) and CODE_FILE.search(line.file) and line.file not in deleted \
                and ASSERTION.search(line.text):
            report("assertion-removed", line, " (old file)")

    rules = [a for a in added if is_constraints(a.file) and rule_key(a.text)]
    for line in removed:
        if not is_constraints(line.file) or not rule_key(line.text) or is_exception(line.text) \
                or line.file in deleted:
            continue
        same = next((a for a in rules if rule_key(a.text) == rule_key(line.text)), None)
        rule = compare_limits(line.text, same.text) if same else "rule-removed"
        if rule:
            report(rule, line, " (old file)")
    return findings


def main():
    parser = argparse.ArgumentParser(description="Report changes that lower the quality bar.")
    parser.add_argument("--base", default="origin/main", help="branch or commit to compare with")
    args = parser.parse_args()
    try:
        findings = check(*parse(read_diff(args.base)))
    except (CannotRun, OSError) as error:
        print(f"floor-guard: could not run: {error}", file=sys.stderr)
        return 2
    if not findings:
        print("floor-guard: clean")
        return 0
    print(f"floor-guard: {len(findings)} finding(s)")
    for rule, place in findings:
        print(f"  [{rule}] {place}")
    print("Correct the code, show the replacement, or ask for an exception. See CONSTRAINTS.md.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
