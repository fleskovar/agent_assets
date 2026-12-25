# software-developer-typescript

Guides for TypeScript and JavaScript.

## Install

```bash
apm install software-developer@agent-assets software-developer-typescript@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `clean-code-typescript` | TypeScript in the Google style that reads like clear Python or C#: descriptive names, flat code with named steps, strict types without `any`, and classes with constructor injection. Includes an ESLint configuration and a worked example |
| `design-patterns-typescript` | Design patterns as small classes, plain functions and unions, without closure factories |
| `testing-typescript` | Tests with Vitest, fast-check, MSW, Testcontainers and Playwright |

## Good to know

- Install it together with `software-developer`. The guides apply the standard of its `clean-code-developer` agent to TypeScript.
- `eslint.config.mjs` in the `assets` folder of `clean-code-typescript` makes the linter enforce the guide. The agent does not add it to an existing project unless you agree.
- `software-developer-svelte5` installs this package automatically.

The [main README](../../README.md) has the setup, the other packages and the known issues.
