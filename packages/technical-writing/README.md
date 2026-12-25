# technical-writing

Writes technical English that nobody can misread. It uses the rules of ASD-STE100 Simplified Technical English: short sentences, one meaning for each word, and an actor for each action.

`software-developer` and `product-management` install it automatically.

## Install

```bash
apm install technical-writing@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `asd-ste100` | Write, rewrite and check documentation, error messages, commit messages and prompts |

## Always-on instruction

`asd-ste100` tells the agent to use the skill for all technical English. For a target other than `claude`, run `apm compile` after the installation.

## Good to know

- The skill has a linter, `ste-lint.py`. It needs Python 3.
- It is not for creative or marketing text.

The [main README](../../README.md) has the setup, the other packages and the known issues.
