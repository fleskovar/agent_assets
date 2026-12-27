"""Each package is complete: valid manifests and skills, and no reference to something that is absent."""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
PACKAGES = {p.parent.name: p.parent for p in ROOT.glob("packages/*/apm.yml")}
MANIFESTS = {name: yaml.safe_load((p / "apm.yml").read_text("utf-8")) for name, p in PACKAGES.items()}
SKILLS = sorted(ROOT.glob("packages/*/.apm/skills/*/SKILL.md"))
AGENTS = sorted(ROOT.glob("packages/*/.apm/agents/*.agent.md"))
OWNER = {s.parent.name: s.parts[-5] for s in SKILLS} | {a.name[:-9]: a.parts[-4] for a in AGENTS}
MARKDOWN = [f for f in sorted(ROOT.glob("packages/*/.apm/**/*.md")) if "examples" not in f.parts]
# Text next to a reference that says that the other package can be absent.
OPTIONAL = re.compile(r"if\b.*installed|\(package|optional|software-developer-", re.I | re.S)
# These packages say in the README that they work together with another one.
WORKS_WITH = {"product-management-artifacts": ["product-management"], "dev-flow": ["dev-flow-plan", "dev-flow-deliver"],
              "software-developer-typescript": ["software-developer-svelte5"]}


def short(path):
    return str(path.relative_to(ROOT / "packages")).replace("\\", "/")


def needs(package):
    """The package with all that it installs."""
    found = {package}
    for item in ((MANIFESTS[package].get("dependencies") or {}).get("apm") or []):
        text = item if isinstance(item, str) else item.get("path", "")
        if text.startswith("../"):
            found |= needs(text[3:])
    return found


def front(path):
    text = path.read_text("utf-8")
    assert text.startswith("---\n"), "no front matter"
    return yaml.safe_load(text.split("---\n")[1])


@pytest.mark.parametrize("path", SKILLS + AGENTS, ids=short)
def test_the_front_matter_is_valid(path):
    data = front(path)
    name = path.parent.name if path.name == "SKILL.md" else path.name[:-9]
    assert data["name"] == name
    assert 20 <= len(data["description"]) <= 1024


@pytest.mark.parametrize("path", AGENTS, ids=short)
def test_the_agent_loads_in_each_harness(path):
    """APM copies the file as it is. OpenCode rejects a list in "tools", Claude Code and Copilot reject a
    mapping, and OpenCode sends each field that it does not know to the model."""
    data = front(path)
    assert set(data) <= {"name", "description", "mode", "permission"}
    assert data["mode"] == "all"


def test_no_two_packages_have_the_same_skill():
    assert len(OWNER) == len(SKILLS) + len(AGENTS)


def test_all_packages_have_one_version_and_are_in_the_marketplace():
    root = yaml.safe_load((ROOT / "apm.yml").read_text("utf-8"))
    assert {m["version"] for m in MANIFESTS.values()} == {root["version"]}
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text("utf-8"))
    assert {p["name"] for p in market["plugins"]} == set(PACKAGES)


@pytest.mark.parametrize("package", PACKAGES)
def test_the_manifest_has_the_name_of_its_folder(package):
    assert MANIFESTS[package]["name"] == package
    assert needs(package)


@pytest.mark.parametrize("path", MARKDOWN, ids=short)
def test_each_link_works_after_the_installation(path):
    package = path.relative_to(ROOT / "packages").parts[0]
    text = re.sub(r"```.*?```", "", path.read_text("utf-8"), flags=re.S)
    dead = []
    for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", text):
        target = (path.parent / link.split("#")[0]).resolve()
        if target.exists():
            continue
        # The skills of all packages go into one folder.
        other = re.match(r"\.\./([\w-]+)/(.+)", link)
        allowed = needs(package) | set(WORKS_WITH.get(package, []))
        if not (other and OWNER.get(other[1]) in allowed and (
                PACKAGES[OWNER[other[1]]] / ".apm/skills" / other[1] / other[2].split("#")[0]).exists()):
            dead.append(link)
    assert not dead


@pytest.mark.parametrize("path", MARKDOWN + sorted(ROOT.glob("packages/*/.apm/**/*.instructions.md")), ids=short)
def test_each_named_skill_is_installed_or_marked_as_optional(path):
    package = path.relative_to(ROOT / "packages").parts[0]
    allowed = needs(package) | set(WORKS_WITH.get(package, []))
    text = path.read_text("utf-8")
    if "Use each skill only if it is installed" in text:
        return
    lines, missing = text.split("\n"), []
    for number, line in enumerate(lines):
        for found in re.findall(r"`/?([a-z][\w-]+)`|Skill tool with [\"`]([\w-]+)", line):
            name = found[0] or found[1]
            if name in OWNER and OWNER[name] not in allowed and not OPTIONAL.search("\n".join(lines[max(0, number - 3):number + 3])):
                missing.append(f"line {number + 1}: {name} is in {OWNER[name]}")
    assert not missing


@pytest.mark.parametrize("path", sorted(ROOT.glob("packages/*/.apm/**/*.py")), ids=short)
def test_each_script_can_start_without_dependencies(path):
    compile(path.read_text("utf-8"), str(path), "exec")


def test_no_path_is_too_long_for_windows():
    """APM and the project folder come before it, and Windows stops at 260 characters by default."""
    longest = max((short(f) for f in ROOT.glob("packages/*/.apm/**/*") if "__pycache__" not in f.parts), key=len)
    assert len(longest) <= 112, longest


@pytest.mark.parametrize("package", PACKAGES)
def test_the_readme_lists_exactly_what_the_package_contains(package):
    text = (PACKAGES[package] / "README.md").read_text("utf-8")
    skills = {s.parent.name: front(s).get("disable-model-invocation", False) for s in SKILLS if s.parts[-5] == package}
    agents = {a.name[:-9]: False for a in AGENTS if a.parts[-4] == package}
    # A skill that the agent cannot start itself has a "/" in the table.
    listed = {name: slash == "/" for slash, name in re.findall(r"^\| `(/?)([\w-]+)` \|", text, re.M)}
    assert listed == skills | agents
    for link in re.findall(r"\]\((?!https?:)([^)]+)\)", text):
        assert (PACKAGES[package] / link).exists()
    for rule in PACKAGES[package].glob(".apm/instructions/*.md"):
        assert f"`{rule.name.split('.')[0]}`" in text.split("## Always-on instruction")[1]
