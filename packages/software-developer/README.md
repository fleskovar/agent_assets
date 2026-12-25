# software-developer

The common part of the `software-developer` packages: an agent that writes clean code, and the ponytail rules, which keep code as small as possible. It also installs `dev-flow-testing`, `dev-flow-bug-fixing` and `technical-writing`.

Add the package of your language: `software-developer-csharp`, `-odin`, `-python`, `-svelte5` or `-typescript`.

## Install

```bash
apm install software-developer@agent-assets software-developer-python@agent-assets --target claude
```

## Agents

| Name | What it does |
| --- | --- |
| `clean-code-developer` | Writes and improves code to a strict standard: pure business logic, clear names, and effects at the edges |

## Skills

| Name | What it does |
| --- | --- |
| `ponytail` | Find the smallest solution that works |
| `ponytail-review` | Find what a change can delete |
| `ponytail-audit` | The same for the full repository |
| `ponytail-debt` | List the deliberate shortcuts, which `ponytail:` comments mark |
| `ponytail-gain` | Show the measured effect of ponytail |
| `ponytail-help` | Show all modes and commands |

## Always-on instruction

`ponytail` applies its rules in each session. `technical-writing` adds a second one, for technical English. For a target other than `claude`, run `apm compile` after the installation.

## Good to know

- `ponytail` looks for code that is not necessary. It does not look for bugs. For those, use `code-review` of `dev-flow-deliver`.

The [main README](../../README.md) has the setup, the other packages and the known issues.
