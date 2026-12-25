# dev-flow

The common part of the `dev-flow` packages. It contains the skills that are not specific to one stage: how to interview, how to name things, how to design a module, and how to connect to your issue tracker.

`dev-flow-plan` and `dev-flow-deliver` install it automatically.

## Install

```bash
apm install dev-flow@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `/setup-matt-pocock-skills` | Record the issue tracker, triage labels and domain documents of a repository. Run it one time in each repository |
| `grilling` | Ask you hard questions about a plan, one after the other, until it is clear |
| `domain-modeling` | Keep a glossary of the domain words, and record decisions (ADRs) |
| `codebase-design` | Design a module or a public API with a small interface that hides much. Includes safe retries and changes that do not break users |
| `/handoff` | Write a document with which another agent can continue this session |
| `/wait-what` | Ask the agent to explain its last message again, more clearly |

A name with `/` starts only when you type it. The agent starts the others itself when they fit the task.

The [main README](../../README.md) has the setup, the other packages and the known issues.
