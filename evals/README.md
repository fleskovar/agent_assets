# Skill tests with a real agent

`tests/` in the root contains the free tests. This folder has the tests that call a model. **They cost
money.** The packages never ship either folder.

| Test | Question | Cost of one run |
| --- | --- | --- |
| `triggers` | Does the agent start the correct skill, and no skill for a small request? | about 0.20 USD for each case |
| `flows` | Does the agent do a real job correctly in a small project with traps? A script examines the result | 0.20 to 0.90 USD, and `implement` about 1.60 USD |

```sh
# Free: scripts, links, manifests, and the checks themselves
uv run --no-project --python 3.12 --with pytest --with pytest-xdist --with pytest-bdd --with pyyaml python -m pytest tests -n 8

# Paid
uv run --no-project --python 3.12 python evals/run.py triggers --only migrate verify --runs 3 --max-cost-usd 2
uv run --no-project --python 3.12 --with pytest --with pytest-bdd python evals/run.py flows --only bug-fix --max-cost-usd 1
```

You need `uv`, git and the `claude` CLI. The script starts no new run after the cost limit. Runs that
already started can go above it. In a flow, the agent can run Python and git commands on your computer,
in a temporary project, with the `auto` permission mode. Answers and logs go to `evals/results/`, which
git ignores.

## When to run them

- **You changed the `description` of a skill:** run its trigger case, and the cases of similar skills.
- **You changed what a skill does:** run its flow. Then **read the answer** in `evals/results/`. Some of the
  best findings were in answers that passed.
- **You added a skill:** add a trigger case in `triggers.toml`, with the words of a user.
- **A run fails:** first ask if the test is wrong. In the first rounds, that was the usual cause.

## Add a flow

Create `flows/<name>/` with `project/`, `prompt.md` and `check.py`. `check()` returns a list of
`(title, passed, detail)`. Examine facts and not words where you can: run the old code on the new
database, or move a limit by one and see if a test notices. `tests/test_evals.py` proves that each check
fails when nobody did the work.

## Last result

25 December 2026, `claude-opus-5-6`, CLI 2.1.302.

| Test | Result |
| --- | --- |
| Triggers, 16 cases that must start a skill | 3 of 3 for each case, after wrong cases were corrected. `review-branch` had no branch to review in its first 3 runs, and passed 2 of them |
| Triggers, 6 small requests | 2 of 2. One README edit started `asd-ste100`, as its rule asks |
| Flows, 14 | 2 of 2 for 11 flows. `quality-bar-setup` and `spec-tickets` failed one time each because of a wrong check. `implement`: failed one time, then passed after the corrections below |

These corrections came from the first round:

- `trace.py` did not accept an ID in a comment above a test. Thus `implement` looked untested.
- `floor_guard.py` did not see a test that got a name that the runner does not find.
- `implement` left the finished ticket open.
- Three checks and three trigger cases were wrong, and not the skills.

## Limits

- A result is a sample for one model and one CLI version. It is not a guarantee.
- The projects are small. In them, `code-review` often does all axes itself and says so. It uses
  sub-agents in `implement`.
- A small diff that is pasted into the chat usually gets a direct answer without the `code-review` skill.
  This is a known failure, and it is not in the suite. Type `/code-review`.
- No run compares the result with an agent that has no skills.
- The other skills have no flow, for example `triage`, `wayfinder`, `prototype`, `retro` and `pr`.
