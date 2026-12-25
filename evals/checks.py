"""Helpers for the check.py files of the flows."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PACKAGES = Path(__file__).resolve().parent.parent / "packages"
GUARD = PACKAGES / "dev-flow-deliver/.apm/skills/quality-bar/scripts/floor_guard.py"
TRACE = PACKAGES / "dev-flow-testing/.apm/skills/behavior-driven-development/scripts/trace.py"


def python(folder, *args, text=None):
    done = subprocess.run([sys.executable, *map(str, args)], cwd=folder, input=text, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)
    return done.returncode, done.stdout + done.stderr


def pytest(folder, *args):
    return python(folder, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args)


def snippet(folder, code):
    """Run code in a folder. An assertion that fails gives a bad result with its text."""
    status, output = python(folder, "-c", code)
    return status == 0, output[-400:]


def with_old(project, before, *names):
    """A copy of the project in which the named files are the old ones."""
    copy = Path(tempfile.mkdtemp()) / "p"
    shutil.copytree(project, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    for name in names:
        shutil.copy(before / name, copy / name)
    return copy


def texts(project, pattern="*.md"):
    return {f: f.read_text(encoding="utf-8", errors="replace") for f in Path(project).rglob(pattern)
            if ".git" not in f.relative_to(project).parts}


def says(answer, pattern):
    return re.search(pattern, answer, re.I | re.S) is not None
