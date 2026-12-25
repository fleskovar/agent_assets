# dev-flow-testing

One method for tests: test-driven and behaviour-driven development, test cases that people can read, and generated tests. It also checks that each requirement has a test that passed.

It works alone. `software-developer`, `dev-flow-deliver` and `dev-flow-bug-fixing` install it automatically.

## Install

```bash
apm install dev-flow-testing@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `test-driven-development` | Write a test that fails, make it pass, then improve the code |
| `behavior-driven-development` | Agree on behaviour with examples, write them in Gherkin, and link them to the requirements. Has guides for Python and C# |
| `human-readable-tests` | Test cases in folders with inputs, outputs and an explanation, which a person can solve on paper |
| `automatic-test-generation` | Property-based tests, fuzzing and other methods that find cases nobody thought of |

## Agents

| Name | What it does |
| --- | --- |
| `test-engineer` | Designs and writes tests |
| `test-design-reviewer` | Examines a test design before the code exists: does the test detect the failure? |

## Good to know

- `trace.py` in `behavior-driven-development` lists each requirement without a passing test. It needs Python 3.
- On Windows, the path of your project folder must be shorter than about 70 characters. If not, the installation can fail.

The [main README](../../README.md) has the setup, the other packages and the known issues.
