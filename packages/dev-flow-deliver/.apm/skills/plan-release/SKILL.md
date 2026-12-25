---
name: plan-release
argument-hint: "[the version, or the changes to release]"
description: Decide if a set of changes can go to its users, and plan the release so that it can be undone. Covers go or no-go, version number, changelog, CI gates, staged rollout with limits, rollback and the first hour. Use when you release, deploy, publish or tag a version, write a changelog, set up a deployment pipeline or feature flag, or when the user asks "are we ready to ship?" or "how do we roll this back?".
---

# Plan a release

You decide three things before the release, because nobody decides well during an incident:
**what must be true to start, what you watch, and what makes you go back.**

This skill writes the plan. Do not deploy, publish, tag or push without the approval of the user
for that action.

## 1. Select the size

| What you release | Do these steps |
| --- | --- |
| A service that users reach through a network | All |
| A package, CLI, desktop application or game that users install | 2, 3, 4 and 6. You cannot take back an installed version, so a rollback is a new version |
| An internal tool with a few users | 2, 4 and 6, in a few lines |

## 2. Go or no-go

Each line needs evidence that you saw: a command with its output, or a link. "Should be fine" is
a no.

- [ ] CI passed on the exact commit that you release. If there is no pipeline, or a check can be
      skipped, see [references/ci-gates.md](references/ci-gates.md).
- [ ] Each requirement in scope has a passing test. If `scripts/trace.py` of
      `behavior-driven-development` is in the repo, run it with the results.
- [ ] If `CONSTRAINTS.md` exists, each limit passes, and no exception is past its date.
- [ ] If `verify-change` is installed, each change has a PASS. For a large release, call
      `maintain-verification-skill` first.
- [ ] No open bug that blocks the release. Name the ones that you accept, and who accepted them.
- [ ] Configuration, secrets and permissions exist in the target environment.
- [ ] A schema change or a removal obeys `migrate-safely`. The destructive step is **not** in
      this release.
- [ ] You can see if the new feature works in production. If you cannot, call
      `add-observability` first.
- [ ] Dependencies have no known critical defect that this product can reach.

The user decides to accept a risk. Write the risk and the name of the person in the plan.

## 3. Version and changelog

Look at what a user of the product can observe, not at the size of the diff:

| Change | Version |
| --- | --- |
| Something that worked can stop working: removed, renamed, stricter, different default | MAJOR |
| New ability, and all that worked still works | MINOR |
| Only a defect corrected | PATCH |

If you are not sure that a change breaks nobody, it is MAJOR. Keep the scheme that the project
already uses. Take the version from one place, so that the tag, the artifact and the changelog
cannot be different.

Write the changelog for the user of the product: Added, Changed, Fixed, Deprecated, Removed,
Security. Say the effect, not the commit. Each breaking change has a migration step.

## 4. Write the rollback plan

- **Way back:** disable the flag, deploy the previous artifact, or publish a corrected version.
  Give the exact commands and who can run them.
- **Time:** how long it takes. Measure it one time. A guess is not a plan.
- **Data:** what occurs to the records that the new version wrote? Can the old version read
  them? If not, this is a one-way door. Tell the user.
- **Point of no return:** the step after which you can only go forward.

Test the way back in a non-production environment. If you did not test it, write "not tested".

## 5. Roll out in stages

Deploy and release are different: put the code there with the feature off, then turn it on for
more users. [references/rollout.md](references/rollout.md) has the stages, the limits for
advance, hold and roll back, and the rules for feature flags.

Write the limits **before** the first stage, from the normal values of this system. During the
rollout, obey them. Do not negotiate with a red number.

## 6. The first hour

One named person watches. Check these, and compare with the values before the release:

1. The version that runs is the version that you released.
2. The health check, the error rate and the slowest 5% of requests.
3. The most important user journey, by hand or with `verify-<app>` if production use is safe.
4. New types of error, not only more errors.

For something that users install: install it from the public source on a clean machine, and start
it. Make sure that the previous version is still available.

## Output

```markdown
# Release <version>: GO | NO-GO
**Commit:** <sha>  **Watcher:** <name>  **Date:** <date>

**Scope:** <requirement IDs or tickets>
**Blockers:** <none, or list>
**Accepted risks:** <risk, who accepted it>
**Stages and limits:** <table>
**Rollback:** <commands, measured time, tested or not tested>
**Point of no return:** <step, or none>
```

**Done when:**

- [ ] Each line of step 2 has evidence, or the verdict is NO-GO.
- [ ] A person who did not write the plan can do the rollback with it.
- [ ] After the release, each temporary flag has a ticket with a date to remove it.
