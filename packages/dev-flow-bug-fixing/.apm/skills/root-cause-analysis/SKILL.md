---
name: root-cause-analysis
argument-hint: "[the failure, and the command that shows it]"
description: Find and prove the actual cause of a failure, not only its symptom. Tests ranked hypotheses with experiments, follows the causal chain to its origin, and explains why no test caught it. Use when bug-fix-workflow asks for it, for incidents, flaky tests and performance regressions, or when the user asks "why did this happen", "root cause" or "five whys". Does not change production code.
---

# Root cause analysis

A symptom is what the user saw. A root cause is **the earliest defect that you can correct so
that this failure, and others of its kind, cannot occur**. The analysis answers three
questions, each with evidence:

1. **Mechanism:** why does this input give this wrong result?
2. **Origin:** why is the defect in the code?
3. **Detection:** why did nothing catch it before the user did?

You need a command that shows the failure. If there is none, build one first:
`bug-fix-workflow`, step 2. For an incident that is over, use its logs and timeline.

This skill ends with a report. It does not include the fix.

## 1. Write 3 to 5 hypotheses

Do this before you test one, because the first idea anchors you. Give each hypothesis a
prediction that can be false:

> If `<X>` is the cause, then `<change Y>` makes the failure disappear, and `<change Z>`
> makes it worse.

If you cannot write the prediction, discard the hypothesis. Put them in order of probability.
Show the list to the user, who can know facts that change the order. If the user does not
answer, continue.

Useful sources: `git log` and `git blame` on the failing path, the last good version, recent
configuration or dependency changes, and closed bugs in the same area.

## 2. Test them, one variable at a time

Each probe tests one prediction.

- Prefer a debugger or a REPL. One breakpoint gives more than ten logs.
- If you add logs, put them where two hypotheses give different values. Use one unique
  prefix, for example `[DEBUG-a4f2]`, so that you can remove them all.
- Record each hypothesis that you rule out, and the evidence. The next person does not repeat
  the search.

If all are ruled out, write new ones with what you learned.

**If two attempts failed for the same reason, suspect what they have in common.** Write the one
sentence that both assumed, for example "the cache is the only writer". Test that sentence before
the next hypothesis. After three rounds without progress, stop. Report what you know and ask for
help.

## 3. Follow the chain to the root

Start at the symptom and ask "why?" again and again. Each answer must be a fact that you
observed: a value, a line, a commit. It is not a chain if one link is a guess.

```text
Customer charged 500 before the due date
 └ why? the fee was -300, and the minimum raised it to 500       (debugger, late_fees.py:130)
   └ why? an invoice due in the future passed the grace check     (abs(-10) > 5, line 112)
     └ why? abs() was added to hide negative day counts           (commit a1b2c3d)
       └ why? two date types were compared, one without time zone (corrected in v2.5)
```

**Where to stop.** Go down until a correction at that link prevents the full class of failure.
Stop when the next "why" leaves what the team can change. "Human error" is never a root cause.
Ask what let the error through.

**Ask if the bad state is legitimate.** If the system can correctly be in this state, the cause is
the code that did not handle it. If the state must never exist, the cause is what produced it, and
a check at this link only hides the bug.

**Look sideways at each link.** A failure can need two causes at the same time. Search for
the other callers of the defective code. If they are also wrong, the cause is in the shared
code and not in the caller that was reported.

## 4. Prove the cause

Reading the code is not proof. Do both, in a scratch copy or with a change that you revert:

- **Remove the cause:** the failure disappears.
- **Put it back:** the failure returns.

Then compare: does the cause explain **all** the observations? This includes the frequency,
the affected users and the date of the first failure. An observation that it does not explain
means a second cause, or the wrong cause.

If you cannot do the experiment, write "probable, not confirmed", and name the evidence that
is missing.

## 5. Explain why nothing caught it

Complete this sentence: "This reached the user because the suite …". Read
[references/test-gap.md](references/test-gap.md) and select **missing test** or
**insufficient test**. For an insufficient test, say why it passed. "It did not cover this" is
the bug again in other words, and not an answer.

## 6. Report

Put this on the issue. For a small bug, one line for each part is sufficient.

```markdown
## Root cause analysis: <issue id>

**Root cause:** <one sentence>, at `<file:line>`
**Status:** confirmed by experiment | probable, not confirmed: <missing evidence>

**Causal chain:** <symptom> <- <link, evidence> <- <link, evidence> <- <root>
**Proof:** <the experiment: cause removed -> green, cause restored -> red>
**Origin:** <commit or decision, and the reason for it at that time>
**Ruled out:** <hypothesis: evidence>

**Test gap:** missing test | insufficient test: `<test>` passed because <reason>
**Affected siblings:** <other callers or data, or "searched X and Y: none">

**Correct the cause:** <where the change must be, and why that place>
**Not sufficient:** <the tempting superficial fix, and the case that it leaves broken>
**Prevention:** <the strongest that works: a design or type that makes the defect impossible, then
a lint or CI check, then a log or metric that shows it at first look, then a written rule>
```

**Done when:**

- [ ] Each link of the chain has evidence.
- [ ] The experiment made the failure disappear and return.
- [ ] The cause explains each observation.
- [ ] The report names a superficial fix and says why it is not sufficient.
- [ ] The debug changes are reverted.
