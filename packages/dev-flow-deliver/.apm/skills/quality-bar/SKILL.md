---
name: quality-bar
argument-hint: "[set up | check | change a limit]"
description: Agree on the quality limits of a project, write them in CONSTRAINTS.md with the command that checks each one, and detect when a change lowers them. Use when no limits are written down, when the user says "quality gates", "set up constraints" or "which coverage should we have?", before agents work without supervision, or when an agent skips tests, removes assertions or silences a checker to get to green.
---

# Quality bar

An agent that meets a red check can take the cheapest way to green: skip the test, silence the
checker, move the limit. This skill writes the limits in one file and makes each such move visible.

**One place for each number:**

| Number | Place |
| --- | --- |
| A limit of one feature: "10 000 invoices in 2 s" | `NFR-001` in the spec, proved by its test |
| A limit of the full project: "changed lines are 80% covered" | `CONSTRAINTS.md` |
| A rule that needs judgement: "errors use the domain words" | `CODING_STANDARDS.md`, checked in review |

One file can name an item of another file. It never repeats the number.

If `CONSTRAINTS.md` exists, obey it. Go to "Check a change" or "Change a limit".

## Set up

**1. Look before you ask.** Find the test runner, linter, type checker, CI jobs and coverage of
this project. Run them. Report in two lines what exists and what passes today.

**2. Ask at most four questions,** one at a time, each with your recommendation:

1. Which areas do you want, in addition to the floor: coverage, speed, dependencies,
   accessibility, architecture? Say what each one costs to run.
2. Must a failure block the merge, or warn? (Recommended: block.)
3. Do you have numbers, or do we measure today and permit no decrease? (Recommended: measure.)
4. How long can the check at the end of a task take? (Recommended: 90 seconds. The rest is in CI.)

If no user is available, write only the floor. Say that the rest is open.

**3. Write `CONSTRAINTS.md`** in the root, from [template.md](template.md). Each line names the
command that decides. A number without a command is a wish: do not write it. Prefer the tools that
the project has, then the usual tool of the language.
[references/limits.md](references/limits.md) has start values and typical mistakes.

**4. Prove each check.** Run its exact command three times: on a change that breaks the rule (it
must fail), on a clean change (it must pass), and with the tool broken, for example a wrong path
(it must fail). Many scanners exit with 0 when they find something or when they scan nothing.

**5. Connect it.** Copy [scripts/floor_guard.py](scripts/floor_guard.py) into the repository. Add it
and the other commands to CI and to the check command of the project. Add one line to
`AGENTS.md` or `CLAUDE.md`: "Obey `CONSTRAINTS.md`. Never change it to make a check pass."

At least one check must come from outside the project, for example a type checker or a database of
known defects. If one agent writes the code and all the tests, the tests only prove that it agrees
with itself.

## Check a change

```bash
python floor_guard.py --base origin/main
```

It needs Python 3 and git. It compares the working tree, with untracked files, with the point
where the branch started. It reports the place and never the text, because the line can contain a
secret.

| Finding | The move |
| --- | --- |
| `test-skipped`, `test-deleted`, `test-removed`, `assertion-removed` | A test became easier |
| `checker-silenced` | A new `noqa`, `@ts-ignore`, `#pragma warning disable` and so on |
| `unfinished` | A stub, or an empty `catch` that hides a failure |
| `limit-loosened`, `limit-changed`, `limit-removed`, `rule-removed`, `constraints-deleted` | `CONSTRAINTS.md` became weaker |
| `exception-added`, `exception-changed` | A new or changed row in the exceptions |

Exit code 0 is clean, 1 is a finding, 2 means that it could not run. **2 is not clean.**

It reads text patterns, so it can be wrong in both directions. For each finding, do one of these:

- **Correct the code.** This is the usual answer.
- **Show that it is not a lowered bar:** the test moved to a different file, or the assertion became
  stricter. Give the place of the replacement.
- **Ask the user,** and record an exception.

Do not write the code in a different form only to avoid the pattern.

## Change a limit

- **Stricter:** do it when the measured value improves. No approval is necessary.
- **Weaker:** the user decides. Make the change alone, not in the change that fails the check. Write
  the reason.
- **Exception:** one rule, one path, a reason, an owner and an end date. The default is 90 days. When
  it ends, correct the code or ask again.

**Done when:**

- [ ] Each line has a number or a rule, a command, and the place where it runs.
- [ ] You saw each check fail, pass, and fail when the tool is broken.
- [ ] The project passes its own floor today, or each open case is an exception with a date.
- [ ] The user agreed with the file.
