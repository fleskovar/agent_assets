---
description: When to verify a change in the running application, and the order of the process skills
---

# Verify each change in the running application

Tests prove parts. Before you say that a change is done, prove it in the real application, the
way a user reaches it. "It compiles" and "the tests pass" are not this proof.

## Order

Use each skill only if it is installed. Do not skip a step because its skill is missing.

1. **Plan.** Name the features and requirement IDs (`FR-001`) that change, and what a user will
   see when it is done.
2. **Build.** `behavior-driven-development` for behaviour that people must agree to, and
   `test-driven-development` for the code. For a defect, `bug-fix-workflow`.
3. **Review.** `code-review`. Correct the findings now, because a later change makes the proof
   in step 4 invalid.
4. **Verify.** `verify-change`. It drives the application with the `verify-<app>` skill of the
   project, and updates the feature map in the same change.
5. **Deliver.** Commit what is not committed yet, and put the verdict and the evidence in the pull request.
6. **Release.** `plan-release`, only when the user wants to release. Never deploy or publish without approval.

Some work needs one more skill, before or during step 2: `migrate-safely` for stored data or something
that others already use, `add-observability` for a new endpoint, job or external call in production,
and `accessibility-audit` in step 4 for a changed web interface. If `CONSTRAINTS.md` exists, obey it.
Never weaken it, or a test, to get to green.

For a defect, also use `verify-<app>` before step 2, to reproduce the defect as the user saw it.

## When

- **The change can alter what a user, a caller or an operator sees:** verify it.
- **It cannot** (documents, comments, tests, a rename with no effect): do not. Say so in one line.
- **There is no `verify-<app>` skill:** at the first change that needs one, tell the user and
  call `create-verification-skill`. If the user does not want it, check the change by hand and
  report what you ran.
- **`maintain-verification-skill`:** before a release, or when the feature map was wrong. Not for
  each change.

Only a PASS is a pass. If you could not run a check, say INCONCLUSIVE and what stopped you.
