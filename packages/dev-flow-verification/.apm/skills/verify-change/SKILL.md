---
name: verify-change
argument-hint: "[the change, ticket, or requirement IDs to verify]"
description: Prove one change in the running application, through the paths that a user takes, and report PASS, FAIL or INCONCLUSIVE with evidence. Uses the project's verify-<app> skill and its feature map, and keeps the map correct. Use after the code review and before the commit, the pull request or the word "done", to check a bug fix against the old version, or when the user says "verify this", "prove it works" or "check it in the app".
---

# Verify a change

You prove what a user gets. You do not repeat the test suite.

## 1. Find the tools

Find the project skill whose name starts with `verify-` and that has a `features/` folder. If
there is none, call the Skill tool with "create-verification-skill", after you tell the user.

## 2. State what will prove the change

Write this before you drive anything, so that the result cannot change the question:

- **Features:** read the index of the feature map. List each feature that the diff can affect.
  Include the features that use the same changed code, not only the one in the ticket.
- **Entry points:** the map lists all the ways to reach each feature. List each one that the
  change can affect. A proof through one path does not prove the others.
- **Expected end state:** what a user sees or what is stored, with the requirement ID if there
  is one. Include one failure or empty state.
- **The fact that makes it safe:** most changes are safe because of one fact, for example "only
  expired entries are removed". Name it, and plan the check that would show that it is false.

If a feature is not in the map, add it now. Use the format in the `README.md` of the map.

## 3. Drive

1. Start an instance of your own, with the change in it. Run the Doctor check of the skill.
   Confirm the build or commit. A stale build gives a false result.
2. Follow the recipe of each feature. Capture the action and the state after it.
3. Look for the effect in a second place: read the stored value, the file or the message.
4. If a step fails, first ask if the drive is wrong: run Doctor and try one time from a clean
   state. If it fails again, it is a FAIL.

Never use a production system, a session of the user, or shared data. Remove secrets from the
evidence.

**For a bug fix, compare two versions** with the same data and the same steps. Put the old
version in a separate worktree. Run each version two times. The symptom must occur in both runs of the old
version, and in no run of the new version. If the old version does not show the symptom, you have
proved nothing: INCONCLUSIVE.

Do the same if a pull request or commit for the bug already exists. Verify it. Do not write a
second fix.

## 4. Give the verdict

| Verdict | Meaning |
| --- | --- |
| **PASS** | You saw each expected end state, on each listed entry point |
| **FAIL** | At least one was wrong. Go back to the build. Log a defect that is not from this change |
| **INCONCLUSIVE** | You could not run a check. Name it, and the condition that was missing |

Never change the expected end state to get a PASS. If the change is hard to reverse, or touches
money, access or stored data, give the verification to an agent that did not write the change.

```markdown
## Verification: PASS | FAIL | INCONCLUSIVE
**Commit:** <sha>  **Instance:** <how it was started>

| Feature | Requirement | Entry point | Action | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| <name> | FR-001.1 | <button, command, route> | <what you did> | <what you saw> | <path> |

**Safety fact:** <the fact> - proved by <command and output> | not proved
**Not checked:** <what, and why>
```

Put it on the ticket and in the pull request.

## 5. Keep the map correct, then clean up

- Update the feature files in the same change: a new entry point, a changed step, a new trap in
  `Gotchas`. A small edit now prevents a full audit later.
- If the application changed after the verdict, for example after a merge, the verdict is no
  longer valid. Run the affected features again.
- Stop only what you started. Keep the evidence.

**Done when:**

- [ ] Each affected feature and entry point has a row, or is in "Not checked" with a reason.
- [ ] The evidence files exist after the cleanup.
- [ ] The feature map describes the application as it is now.
