# Agent assets

A marketplace of skills, agents and instructions for coding agents, for
[APM](https://github.com/microsoft/apm) (`apm`).

Each folder in `packages/` is one APM package. There are three families. Each family has
one base package and some add-on packages. Install the base and the add-ons that you need.
Three `dev-flow` packages also work without their base: `dev-flow-testing`,
`dev-flow-bug-fixing` and `dev-flow-verification`. The first two are also part of
`software-developer`, so that there is one method for tests and one for bugs.
`technical-writing` and `apm-authoring` are independent.

| Package | Content |
| --- | --- |
| `software-developer` | **Base.** The clean-code agent and ponytail. Also installs `dev-flow-testing`, `dev-flow-bug-fixing` and `technical-writing` |
| `software-developer-csharp` | Clean code, design patterns and testing guides for C# and Unity |
| `software-developer-odin` | The same three guides for Odin and raylib |
| `software-developer-python` | The same three guides for Python |
| `software-developer-typescript` | The same three guides for TypeScript and JavaScript |
| `software-developer-svelte5` | The same three guides for Svelte 5. Also installs `software-developer-typescript` |
| `product-management` | **Base.** workshop-facilitation. Also installs `technical-writing` |
| `product-management-artifacts` | Discovery, problem framing, PRDs, user stories, story maps, strategy and roadmaps |
| `dev-flow` | **Base.** Grilling interview, domain modeling, deep-module vocabulary, issue-tracker setup, handoff and wait-what |
| `dev-flow-plan` | Requirements interviews, research, prototypes, specs, tickets and issue triage. Also installs `dev-flow` |
| `dev-flow-deliver` | Implementation, code review, pull requests, architecture upkeep and retrospectives. Also installs `dev-flow` and `dev-flow-testing` |
| `dev-flow-testing` | TDD, BDD with Gherkin, human-readable cases, generated tests, test agents, and a check that each PRD requirement has a passing test (needs Python 3) |
| `dev-flow-bug-fixing` | One workflow for each bug: log it on the board, reproduce it, prove the root cause, write a failing test, fix. Also installs `dev-flow-testing` |
| `dev-flow-verification` | Optional. Prove each change in the running application, with a feature map of your app and an always-on instruction for the order of the process |
| `technical-writing` | asd-ste100: rewrite ambiguous English into Simplified Technical English, with a linter (needs Python 3) and an always-on instruction to use the skill |
| `apm-authoring` | How to write APM packages, ship them inside your own tool, and keep an APM marketplace up to date |

## Install

Add the marketplace one time on each machine:

```bash
apm marketplace add fleskovar/agent_assets --name agent-assets
```

Then install packages by name, in the project that will use them:

```bash
apm install software-developer@agent-assets software-developer-python@agent-assets --target claude
```

`apm marketplace browse agent-assets` shows all packages.

Use `--target claude,copilot` for more than one harness.

Three packages have an always-on instruction. `software-developer`: ponytail.
`technical-writing`: use the asd-ste100 skill for all technical English. `software-developer`
and `product-management` also install that one. `dev-flow-verification`: verify each change in
the running application, and the order of the process. In a project that has only the `claude` target, `apm install` puts them in `.claude/rules/` and
you are done. For all other targets, also run `apm compile`. It writes the instructions to
`AGENTS.md`.

You can also install a package without the marketplace. Use
`fleskovar/agent_assets/packages/software-developer`, or the path of the package folder in a
local clone.

Use `apm` to install these packages. The plugin commands of Claude Code and Copilot CLI
cannot load them, because the content is in `.apm/`.

## Use the dev-flow packages

```bash
apm install dev-flow-plan@agent-assets dev-flow-deliver@agent-assets dev-flow-bug-fixing@agent-assets dev-flow-verification@agent-assets --target claude
```

Run `/setup-matt-pocock-skills` one time in each repository. It records your issue tracker
(GitHub, GitLab, local files or other). Run it again if you add `dev-flow-plan` later,
because it creates the triage labels only when `triage` is installed.

| Step | Skill | Package |
| --- | --- | --- |
| Make an idea clear | `/grill-with-docs`, or `/wayfinder` if the work is too large for one session | `dev-flow-plan` |
| Write the spec, then the tickets | `/to-spec`, then `/to-tickets` | `dev-flow-plan` |
| Agree on behaviour with examples, and link tests to requirements | `behavior-driven-development` | `dev-flow-testing` |
| Build one ticket, or the full spec | `/implement` or `/implement-spec` | `dev-flow-deliver` |
| Prove the change in the running application | `verify-change` | `dev-flow-verification` |
| Create the skill that drives your app, and its feature map | `create-verification-skill` | `dev-flow-verification` |
| Audit the feature map, for example before a release | `maintain-verification-skill` | `dev-flow-verification` |
| Learn from the session | `/retro` | `dev-flow-deliver` |
| Process issues from other people | `/triage`, then `/implement` | `dev-flow-plan`, then `dev-flow-deliver` |
| Fix a bug | `bug-fix-workflow`, which calls `root-cause-analysis` | `dev-flow-bug-fixing` |

**Requirement IDs connect the steps.** The PRD or spec gives each requirement a permanent ID,
such as `FR-001.1`. The ticket, the test, the feature map and the pull request use the same ID.
The `behavior-driven-development` skill has a script that reports each requirement without a
passing test.

**Skills with the same name as a built-in.** Claude Code has built-in skills named
`code-review` and `prototype`. Copilot has a built-in `/research` command. The dev-flow
skills call their own versions by these names. In Claude Code, set
`"disableBundledSkills": true` in `~/.claude/settings.json` to prevent the conflict. This
setting disables all bundled skills.

## Migrate from 2.x to 3.0

Update all packages of this marketplace together.

| Before | Now |
| --- | --- |
| `test-driven-development`, `human-readable-tests`, `automatic-test-generation`, and the agents `test-engineer` and `test-design-reviewer` in `software-developer` | In `dev-flow-testing`. `software-developer` installs it |
| `bug-fix-workflow` and the agent `bug-fixer` in `software-developer` | In `dev-flow-bug-fixing`. `software-developer` installs it |
| `simple-english`, and the wording rules | `asd-ste100` in `technical-writing`. Both families install it |

## Migrate from hcm flavors

Uninstall the old bundle with `hcm uninstall` first.

| Before | Now |
| --- | --- |
| `hcm install software-developer --flavor python` | `apm install software-developer@agent-assets software-developer-python@agent-assets` |
| `hcm install software-developer --flavor svelte5 typescript` | `apm install software-developer@agent-assets software-developer-svelte5@agent-assets` |
| `hcm install software-developer` | The base and all five language packages |
| `hcm install product-management --flavor artifacts` | `apm install product-management@agent-assets product-management-artifacts@agent-assets` |
| `hcm install product-management --flavor lpm` | Use the package that light-plan ships: `lpm apm install --type pm` |
| `hcm install product-management` | `apm install product-management@agent-assets product-management-artifacts@agent-assets` |

## Add or change a package

```
packages/<name>/
├── apm.yml                                  # name, version, dependencies, MCP servers
└── .apm/
    ├── skills/<skill>/SKILL.md
    ├── agents/<agent>.agent.md
    └── instructions/<rule>.instructions.md  # no applyTo: always-on
```

- Put a file in the base only if each install of that family needs it.
- Do not cite an add-on skill from the `product-management` base. That link breaks when the
  add-on is not installed.
- Put each skill in one package only. If two families need it, both depend on that package.
- If a skill calls a skill of a package that it does not depend on, write "if installed".
- Add each new package to `marketplace.packages` in the root `apm.yml`, and to the table in
  this README.
- All packages have the same `version` as the root `apm.yml`.
- Run `apm pack` and commit `.claude-plugin/marketplace.json` with the change.
- Before a release, run `apm pack --check-versions --check-clean`.

The `apm-authoring` package has the full instructions for agents. Install it when you work on
this repository or on a different marketplace:

```bash
apm install apm-authoring@agent-assets --target claude
```

## Credits

The product-management skills come from
[Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) by Dean Peters.

The asd-ste100 skill comes from
[asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) by Dustin Yuchen Teng (MIT).
Its `SKILL.md` names the upstream commit that this copy starts from. Compare with that commit
before you take new upstream changes.

The dev-flow skills come from [skills](https://github.com/mattpocock/skills) by Matt Pocock
(MIT). The copies start from commit `688f28b1fffc493a91d0d92f4a41ec1a8a853194`.
These upstream skills are not included: `ask-matt`, `teach`, and all skills in `in-progress`,
`misc` and `deprecated`. Local changes, to keep when you take new upstream changes:

- `tdd` is merged into `test-driven-development`, and `diagnosing-bugs` into `bug-fix-workflow`
  and `root-cause-analysis`.
- `implement` and `implement-spec` call those skills, and `verify-change` if it is installed.
- `to-spec`, `to-tickets`, `code-review` and `pr` use requirement IDs.
- `code-review`, `pr` and `retro` ask for proof by execution.
- `setup-matt-pocock-skills` mentions the `pr` skill only if that skill is installed.

The skills in `dev-flow-verification` come from [pstack](https://github.com/backnotprop/pstack)
by Lauren Tan (MIT), at commit `8b6f0a1f7f2bb11009816b76701f03ed5ebb56c7`. `verify-change` and
the always-on instruction are new. Some rules in `root-cause-analysis`, `bug-fix-workflow`,
`test-driven-development`, `pr` and `retro` also come from pstack.
