# dev-flow-verification

Proves a change in the running application, the way that a user reaches it. Tests that pass are not this proof.

It creates a skill for your project, `verify-<app>`, which knows how to start and operate your application. That skill has a **feature map**: for each feature, how to reach it and what must happen. The package works alone, and it is optional.

## Install

```bash
apm install dev-flow-verification@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `create-verification-skill` | Create the `verify-<app>` skill and the feature map. Do this first |
| `verify-change` | Prove one change, and report PASS, FAIL or INCONCLUSIVE with evidence |
| `maintain-verification-skill` | Compare the full feature map with the application, for example before a release |
| `/create-formal-verification-skill` | Create a skill that proves the most critical code with a formal tool |
| `/maintain-formal-verification-skill` | Update that proof after the code changed |

A name with `/` starts only when you type it. The agent starts the others itself when they fit the task.

## Always-on instruction

`verification` tells the agent when to verify, and the order of the process: plan, build, review, verify, deliver, release. For a target other than `claude`, run `apm compile` after the installation.

The [main README](../../README.md) has the setup, the other packages and the known issues.
