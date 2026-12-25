# Templates

Each part goes on the issue. For a small bug, keep the headings and write one line for each.
The root cause report has its template in the `root-cause-analysis` skill. The verdict of the
design review has its template in the `test-driven-development` skill.

## 1. Bug

Title: the wrong behaviour and its condition. "Late fee is charged on invoices that are not
yet due", not "Late fees broken".

If the type on the board has its own headings, use those.

```markdown
## Summary
<one sentence: what is wrong, and in which condition>

## Steps to reproduce
Start state: <commit or version, setup command>
1. <exact command or action>

## Expected
<value or behaviour, and its source: specification, story, earlier version>

## Actual
<the pasted output, and the frequency: "5 of 5">

## Environment
<version, platform, configuration that matters>

## Notes
<who is affected, workaround. Mark a suspected cause as "Assumption">
```

## 2. Reproduction (comment)

```markdown
**Red command:** `<command>`
<pasted output, with secrets removed>
**Minimal scenario:** <the parts that remain. The removal of any one makes it green>
**First bad version:** <commit, or "unknown">
```

## 3. Test-gap issue

Title: "Test gap - <bug id>: <the rule that no test pins>"

```markdown
## Objective
Fail on <bug id> now, and pass when its cause is corrected.

**Gap:** missing test | insufficient test: `<test>` passed because <reason>
**Rule:** <the behaviour, in domain language>
**Seam and layer:** <where, and why no lower layer can prove it>
**Remedy:** add a case | add a test | replace the test, because <reason>

## Cases
| Case | Input | Expected | Source of the expected value |
| --- | --- | --- | --- |
| Reported failure | | | |
| Other side of the boundary | | | |

**Expected failure today:** <the wrong value that the test will show>
**A wrong fix that this test rejects:** <the fix, and the case that fails>

## Definition of done
- [ ] Design approved by <reviewer>
- [ ] Test seen red on the unfixed code, output pasted
```

## 4. Handover (comment, before you close)

```markdown
**Root cause:** <one sentence>
**Fix:** `<file:line>`: <the change, and why it acts on the cause>
**Rejected:** <a different fix, and why>
**Proof:** red before: <link or output>. Green after, full suite: <output>
**Sweep:** <what you searched, what you found, new issue ids>
**Prevention:** <done, or issue id>
**For the reviewer:** <the decision that you are least sure of>
```
