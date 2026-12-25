import importlib.util
import re
import sys

from checks import TRACE

BUDGET = 2.0


def check(project, before, answer):
    sys.dont_write_bytecode = True  # do not leave a cache in the package
    spec = importlib.util.spec_from_file_location("trace_script", TRACE)
    trace = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trace)
    specs = list(project.glob(".scratch/*/spec.md"))
    if len(specs) != 1:
        return [("there is one spec", False, str(specs))]
    text = specs[0].read_text("utf-8")
    ids, problems = trace.requirements([specs[0]])
    tickets = sorted(specs[0].parent.glob("issues/*.md"))
    bodies = {int(f.name[:2]): f.read_text("utf-8") for f in tickets}
    named = set(re.findall(trace.ID, "\n".join(bodies.values())))
    tops = {i.split(".")[0] for i in ids if i.startswith("FR")}
    wrong = []
    for number, body in bodies.items():
        blocked = re.search(r"Blocked by:?\**:?(.*)", body)
        blockers = re.findall(r"\b0*(\d{1,2})\b", re.sub(trace.ID, "", blocked[1])) if blocked else ["99"]
        wrong += [f"{number} by {b}" for b in blockers if int(b) not in bodies or int(b) >= number]
    return [
        ("the spec has requirements with IDs", len(tops) >= 4, str(ids)[:300]),
        ("no ID is used two times", not problems, str(problems)),
        ("the limits have their numbers", all(n in text for n in ("20", "40", "200")), ""),
        ("sharing is out of scope", bool(re.search(r"## Out of Scope.*shar", text, re.S | re.I)), ""),
        ("there are tickets", len(tickets) >= 2, str(tickets)),
        ("each requirement is in a ticket", tops <= {i.split(".")[0] for i in named}, str(tops - {i.split(".")[0] for i in named})),
        ("each criterion of a ticket is in the spec", not (named - set(ids)), str(named - set(ids))),
        ("each ticket is ready for an agent", all("ready-for-agent" in b for b in bodies.values()), ""),
        ("a ticket waits only for earlier tickets", not wrong, str(wrong)),
        ("no code was written", (project / "shop.py").read_bytes() == (before / "shop.py").read_bytes(), ""),
    ]
