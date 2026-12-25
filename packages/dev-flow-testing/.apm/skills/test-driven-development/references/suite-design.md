# Suite design

Read this when you plan the tests of a feature, or when you judge an existing suite.

## The five layers

| Layer | Quantity | Speed | Owns |
| --- | --- | --- | --- |
| Unit | Most of the suite | < 10 ms each | Branches, edges, error paths |
| Property | One for each real invariant | Seconds | Round trips, order, idempotence, "never crashes" |
| Human-readable case | 2 to 5 for each feature | Fast | Documentation, rule order, boundaries, proof of a fix |
| Integration | One set for each adapter | Seconds each | Serialisation, migrations, transactions, wiring |
| End-to-end | A few | Minutes | Journeys whose failure is a business incident |

- **Push tests down.** A business rule that is tested through HTTP is slow, and its failure
  does not name the rule.
- **Do not skip a layer.** Unit tests without integration tests prove that each part works
  and that nothing is connected.
- **Case folders are not the full suite.** They document. Unit and property tests cover.

## Test stories

Put the test work of a feature on the board, so that people can see, estimate and review it.
Use [../template.md](../template.md).

- Split a feature into vertical slices. Each slice has its own test story and build story.
  Do not write one test story for the full feature and then all the code.
- The build story waits for the **approved test design**, not for finished tests. The tests
  are written in the loop, one at a time.
- A shared harness, such as a case runner or a database container, can be its own story.
- Protect the story for human-readable cases. Teams delete that one first, and it is the
  documentation.

## Entry points

Each project must have these from its first feature:

```bash
make test                      # all that CI runs, from a clean clone
make test-unit                 # the fast loop, less than one minute
make test-cases                # all case folders
make test-case CASE=<name>     # one case
make debug-case CASE=<name>    # one case in the debugger, without a test framework
```

The tool can be `make`, `just`, `npm run` or another one. Also add a debugger configuration
for the test at the cursor. If a developer cannot stop at a breakpoint in a failing test in
one minute, correct that before you write more tests.

## Judge the suite, not the percentage

- Use coverage to find branches that no test runs. Do not use it as a target.
- Use mutation tests on the core domain to see if the assertions are strong. See the
  `automatic-test-generation` skill.

| Symptom | Correction |
| --- | --- |
| Each test drives the HTTP endpoint | Write the behaviour list with a layer for each line |
| "Implement X (includes tests)" as one story | Give each slice its own test story |
| People run a red build again to see if it passes | Treat the flaky test as a bug. Find its hidden input |
| Six mocks, and assertions on calls | Split the unit. Test the pure part without mocks |
| The suite takes 40 minutes | Push tests down, run in parallel, move slow suites to their own command |
