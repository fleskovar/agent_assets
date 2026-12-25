---
name: bug-fix-workflow
argument-hint: "[bug id, or the reported symptom]"
description: Take a defect from report to proven fix. Always logs the bug on the project board, reproduces it, runs a root cause analysis, and writes a failing test before the fix. Use before you answer or edit, also when the code is pasted in the message and the cause looks obvious. Use when something is broken, throws, fails, is slow or is flaky, when a bug is reported or found, or when the user says "debug", "diagnose", "fix this bug" or "regression".
---

# Bug-fix workflow

```text
1 Log ─► 2 Reproduce ─► 3 Root cause ─► 4 Test design ─► 5 Red ─► 6 Fix ─► 7 Verify and close
  issue     red command    confirmed        approved         seen     green     evidence on issue
```

Do each step for each bug, in this order. For a small bug, a step can be one line. It is
never absent. Each step ends with evidence on the issue, so another person can continue from
there. [template.md](template.md) has the text for each comment.

**Redact each secret** in commands, output and captured files. Write `<REDACTED>`.

**If users are affected now, stop the damage first:** revert, disable the flag, or apply a
workaround. Log the bug, and write that this is a mitigation. The bug stays open, and the
fix obeys all the steps.

## 1. Log the bug

Do this before you investigate. Read [references/issue-tracker.md](references/issue-tracker.md)
to find the board of this project and its commands. If the project has an `.lpm` board, use
`lpm`.

1. Search the board for the same symptom. If an issue exists, work on it.
2. If none exists, create the bug with the facts that you have. Write "unknown" for the
   others. Do not write a guess about the cause as a fact.
3. Claim the issue.
4. Search for a pull request or commit that already corrects it. If one exists, do not write a
   second fix. Prove or refute that one: do step 2 on the version before it, then step 7.

If you find a bug during other work, log it and continue your task. Fix it now only if it
blocks you or the user asks.

**Done when:** you can give the id of the bug.

## 2. Reproduce it with one command

Build a feedback loop: **one command that goes red on this bug**. This step decides the speed
of all the others, so give it the most effort. Do not read code to build a theory before the
command exists.

Start with a failing test at the seam that the bug passes through. If that is not possible,
use another method from [references/feedback-loops.md](references/feedback-loops.md). That
file also covers flaky bugs, slow bugs, and bugs that you cannot reproduce.

If the project has a `verify-<app>` skill, first use it to see the symptom in the application,
as the user saw it. Then build the fast command. This shows that you reproduce the correct bug.

Then **minimise**: remove one input, step or setting at a time, and run the command again.
Stop when the removal of any remaining part makes it go green.

**Done when:** you ran the command, and it is

- [ ] **red on the symptom of the user**, not on a different failure nearby;
- [ ] **deterministic**, or it fails at a high and known rate;
- [ ] **fast**: seconds, not minutes;
- [ ] **minimal**, and the command with its output is on the issue.

If you cannot reach this state, stop. Put a help flag on the issue with what you tried and
the one fact that you need. Do not fix code that you cannot show to be broken.

## 3. Find the root cause

Call the Skill tool with "root-cause-analysis". Give it the red command and the issue id.

**Done when:** its report is on the issue, and an experiment confirmed the cause.

## 4. Design the test that was missing

The root cause analysis says why the suite did not catch this bug. Design the test that
closes that gap.

1. Create a test-gap issue and make the bug depend on it. If the board has no suitable type,
   write the design in a comment on the bug.
2. State the **rule**, not the reported record: "an invoice that is not yet due never accrues
   a fee". Pin the boundary from both sides. Cite the source of the expected value.
   If the project has requirement IDs, name the one that this rule belongs to. If no requirement
   states the rule, the requirements have a gap too: propose a new criterion with the next free
   ID, for example `FR-001.3`, and ask the user to agree. The new test carries that ID.
3. Select the lowest seam where the real pattern of the bug occurs. If the bug needs two
   callers, a test with one caller proves nothing.
4. Give the design to the `test-design-reviewer` agent, in a fresh context. If your harness
   has no subagents, ask the user to review it. Do not approve your own design.

**If no seam can show the bug,** the structure of the code is part of the cause. Go up one
layer until a test can show it. Log a separate issue for the missing seam. The bug still gets
its test.

**If nobody can state the correct behaviour,** flag the bug as a product question and stop.

**Done when:** the reviewer approved the design, and the verdict is on the issue.

## 5. Write the test and see it fail

Call the Skill tool with "test-driven-development" for the rules. Write the approved test.
Run it on the unfixed code. The failure must show the wrong value and the expected value.
Paste it on the issue. You cannot get this evidence after the fix.

If the test passes, it does not detect the bug. Go back to step 4.

## 6. Fix the cause

Make the smallest change at the place that the root cause analysis names. The new test
becomes green. No existing test changes.

Each changed line must follow from evidence. If an experiment refutes an idea, revert what you
changed for it. "It might help" is not a reason to keep a line.

These are signs of a superficial fix. If you see one, go back to step 3:

- a guard, a clamp or a default at the call site, and the wrong value still occurs inside;
- a `try/except`, a retry, a sleep or a longer timeout around the failure;
- a special case for the reported record;
- a sibling caller of the same code that still fails.

If a different test fails now, stop. Your fix is wrong or a requirement changed. Do not edit
that test.

## 7. Verify, sweep and close

- [ ] The command from step 2 is green, on the original scenario also. "Inconclusive" is not
      green.
- [ ] If the `verify-change` skill is installed, you called it: the symptom occurs in the old
      version and not in the new one.
- [ ] The full suite passes. Paste the output.
- [ ] You searched for the same defect in siblings: other callers, adapters, fields and
      code from the same commit. Each find is a new issue, not part of this fix.
- [ ] The prevention from the root cause analysis is done, or it is a new issue.
- [ ] Debug logs and temporary harnesses are removed. Search for your `[DEBUG-` prefix.
- [ ] The commit message gives the issue id and the root cause.
- [ ] The handover comment is on the bug. The test-gap issue and the bug are closed.

Tell the user the id of each issue that you created or closed.

## Example

[examples/sample.md](examples/sample.md) follows one bug through all the steps. The first
test design is rejected, and the sweep finds a second bug.
