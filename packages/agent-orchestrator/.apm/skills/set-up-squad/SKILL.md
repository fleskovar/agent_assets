---
name: set-up-squad
description: Sets up a squad of coding agents in a project with the commands `asm squad new` and `asm squad up`. Connects the accounts of the models, creates and changes the squad file, and starts the agents on a light-plan (lpm) board. Use when someone wants to install, start or repair a squad. Also use to add an agent or a language, select a different board, or change the model of an agent.
---

# Set up the squad

The `asm` command creates all files. Do not write them yourself, and do not copy them from a different project.

You need `asm`, `lpm`, `apm`, `gh` and `claude`. The project needs a branch `main`, a remote `origin`, and tests that pass.

## 1. Connect the accounts

| Agent | Model in its session type | Account |
| --- | --- | --- |
| Developers | `opencode/deepseek-v4.1-flash`, effort `max` | OpenCode |
| Senior developer | `claude-agent/opus`, effort `high` | Claude subscription |
| Supervisor | `anthropic/claude-fable-5-2` | Anthropic API key |
| Sub-agent `explore` of each agent | `opencode/muse-ember-1.1#max` | OpenCode |

A person does this step, because it needs passwords. `asm` contains its own OpenCode, so the person runs these commands in the folder of the `asm` program:

```sh
npx opencode auth login opencode       # the OpenCode account
claude auth login                      # the Claude subscription, in Claude Code
npx opencode auth login claude-agent   # lets OpenCode use Claude Code
npx opencode auth login anthropic      # asks for the API key
npx opencode models                    # shows the models that you can use
```

- **Do not put the API key in `ANTHROPIC_API_KEY`.** Claude Code uses that variable before the subscription, and Opus then costs API money. The session of the senior developer does not start when the variable is set.
- **The OpenCode models are not free.** The account needs credit. If `npx opencode models` shows only names that end with `-free`, add credit. With an OpenCode Go plan, write `opencode-go/` in place of `opencode/`.
- **`opus` is a name for the newest Opus** that your Claude Code knows. In December 2026, it is Claude Opus 5.6. An update of Claude Code can change it.
- **A subscription has a usage limit.** When the limit is reached, the agent returns its ticket and stops. Start it again later.

## 2. Create the squad

1. If the project has no board, ask the person before you create one. Then run `lpm init --template scrum --local --prefix <LETTERS>`.
2. Select one developer for each language of the project. Add flavors to `developer` with `+`: `python`, `typescript`, `csharp`, `game-dev` and `unity`. For a different language, use `developer` without a flavor.
3. Find the command that runs the tests of the project.
4. Run the command with a name for the squad:

```sh
asm squad new shop developer+python developer+typescript --test-command "make test"
```

It adds these items, and never replaces a file:

| Item | Content |
| --- | --- |
| `.asm/squads/shop.squad.yml` | The agents, with their roles, session types, helpers and limits. The comments in the file explain each key |
| `.asm/session_types/*.session.yml` | The model, the instructions, the packages and the permissions |
| `.asm/guardrails/` | The checks that must pass before an agent can finish |
| `.asm/config.yml` | The preparation of the worktrees |
| Members of the board | `Human Supervisor`, one person for each agent, and one role for each type of developer |

In this example, the agents are `python-developer`, `typescript-developer`, `senior-developer` and `supervisor`. Their roles are `Python Developer`, `TypeScript Developer` and `Senior Developer`. The supervisor has no role. `lpm team` shows all members.

To get two developers of the same type, name the type two times. Their names are then `python-developer-1` and `python-developer-2`, and they share the role `Python Developer`.

## 3. Examine the files

1. In `guardrails/tests/guardrail.yml`, make sure that `run` is the test command and that it passes. While it fails, no agent can finish a ticket.
2. In `config.yml`, name the files that git ignores and that the tests need, for example `copy: [.env]`.
3. In the squad file, set `max_cost` for each agent. It is a limit in US dollars for one run.
4. Run `asm session list`. It reports each error in the session types.
5. Show the squad file to the person. After the person agrees, commit `.gitignore` and `.asm`, and push them to `main`. The agents use the files of `origin/main`.

## 4. Start the squad

The person runs this command in a terminal, in the main folder of the project. The command stays open and prints the work of all agents:

```sh
asm squad up shop                       # all agents
asm squad up shop python-developer      # only the agents that you name
```

Each agent works in the worktree `../<project>-worktrees/<agent>`. Do not edit files there. Ctrl+C stops all agents, and each one returns its ticket.

To plan together with the supervisor, use `asm session new supervisor --worktree planning`.

Do the first run with one small feature, and look at it while it works. `asm stats` shows the cost of each session type.

## Change the squad

Stop the squad, change the file, commit it and push it to `main`. Then run `asm squad up` again. It adds new agents and roles to the board.

| Change | Do this |
| --- | --- |
| One more agent | Add an entry to `agents` in the squad file |
| One more language | Add the agent, and add its flavor to the senior developer: `session_type: senior-developer+python+csharp` |
| Different names or roles | Change them in the squad file. Then delete the old members with `lpm rm <id>` |
| A different helper | Change `escalate`. It names an agent, or a person on the board |
| A different board | Write its folder in the key `board`, beside `agents`. For a path that is different on each computer, set the variable `LPM_BOARD_PATH` |
| A different model | Change `model` and `effort` in the session type. For a cheaper agent, decrease `effort` first, and compare the results with `asm stats` |
| The package of a tool, for example `cdec` | Add its command to `apm_commands` in the session type: `apm_commands: [cdec apm install]` |
| Rules for one language | Change its entry in `flavors` in the session type |

The board ignores the case of a name. Thus an agent `supervisor` and a role `Supervisor` cannot exist together.

## Repair the squad

| Symptom | Cause and solution |
| --- | --- |
| `There is no light-plan board` | Do step 2.1 |
| `The command "agent" is now "asm"` | The project uses the old names. After the person agrees, run the `mv` command of the message. In a worker file, write `[asm, provider, lpm]` |
| The session types are folders that contain `session.yml` | An earlier version of this skill copied them. Delete the folders `workers` and `session_types` of `.asm`, after the person agrees. Then do step 2 |
| `lpm worktree link` fails | Delete it from `run` in `config.yml`. The agents find the board without it |
| An agent gets no ticket | The ticket needs the status `ready`, the agent or its role as assignee, no flag, and finished dependencies |
| Each ticket goes to a helper | Run the test command in the worktree. If it fails without a change, a file is absent. Add it to `copy` or `link` in `config.yml` |
| One agent stopped, and the others work | Read its last lines. After you solve the problem, start it in a second terminal: `asm squad up <squad> <agent>` |
