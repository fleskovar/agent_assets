---
name: behavior-driven-development
argument-hint: "[the feature, user story or requirement ID]"
description: Agree on behaviour with concrete examples, write them as Gherkin scenarios, and link each scenario to its requirement in the PRD or technical PRD. Use when you write or review .feature files or acceptance criteria, select a BDD framework (pytest-bdd, behave, Reqnroll), check that each requirement has a test, or when the user says "BDD", "Gherkin", "Given/When/Then" or "acceptance tests". For the code inside a scenario, use test-driven-development.
---

# Behaviour-driven development

BDD answers "do we build the correct thing?" TDD answers "does this part work?" Use both, one
inside the other:

```text
requirement FR-001 ─► examples ─► scenario, red ─┬► unit test red ─► green ─► refactor ─┐
      ▲                                          └◄──────────── repeat ◄────────────────┘
      └────────── traceability check ◄── scenario, green
```

## 1. Decide if this behaviour needs a scenario

| The behaviour | Write |
| --- | --- |
| A rule or journey that people outside the development team read or agree | A Gherkin scenario |
| A calculation with many input rows | A case folder: `human-readable-tests` |
| A branch, an edge or an error inside one module | A unit test |
| Performance, security or another quality | A normal test that carries the requirement ID |

Prove each rule in one place. Do not write a scenario and a case folder for the same rule.

**A Gherkin framework is a cost**: a second language, step code, and a build step. Add one only
if a person who does not write code reads the scenarios, or the project has `.feature` files
already. If not, use plain tests with the requirement ID. You keep the traceability and lose
nothing. Ask the user before you add the framework.

## 2. Find the examples

Do this before you write Gherkin. For each requirement, collect:

1. **Rules.** One line for each: "No fee during the grace period."
2. **Examples of each rule.** Use real values. Include one on each side of each boundary, and
   one failure.
3. **Questions.** Something that nobody can answer now. Ask the user. Do not invent the answer.

A rule without an example is not clear yet. If a requirement has more than about six rules,
it is too large. Tell the user, and suggest a split.

**Done when:** the user agreed to the examples, and no open question blocks the scenarios.

## 3. Write the scenarios

```gherkin
@FR-001
Feature: Late fees
  Customers get time to pay before a fee applies.

  Rule: No fee during the grace period

    @FR-001.1
    Scenario: The last day of grace has no fee
      Given an invoice that is 5 days overdue
      When fees are assessed
      Then the fee is 0
```

- **Say what, not how.** "When the customer pays the invoice", not "When I click #pay-btn".
  A new screen design must not change the scenario.
- **One behaviour for each scenario.** One `When`. If you need two, write two scenarios.
- **Only the facts that matter.** If a value does not change the result, leave it out.
- **`Then` is something that a user or another system can see**, not a database row or a call.
- **Use the terms of the project glossary.** One term for each concept.
- **Use `Scenario Outline` for the same rule with other values**, not to join different rules.
- **Give each scenario a unique title.** The traceability check uses it to find the result.
- **Name files after capabilities**, for example `late_fees.feature`. Do not name them after
  tickets. A ticket closes, but the behaviour stays.

Get the scenarios reviewed as a test design: `test-driven-development`, step 3.

## 4. Automate from the outside in

1. Run the scenario. It must be red because the behaviour is missing, not because a step is
   undefined.
2. Build the behaviour with `test-driven-development`: unit tests inside, until the scenario is
   green.
3. Keep step functions thin. They translate words into one call to the application. Logic goes
   in the application, or in a driver class that the steps share.
4. Call the application below the user interface when that can prove the rule. Keep browser
   scenarios for a few critical journeys.
5. Start each scenario from its own state. A scenario never needs another one to run first.

| Language | Recommended | Guide |
| --- | --- | --- |
| Python | `pytest-bdd` | [references/python.md](references/python.md) |
| C# | Reqnroll. Not SpecFlow, which has ended | [references/csharp.md](references/csharp.md) |
| Other | The Cucumber implementation for that language | The same rules apply |

Read the guide before you set up a project. **Each framework can report success for a scenario
that it did not check.** The guides show how to prevent that.

## 5. Prove that each requirement is covered

Each requirement has a permanent ID, and each test carries the ID that it proves. The check
compares the documents, the tests and the test results:

```bash
python <this skill>/scripts/trace.py --docs docs/prd.md docs/tprd.md \
  --tests features tests --results report.xml
```

It fails if a requirement has no test, or if its test failed, was skipped or did not run. It
also fails if a test names a requirement that does not exist. Read
[references/traceability.md](references/traceability.md) for the ID rules, technical
requirements, waivers and CI.

A tag is only a claim. **Read the scenario and ask: if this requirement was broken, would this
scenario fail?** The script cannot answer that.

**Done when:**

- [ ] Each acceptance criterion has an ID, and an example that the user agreed to.
- [ ] You saw each new scenario red for the correct reason, then green.
- [ ] No scenario is undefined, skipped or not bound to a test.
- [ ] `trace.py` exits with 0 with `--results`, or you told the user which requirements have no
      proof.
