# agent-orchestrator

Runs a squad of coding agents on a [light-plan](https://www.npmjs.com/package/light-plan) board. Each ticket goes to the cheapest model that can do it well.

| Member | Model | Account | Work |
| --- | --- | --- | --- |
| A person | - | - | Decisions, access, and the review of each epic |
| Supervisor | Claude Fable 5.2 | Anthropic API key | Plans and assigns the work, and reviews each feature |
| Senior Developer | Claude Opus 5.6, effort `high` | Claude subscription | Debugging, performance and critical components |
| Developers, one for each language | DeepSeek V4.1 Flash 1214, effort `max` | OpenCode | All other code |
| Sub-agent `explore` | Muse Ember 1.1, effort `max` | OpenCode | Finds code for each of the agents. It is not on the board |

An agent that cannot continue asks the next member: Developer, Senior Developer, Supervisor, person.

## Install

Install it in the project, for the agent that sets up the squad and plans the work:

```bash
apm install agent-orchestrator@agent-assets --target claude
```

Then ask your agent: "Set up the squad". It runs the first command below, and explains the files that you can change. You run the second command in a terminal:

```bash
agent squad new shop developer+python developer+typescript   # writes the squad file, and adds the members to the board
agent squad up shop                                          # starts each agent in its own worktree
```

The package contains no session types and no squad file. `agent squad new` creates them. The session types of the supervisor and of the Senior Developer install the package themselves.

You need the `agent` command (`agent-sessions`) with the commands `agent squad`, and `lpm`, `gh` and `claude`.

## Skills

| Name | What it does |
| --- | --- |
| `set-up-squad` | Connect the accounts, create the squad file, start the squad, and change or repair it |
| `assign-tickets` | Select the agent or the role for a ticket, from the nature and the risk of the work |
| `review-feature` | Review a finished feature, then publish it or request corrections |

## Always-on instruction

`agent-orchestrator` tells the agent when to use each skill, and how to answer a developer that asked for help. For a target other than `claude`, run `apm compile` after the installation. The `agent` command does this itself.

## Limits

- Tested with a scripted model and a stand-in for GitHub. No real model did a ticket yet.
- The rules of assignment are a start. Compare them with the results of `agent stats` and with the corrections that the supervisor requests.

The [main README](../../README.md) has the setup, the other packages and the known issues.
