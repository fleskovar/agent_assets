# dev-flow-deliver

From a ticket to a release: build, review, pull request, safe changes to live systems, and release. It also installs `dev-flow` and `dev-flow-testing`.

## Install

```bash
apm install dev-flow-deliver@agent-assets --target claude
```

## Build and review

| Name | What it does |
| --- | --- |
| `/implement` | Build one ticket with tests, review it, and close the ticket |
| `/implement-spec` | Build all tickets of a spec on one branch |
| `code-review` | Review a branch for defects, for the standards of the repository and against the spec |
| `pr` | Write the text of a pull request |

## Production

| Name | What it does |
| --- | --- |
| `migrate-safely` | Change a live database, or remove an API or feature, without downtime or lost data |
| `add-observability` | Add logs, metrics and alerts that answer the questions of the person on call |
| `accessibility-audit` | Examine a web interface against WCAG 2.2 AA, and correct it |
| `plan-release` | Decide go or no-go, the version and changelog, the rollout, and the way back |

## Upkeep

| Name | What it does |
| --- | --- |
| `quality-bar` | Agree on quality limits in `CONSTRAINTS.md`. Its script `floor_guard.py` reports each change that weakens a limit or a test |
| `/improve-codebase-architecture` | Find modules that a better design can simplify, and show them in a report |
| `/retro` | Learn from a coding session |
| `wizard` | Write a script that guides a person through steps that an agent cannot do |
| `writing-for-agents` | Write skills, `AGENTS.md` and `CLAUDE.md` |

A name with `/` starts only when you type it. The agent starts the others itself when they fit the task.

## Good to know

- `floor_guard.py` needs Python 3 and git.
- `code-review` reports the usual security holes in a change. It is not a full security review.
- Claude Code has a skill of its own with the name `code-review`. The main README says how to prevent the conflict.
- If `dev-flow-bug-fixing` or `dev-flow-verification` is installed, `/implement` also uses it.

The [main README](../../README.md) has the setup, the other packages and the known issues.
