---
name: set-up-squad
description: Sets up a squad of coding agents in a project. Adds the roles to the light-plan (lpm) board, connects the model of each role, and copies the session types and worker files of the `agent` command. Use when someone wants to install, start or repair a squad, add a developer, or change the model of a role.
---

# Set up the squad

You need `agent`, `lpm`, `apm`, `gh` and `claude`, and a project with a branch `main` and a remote `origin`.

## 1. Connect the accounts

| Role | `model` in `session.yml` | Account |
| --- | --- | --- |
| Sub-agent `explore` | `opencode/muse-ember-1.1#max` | OpenCode |
| Developer | `opencode/deepseek-v4.1-flash`, effort `max` | OpenCode |
| Senior Developer | `claude-agent/opus`, effort `high` | Claude subscription |
| Supervisor | `anthropic/claude-fable-5-2` | Anthropic API key |

A person does this step, because it needs passwords. `agent` contains its own OpenCode, so run these commands in the folder of the `agent` program:

```sh
npx opencode auth login opencode       # the OpenCode account
claude auth login                      # the Claude subscription, in Claude Code
npx opencode auth login claude-agent   # lets OpenCode use Claude Code
npx opencode auth login anthropic      # asks for the API key
npx opencode models                    # shows the models that you can use
```

- **Do not put the API key in `ANTHROPIC_API_KEY`.** Claude Code uses that variable before the subscription, and Opus then costs API money. The session of the Senior Developer does not start when the variable is set.
- **The OpenCode models are not free.** The account needs credit. If `npx opencode models` shows only names that end with `-free`, add credit. With an OpenCode Go plan, write `opencode-go/` in place of `opencode/`.
- **`opus` is a name for the newest Opus** that your Claude Code knows. In December 2026, it is Claude Opus 5.6. An update of Claude Code can change it.
- **A subscription has a usage limit.** When the limit is reached, the worker returns the ticket and stops. Start it again later.

## 2. Add the roles to the board

`lpm team` shows the roles that exist. Create only those that are absent:

```sh
lpm new person "<name of the person>" --set discipline="decisions, access, review of epics"
lpm new person "Supervisor" --set discipline="planning, assignment, review of features"
lpm new person "Senior Developer" --set discipline="debugging, performance, critical components"
lpm new person "Developer" --set discipline="general code, tests, documents"
```

Use the type `person` for the agents too. Do not use a pool (`role`), because two developers of a pool can take tickets of the same feature. Its commits are then in two branches.

## 3. Copy the files

Copy the content of [assets/agent_sessions](assets/agent_sessions) to `.agent_sessions` in the project. Do not replace a file that exists. Compare it, and ask the person.

Then change these values:

1. In `workers/`, replace `ID_OF_PERSON`, `ID_OF_SUPERVISOR`, `ID_OF_SENIOR` and `ID_OF_DEVELOPER` with the ids of `lpm team`, for example `RS-2`. A name does not work.
2. In `guardrails/tests/guardrail.yml`, write the test command of the project.
3. In `session_types/`, add the package for the language, for example `fleskovar/agent_assets/packages/software-developer-typescript`.
4. In `config.yml`, name the files that git ignores and that the tests need.

`agent session list` checks the files. Commit `.agent_sessions` and push it to `main`, because the workers use the files of `origin/main`.

## 4. Start the workers

Use one terminal for each worker, in the main folder of the project:

```sh
agent run developer --worktree developer
agent run senior-developer --worktree senior-developer
LPM_USER=<id of the supervisor> agent run supervisor --worktree supervisor
```

To plan together with the supervisor, use `agent session new supervisor --worktree planning`.

Do the first run with one small feature, and look at it while it works. `agent stats` shows the cost of each session type.

## Change the squad

- **A second developer:** add a person, copy `workers/developer.yml` with the new id, and start it with a new worktree.
- **A different model:** change `model` in `session.yml`. Change the tables in the skill `assign-tickets` too, because the supervisor reads them.
- **A cheaper supervisor or Senior Developer:** lower `effort` first. Then compare the results with `agent stats`.
