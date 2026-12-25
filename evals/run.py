"""Test the skills with a real agent. Usage: see README.md in this folder. It costs money.

  python evals/run.py triggers [--only NAME ...] [--runs 2] [--max-cost-usd 3]
  python evals/run.py flows    [--only NAME ...] [--runs 1] [--max-cost-usd 10]

triggers: does the agent start the correct skill, and no skill for a small request?
flows:    the agent does a real job in a small project, and a script examines the result.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True  # do not leave a cache in a package or a flow
READ_ONLY = ["Read", "Glob", "Grep", "Skill"]
WORK = READ_ONLY + ["Edit", "Write", "Agent", "Bash(python:*)", "Bash(pytest:*)", "Bash(git:*)", "Bash(cp:*)",
                    "Bash(ls:*)", "Bash(cat:*)", "Bash(mkdir:*)", "Bash(mktemp:*)", "Bash(diff:*)"]


def build_plugin(plugin: Path):
    (plugin / ".claude-plugin").mkdir(parents=True)
    manifest = {"name": "agent-assets", "version": "0.0.0", "description": "Skill tests"}
    (plugin / ".claude-plugin/plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
    (plugin / "agents").mkdir()
    for skill in ROOT.glob("packages/*/.apm/skills/*"):
        shutil.copytree(skill, plugin / "skills" / skill.name)
    for agent in ROOT.glob("packages/*/.apm/agents/*.agent.md"):
        shutil.copy(agent, plugin / "agents" / agent.name.replace(".agent", ""))


def git(project, *args):
    command = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
               "-c", "core.autocrlf=false", *args]
    return subprocess.run(command, cwd=project, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def make_project(source: Path, project: Path):
    shutil.copytree(source, project, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (project / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    git(project, "init", "-q", "-b", "main")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "Start")


def skill_name(started):
    """Our skill without its prefix. A skill of the CLI with the same name must not count as ours."""
    ours = started.startswith("agent-assets:")
    return started.removeprefix("agent-assets:") if ours else f"{started} (not ours)"


def ask(prompt, project, plugin, model, tools, turns, budget, resume=False):
    """Send one message to the agent. Return the final text, the skills that it started and the cost."""
    command = [shutil.which("claude"), "-p", "--plugin-dir", str(plugin), "--model", model,
               "--setting-sources", "project", "--strict-mcp-config", "--output-format", "stream-json",
               "--verbose", "--max-turns", str(turns), "--max-budget-usd", str(budget),
               "--permission-mode", "auto" if "Bash(python:*)" in tools else "manual",
               "--allowedTools", *tools]
    if resume:
        command.append("--continue")
    done = subprocess.run(command, input=prompt, cwd=project, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    skills, answer, cost, denied, end = [], "", 0.0, 0, "no result"
    for line in done.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            for part in event["message"]["content"]:
                if part.get("name") == "Skill":
                    skills.append(skill_name(part["input"].get("skill", "")))
        elif event.get("type") == "result":
            answer, end = event.get("result") or "", event.get("subtype")
            cost, denied = event.get("total_cost_usd", 0), len(event.get("permission_denials", []))
    return {"answer": answer, "skills": skills, "cost": cost, "denied": denied, "end": end,
            "log": done.stdout + done.stderr}


def run_trigger(name, case, number, options):
    project = options.work / f"{name}-{number}"
    make_project(HERE / "trigger-project", project)
    if case.get("branch"):
        git(project, "checkout", "-qb", "work")
        with open(project / "orders.py", "a", encoding="utf-8", newline="\n") as code:
            code.write(case["branch"])
        git(project, "commit", "-qam", "Add order_count")
    result = ask(case["prompt"], project, options.plugin, options.model, READ_ONLY, 3, 0.4)
    expected = case["expect"]
    if expected:
        passed = bool(set(expected) & set(result["skills"]))
    else:
        passed = set(result["skills"]) <= set(case.get("allow", []))
    # A run that never reached the model proves nothing, also when no skill is expected.
    passed = passed and result["cost"] > 0
    return passed, [("started " + (", ".join(result["skills"]) or "no skill"), passed, "")], result


def run_flow(name, folder, number, options):
    spec = importlib.util.spec_from_file_location(f"check_{name}", folder / "check.py")
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    project = options.work / f"{name}-{number}" / "project"
    make_project(folder / "project", project)
    if hasattr(check, "prepare"):
        check.prepare(project, git)
    before = options.work / f"{name}-{number}" / "before"
    shutil.copytree(project, before)
    total = {"answer": "", "skills": [], "cost": 0.0, "denied": 0, "end": "", "log": ""}
    # A line "=====" in prompt.md separates the messages of one conversation.
    for index, prompt in enumerate((folder / "prompt.md").read_text(encoding="utf-8").split("\n=====\n")):
        result = ask(prompt, project, options.plugin, options.model, WORK, 120,
                     getattr(check, "BUDGET", 1.5), resume=index > 0)
        for key in ("skills", "cost", "denied"):
            total[key] += result[key]
        total["answer"] += result["answer"] + "\n"
        total["log"] += result["log"]
        total["end"] = result["end"]
    findings = [("the agent finished", total["end"] == "success", total["end"])]
    expected = getattr(check, "SKILLS", [])
    if expected:
        findings.append((f"started one of {expected}", bool(set(expected) & set(total["skills"])), str(total["skills"])))
    try:
        findings += check.check(project, before, total["answer"])
    except Exception as error:  # the result of the agent can break any check
        findings.append(("the check could run", False, f"{type(error).__name__}: {error}"))
    return all(ok for _, ok, _ in findings), findings, total


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=["triggers", "flows"])
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--model", default="claude-opus-5-6")
    parser.add_argument("--max-cost-usd", type=float, default=5.0)
    parser.add_argument("--jobs", type=int, default=6)
    options = parser.parse_args()
    if not shutil.which("claude"):
        sys.exit("claude is not on the PATH")
    if options.kind == "triggers":
        cases = tomllib.loads((HERE / "triggers.toml").read_text(encoding="utf-8"))
        function = run_trigger
    else:
        cases = {f.name: f for f in sorted((HERE / "flows").iterdir()) if (f / "check.py").exists()}
        function = run_flow
        needs = subprocess.run([sys.executable, "-c", "import pytest, pytest_bdd"], capture_output=True)
        if needs.returncode:
            sys.exit("the flows need pytest and pytest-bdd. Start them as README.md shows")
    unknown = set(options.only or []) - set(cases)
    if unknown:
        sys.exit(f"unknown: {', '.join(sorted(unknown))}")

    options.work = Path(tempfile.mkdtemp(prefix="skill-tests-"))
    options.plugin = options.work / "plugin"
    build_plugin(options.plugin)
    results = HERE / "results" / time.strftime(f"%Y%m%d-%H%M%S-{options.kind}")
    results.mkdir(parents=True)
    spent = []

    def one(job):
        name, number = job
        if sum(spent) >= options.max_cost_usd:
            return name, number, None, [], None
        try:
            passed, findings, result = function(name, cases[name], number, options)
        except Exception as error:
            return name, number, False, [(f"{type(error).__name__}: {error}", False, "")], {"cost": 0, "denied": 0, "answer": "", "skills": []}
        spent.append(result["cost"])
        (results / f"{name}-{number}.jsonl").write_text(result.pop("log"), encoding="utf-8")
        (results / f"{name}-{number}.md").write_text(result["answer"], encoding="utf-8")
        return name, number, passed, findings, result

    jobs = [(name, n) for n in range(options.runs) for name in cases if not options.only or name in options.only]
    failed = missed = 0
    with ThreadPoolExecutor(options.jobs) as pool:
        for name, number, passed, findings, result in pool.map(one, jobs):
            if passed is None:
                missed += 1
                print(f"NOT RUN {name} #{number}: the cost limit is reached", flush=True)
                continue
            failed += not passed
            print(f"{'pass' if passed else 'FAIL'}    {name} #{number}  ${result['cost']:.2f}"
                  f"  skills={result['skills']} denied={result['denied']}", flush=True)
            for text, ok, detail in findings:
                if options.kind == "flows" or not ok:
                    print(f"          {'ok ' if ok else 'BAD'} {text}" + (f": {detail[:400]}" if detail and not ok else ""), flush=True)
    print(f"\n{len(jobs) - failed - missed} passed, {failed} failed, {missed} not run, ${sum(spent):.2f}")
    print(f"Answers and logs: {results}\nProjects: {options.work}")
    return 1 if failed or missed else 0


if __name__ == "__main__":
    sys.exit(main())
