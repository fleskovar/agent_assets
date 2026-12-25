# Why did the suite not catch it?

## A. Missing test

No test covers the behaviour. Say why it was missed: it was never on a behaviour list, nobody
tests that layer, or the code is older than the suite. Look for the other behaviours that are
missing for the same reason.

**Remedy:** add a test.

## B. Insufficient test

A test covers the area and passed on the defect. Say why:

| Why it passed | Usual remedy |
| --- | --- |
| Boundary pinned from one side (`<=` or `<`) | Add the row on the other side |
| Only the happy path is asserted | Add failure and edge cases |
| Each field is valid alone, but the combination is not tested | Add a case or a property for the combination |
| Weak assertion: "returns a list", "does not throw" | Assert the value |
| The mock returns what the real dependency never returns | Correct the fake, and add an integration test at that port |
| Wrong layer: the broken code was mocked away | Move the test to where the logic is |
| Unrepresentative data: always sorted, ASCII or positive | Widen the data, or add a property test |
| A retry, a sleep or a skip hides a race | Remove it, and make the hidden input explicit |
| The expected value was copied from the code | Derive it from the specification |

**Remedy,** select one and say which:

- **Add a case** if the test is good and only lacks a row. Existing assertions stay as they
  are.
- **Add a test** if the behaviour is different from the purpose of the existing test.
- **Replace the test** only if it can never detect this class of defect. The design review
  must approve this. Keep the old test until the new one is green.

## Defects outside the code

"Not testable" usually means "not testable with a unit test".

| Source | The check that was missing |
| --- | --- |
| Configuration | A schema check, and a start-up check that fails with a clear message |
| Deployment or infrastructure | A smoke test in the pipeline |
| A third-party API changed | A contract test on a schedule |
| Dependency upgrade | An integration test at that port, and a pinned lock file |
| Bad data | Validation at the boundary, with its own tests |
