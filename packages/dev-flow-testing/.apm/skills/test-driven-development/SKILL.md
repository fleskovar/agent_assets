---
name: test-driven-development
argument-hint: "[the feature, ticket or module to build or test]"
description: Build and test code test-first with the red, green, refactor loop, and design a suite that detects real defects. Covers seams, the five test layers, mocks, test stories and entry points. Use before you write the code, also when the function is pasted in the message and the change is one line. Use when you build a feature or change behaviour, plan or review tests, or when the user says "TDD", "test-first", "red-green-refactor" or "integration tests". For a defect, use bug-fix-workflow, which calls this skill.
---

# Test-driven development

A test states what the code must do, before the code exists. The question for each test is:
**does this test fail when the behaviour is wrong?**

Match the effort to the change. A one-rule change needs one behaviour and one loop. A new
feature needs each step below.

If `GLOSSARY.md` or `docs/adr/` exists, read the parts for this area. Use the glossary terms
in test names.

Find how this repo runs one test and the full suite: `AGENTS.md`, the README, the scripts, the CI file.
Use those commands. Do not assume a default. "0 tests ran" is not green.

## 1. List the behaviours

Write one line for each behaviour, in domain language: "Grace is inclusive at five days."
Take them from the acceptance criteria. A behaviour that you cannot state is a gap in the
requirement. Ask about it now.

If the requirement has an ID, for example `FR-001.1`, write it on the line. The test carries the
same ID, in its title, in a marker or in a comment directly above it: `# FR-001.1`.

If people who do not write code must agree to the behaviour, call the Skill tool with
"behavior-driven-development" first. Its scenario is the outer loop. This skill is the inner
loop that makes the scenario green.

**Done when:** each acceptance criterion maps to at least one behaviour, and each boundary
and failure path has its own line.

## 2. Select a seam and a layer for each behaviour

A **seam** is the public interface where a test observes behaviour. Test at seams, never
against internals.

1. Take the seams from the approved spec or ticket. If it names none, propose them, with
   what each one catches and misses, and ask the user to confirm.
2. If no user is available, use the existing seam that is closest to the rule. Record that
   choice in the ticket.
3. Give each behaviour the lowest layer that can prove it. "Lowest" selects between public
   interfaces. It never permits a test of a private function.

| Layer | Proves |
| --- | --- |
| Unit | One rule, at each branch |
| Property | An invariant, across the input space |
| Human-readable case | The expected behaviour, in data that a person can calculate |
| Integration | A real adapter obeys its port |
| End-to-end | A user can complete a critical journey |

If the interface itself is the problem, and the `codebase-design` skill is installed, call
the Skill tool with "codebase-design".

For the quantity of each layer, the test stories, and the commands that each project must
have, read [references/suite-design.md](references/suite-design.md). Read it when you plan a
feature or judge a suite.

## 3. Get the test design reviewed

Give the list, the seams and the layers to the `test-design-reviewer` agent, in a fresh
context. It uses [references/design-review.md](references/design-review.md). Start the loop
after it approves.

If the change adds one behaviour at an existing seam, do the five questions of that file
yourself. A proof-of-fix test for a bug always goes to the reviewer.

**Done when:** the verdict is "approved" and is recorded in the ticket.

## 4. Run the loop, one behaviour at a time

1. **Red.** Write one test. Run it. Read the failure message. It must name the wrong value
   and the expected value.
2. **Green.** Write only the code that makes this test pass. Run the test.
3. **Refactor.** While the tests are green, remove duplication and improve names in the code
   that you just wrote. Do not change a test in this step. Run the tests again.

Then take the next behaviour. Use what the last cycle taught you.

- **Design the full list first, but write the tests one at a time.** Tests that are written
  in bulk check imagined behaviour, because no code has corrected your model yet.
- **Keep the refactor step small.** If you want to move a seam, split a module or change
  code outside this slice, do it as separate work: in review, or in its own ticket. Do not
  mix it with a behaviour change in one commit.
- **If a test is hard to write, the design is the problem.** Six mocks show a unit with six
  jobs. A clock or a random value inside the unit is a hidden input. Correct the seam first.

The rules for the test code are in [references/good-tests.md](references/good-tests.md):
expected values, mocks, names and anti-patterns. Read it before you write the first test.

**If you only refactor**, there is no red step. First pin the present behaviour of the area with
a test or a recorded output, and see it green. A type check is not a pin. Then move in small
steps that keep the pin green. If you find a bug on the way, log it. Do not correct it in the
refactor.

## 5. Never edit an existing test to get green

Existing tests are the evidence of yesterday's behaviour. Add tests and cases freely. Change
an assertion, an expected value or an input only as one of these:

- **The requirement changed.** Stop and ask. Name the test, its old value and the new value.
- **The test cannot detect its defect, or a deeper seam replaces it.** The design review must
  approve the replacement. Keep the old test until the new one is green.

A mechanical rename is permitted.

## 6. Verify and report

Run the type checker and the affected tests during the loop. Run the full suite at the end.
Paste the real output. If you did not see a run, do not report it.

**Done when:**

- [ ] Each behaviour on the list has a test at its layer.
- [ ] You saw each new test fail for the correct reason.
- [ ] Each boundary has a test on both sides.
- [ ] The full suite passes, and no existing test changed without approval.
- [ ] One command runs the suite, and one action debugs one test.

## Related skills

- `behavior-driven-development`: Gherkin scenarios, BDD frameworks, and the link from each
  requirement to its tests.
- `human-readable-tests`: case folders that a developer can solve by hand.
- `automatic-test-generation`: properties, fuzzing and mutation tests.
- `testing-<language>`: frameworks, runners and debuggers. Each `software-developer-<language>`
  package has one.
- [template.md](template.md): test stories. [examples/sample.md](examples/sample.md): one
  feature from criteria to suite.
