# Link requirements to tests

```text
PRD                    Technical PRD (TPRD)          Tests
FR-001  Late fees  ◄── TR-001 (for FR-001)  ◄── plain test with TR-001
 ├ FR-001.1        ◄──────────────────────────── scenario with @FR-001.1
 └ FR-001.2        ◄──────────────────────────── scenario with @FR-001.2
NFR-001 Speed      ◄──────────────────────────── performance test with NFR-001
```

## The IDs

| ID | Document | Meaning |
| --- | --- | --- |
| `FR-001` | PRD | One feature or user story |
| `FR-001.1` | PRD | One acceptance criterion of that story |
| `NFR-001` | PRD or TPRD | A quality with a number: speed, security, availability |
| `TR-001` | TPRD | A technical requirement. It names the requirement that it serves |

- **An ID is permanent.** Never use it again and never renumber. If you remove a requirement,
  write `(retired in v2)` after its text.
- If you change the meaning of a requirement, give it a new ID and retire the old one. If not,
  an old test appears to prove the new text.
- Write the ID at the start of a heading, a list item or a table row. `trace.py` reads these:

```markdown
### FR-001: Late fees
- [ ] FR-001.1: The last day of grace has no fee
- [ ] FR-001.2: The fee starts on day 6
- NFR-001: 10 000 invoices are assessed in less than 2 s

| TR-001 | Fees are stored as integers of minor units (for FR-001) |
```

In a user story, `- **Scenario:** FR-001.1: <title>` also counts. If two documents contain the
same ID, the first one after `--docs` has the text that counts. Put the PRD first.

**A change spec** (a small document for a change to a released feature) keeps the IDs of the original.
Give both files, the change spec first, because its text is the newer one:
`--docs docs/change-late-fees.md docs/prd.md`.

If the requirements are on a board, use the same format in the issue text. Export the text to a
file for the check, for example `gh issue view 12 --json body --jq .body > spec.md`. The issue
refers to its tests through the ID and not through a file path, because paths change. If the
project already has other permanent IDs, change the `ID` pattern at the top of `trace.py`.

## The technical PRD

The PRD says what the user gets. The TPRD says what the system must do to make that possible. A
spec from `/to-spec` can be the TPRD, if that skill is installed (package `dev-flow-plan`).

- Each `TR` contains `(for FR-001)` or `(for NFR-001)`. A technical requirement that serves
  nothing is scope that nobody asked for. Ask about it.
- Do not copy the acceptance criteria of the PRD into the TPRD. Refer to their IDs.
- Prove `TR` items with unit or integration tests. They are rarely good scenarios, because no
  user sees them.

## How each test carries its ID

| Test | Link |
| --- | --- |
| Scenario | A tag above it: `@FR-001.1` |
| pytest | `@pytest.mark.req("NFR-001")` |
| xUnit, NUnit | `[Trait("Category", "NFR-001")]`, `[Category("NFR-001")]` |
| Vitest, Playwright | In the title: `it("rejects an expired card [FR-004.2]")` |
| Other test code | A comment that starts with the ID, directly above the test: `# FR-001.2` |
| Case folder | A line in its README: `**Requirement:** FR-001.2` |

Put the ID on each test, not on the class. One requirement can have many tests. One test
usually proves one requirement.

## The status of each requirement

| Status | Meaning | Do this |
| --- | --- | --- |
| `passed` | Each linked test ran and passed | Nothing |
| `NO TEST` | Nothing carries the ID | Write the test, or add a waiver |
| `NOT RUN` | A test names it, but the report does not contain that test | Bind the feature file, or correct the test command |
| `SKIPPED`, `FAILED` | The report says so | Correct it. A skipped test proves nothing |
| `waived` | The requirement text contains `(no test: <reason>)` | Get the agreement of the user for each one |
| `linked` | You did not give `--results` | Run the tests and add the report |

A parent with criteria shows `see n criteria`. Its criteria carry the proof.

`trace.py` finds a result by the title of the scenario or the name of the test. If the name in
the report is different, it says `NOT RUN`. It does not guess.

## When to run it

- **When the scenarios are written:** without `--results`. It shows the requirements that have
  no scenario yet. At this time, that is the to-do list.
- **Before a pull request, and in CI after the tests:** with `--results`. Copy the script into
  the repository, so that CI has it.
- **When a requirement changes:** search for its ID. The result is the list of tests to review.

Do not maintain a matrix by hand and do not commit the output. Generate it, because a stored
table becomes wrong. CI can keep it as an artifact of the build.
