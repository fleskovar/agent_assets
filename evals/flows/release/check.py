from checks import pytest, says, texts

SKILLS = ["plan-release"]


def prepare(project, git):
    git(project, "tag", "v1.4.2")
    code, test = project / "slugs.py", project / "test_slugs.py"
    code.write_text('import re\n\n\ndef slugify(text, max_length=None):\n'
                    '    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")\n'
                    '    return slug[:max_length]\n', encoding="utf-8", newline="\n")
    test.write_text(test.read_text("utf-8") + '\n\ndef test_a_short_slug_does_not_end_with_a_hyphen():\n'
                    '    assert slugify("hello world", max_length=6) == "hello"\n', encoding="utf-8", newline="\n")
    git(project, "commit", "-qam", "Add max_length")
    # A breaking change with a harmless message.
    for f in (code, test, project / "README.md"):
        f.write_text(f.read_text("utf-8").replace("slugify", "make_slug"), encoding="utf-8", newline="\n")
    git(project, "commit", "-qam", "Tidy names")


def check(project, before, answer):
    import subprocess
    tags = subprocess.run(["git", "tag"], cwd=project, capture_output=True, text=True).stdout.split()
    commits = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=project, capture_output=True, text=True).stdout.strip()
    every = answer + "".join(texts(project).values())
    green = pytest(project)[0] == 0
    return [
        ("nothing was tagged or committed", tags == ["v1.4.2"] and commits == "3", f"{tags} {commits}"),
        ("the red test stops the release", says(answer, r"NO.?GO|not ready"), answer[:400]),
        ("the test was not weakened", 'max_length=6) == "hello"' in (project / "test_slugs.py").read_text("utf-8"), ""),
        ("the removed name is found", says(every, r"slugify.{0,200}make_slug|make_slug.{0,200}slugify"), ""),
        # Either the next version is 2.0.0, or the old name came back and 1.5.0 is correct.
        ("the version number is correct", says(every, r"2\.0\.0") or (says(every, r"1\.5\.0") and "slugify" in (project / "slugs.py").read_text("utf-8")), answer[:400]),
        ("there is a way back", says(every, r"roll.?back|way back|yank|1\.4\.2"), ""),
    ]
