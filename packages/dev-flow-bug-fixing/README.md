# dev-flow-bug-fixing

One workflow for each bug: log it on the board, reproduce it, prove the root cause, write a test that fails, and only then correct it. This prevents a correction of the symptom only. It also installs `dev-flow-testing`.

## Install

```bash
apm install dev-flow-bug-fixing@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `bug-fix-workflow` | The full process, from the report to the proof that the bug is gone |
| `root-cause-analysis` | Find the real cause with experiments, and explain why no test found the bug |

## Agents

| Name | What it does |
| --- | --- |
| `bug-fixer` | Takes one bug through the workflow |

## Good to know

- It finds your board itself: `.lpm`, the documented tracker, GitHub or GitLab. If there is none, it asks you. If you are not available, it writes to `.scratch/bugs/`.

The [main README](../../README.md) has the setup, the other packages and the known issues.
