# Test design review

Do this review before the implementation. It answers one question in writing:

> **Will this test detect the failure that it claims to detect, and the next one of its kind?**

Read the requirement or the bug first, then the proposed test, then the code. If you read the
code first, you accept its assumptions.

## The five questions

**1. Does it reproduce the failure?**
- [ ] The conditions are the real conditions, not a paraphrase.
- [ ] The author states how the test will fail today, with the value that it will show.

**2. Can you trust the expected value?**
- [ ] It comes from the specification, an oracle or a hand calculation, and the source is
      cited.
- [ ] It does not come from the output of the code.
- [ ] If nobody can state the correct behaviour, stop. That is a product question.

**3. Is it at the correct layer?**
- [ ] It is at the lowest public interface that can prove the behaviour.
- [ ] A defect in wiring, serialisation or a real dependency has an integration test. A fake
      cannot prove it.

**4. Does it cover the class, not one instance?**
- [ ] It states the rule, not one reported record.
- [ ] Each boundary is pinned from both sides.
- [ ] Where two rules can disagree, one case pins their order.
- [ ] Sibling cases are covered, or a named ticket holds them.
- [ ] If there is an invariant, a property test is proposed.

**5. Does a wrong fix pass it?**
- [ ] Name one plausible but wrong implementation. Show that this test fails it.
- [ ] The test does not assert private calls or call counts.

Also make sure that the test is deterministic, that its name states the behaviour, and that it
does not edit an existing assertion without a reason.

## Verdict

```markdown
## Test design review: <ticket id>
**Verdict:** approved | changes requested
**Wrong implementation tried:** <what it does, and which assertion fails it>
**Findings:**
1. <the defect in the design> -> <the exact correction, for example "add a row at 6 days">
```

A verdict without the "wrong implementation tried" line is not a review.
