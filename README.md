# Agent assets

# Quick Start

```bash
# Online repo
apm marketplace add fleskovar/agent_assets --name agent-assets

# Local copy
apm marketplace add path/to/apm.yml --name local
```

Then install packages by name, in the project that will use them:

```bash
apm install software-developer@agent-assets software-developer-python@agent-assets --target claude

# If using local
apm install skill@local
```

# 

A marketplace of skills, agents and instructions for coding agents, for
[APM](https://github.com/microsoft/apm) (`apm`).

Each folder in `packages/` is one APM package. There are three families. Each family has
one base package and some add-on packages. Install the base and the add-ons that you need.
Three `dev-flow` packages also work without their base: `dev-flow-testing`,
`dev-flow-bug-fixing` and `dev-flow-verification`. The first two are also part of
`software-developer`, so that there is one method for tests and one for bugs.
`technical-writing`, `apm-authoring` and `unity` are independent.

The `README.md` in the folder of each package lists its skills, agents and requirements.

| Package | Content |
| --- | --- |
| `software-developer` | **Base.** The clean-code agent and ponytail. Also installs `dev-flow-testing`, `dev-flow-bug-fixing` and `technical-writing` |
| `software-developer-csharp` | Clean code, design patterns and testing guides for C# and Unity |
| `software-developer-odin` | The same three guides for Odin and raylib |
| `software-developer-python` | The same three guides for Python |
| `software-developer-typescript` | The same three guides for TypeScript and JavaScript |
| `software-developer-svelte5` | The same three guides for Svelte 5. Also installs `software-developer-typescript` |
| `game-development` | Games with replays, undo, saves or multiplayer, for any engine: rules as a simulation, gameplay systems, behaviour, and the way from prototype to production. Also installs `software-developer-csharp` |
| `game-development-unity` | Unity 6: scene shell, config files, presentation, tests and CI, and when to use which library. Also installs `game-development` |
| `unity` | Unity's official agent plugin: 38 guides for Unity 6, an always-on instruction, and the MCP server of the Unity CLI. **Unity Companion License, not MIT** |
| `product-management` | **Base.** workshop-facilitation. Also installs `technical-writing` |
| `product-management-artifacts` | Discovery, problem framing, PRDs, user stories, story maps, strategy and roadmaps |
| `dev-flow` | **Base.** Grilling interview, domain modeling, deep-module vocabulary, issue-tracker setup, handoff and wait-what |
| `dev-flow-plan` | Requirements interviews, research, prototypes, specs, tickets and issue triage. Also installs `dev-flow` |
| `dev-flow-deliver` | Implementation, code review (defects, standards, spec), pull requests, quality limits, safe migrations, observability, accessibility, release and rollback, architecture upkeep and retrospectives. Also installs `dev-flow` and `dev-flow-testing` |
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

Use `--target claude,copilot,opencode` for more than one harness.

The agents have no `tools` list, because no form of that field is valid in all three harnesses.
Each agent gets the default tools of its harness. `test-design-reviewer` must not change files: OpenCode
enforces this for its edit tools, and in Claude Code and Copilot it is only an instruction to the agent.

Four packages have an always-on instruction. `software-developer`: ponytail.
`unity`: load the `using-unity` skill first for Unity work.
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

**Windows:** if an install fails with `[WinError 3]`, the path is too long. Use a project folder with a path of
less than about 70 characters, or enable long paths in Windows.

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
| Change a live database, or remove something that others use | `migrate-safely` | `dev-flow-deliver` |
| Make a feature explain itself in production | `add-observability` | `dev-flow-deliver` |
| Find defects, broken standards and missed requirements | `code-review` | `dev-flow-deliver` |
| Prove the change in the running application | `verify-change` | `dev-flow-verification` |
| Create the skill that drives your app, and its feature map | `create-verification-skill` | `dev-flow-verification` |
| Audit the feature map, for example before a release | `maintain-verification-skill` | `dev-flow-verification` |
| Audit a web interface for accessibility | `accessibility-audit` | `dev-flow-deliver` |
| Release, with a tested way back | `plan-release` | `dev-flow-deliver` |
| Agree on quality limits that nobody can lower without notice | `quality-bar` | `dev-flow-deliver` |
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

**A number has one place.** A limit for one feature is an `NFR-001` in the spec. A limit for the full
project is in `CONSTRAINTS.md`. `floor_guard.py` of the `quality-bar` skill (needs Python 3 and git)
reports each change that weakens a limit, a test or a checker.

There is no skill for a full security review. `code-review` reports the usual holes in a diff only.

## Known issues

Found in the tests of 3.1.0 on 25 December 2026, with Claude Code 2.1.302 and `claude-opus-5-6` on Windows 10.
[evals/README.md](evals/README.md) has the results and the commands.

| Issue | What to do now | Next step to troubleshoot |
| --- | --- | --- |
| `code-review` does not start for a short diff that is pasted into the chat (0 of 12 runs). The agent answers directly | Type `/code-review` | A new `description` and the `dev-flow-verification` instruction did not help. Try a longer diff, and an instruction that names this case |
| On small changes, `code-review` can do all its axes without sub-agents, and `bug-fix-workflow` can skip the `test-design-reviewer` agent. Then no independent agent examined the work | Read the end of the answer, where the agent usually says so. Ask for the sub-agents | Find out if the skill text or the CLI causes it. `implement` did start them. Add a check to the flows |
| On Windows, packages that include `dev-flow-testing` fail with `[WinError 3]` in a project folder with a path of about 90 characters | Use a path of less than about 70 characters | Shorten the example paths in `human-readable-tests`. Test if long paths in Windows also solve it |
| `product-management-artifacts` has dead links to `workshop-facilitation` if `product-management` is not installed | Install the two packages together | Decide if the package must depend on `product-management` |

## Not tested yet

- [ ] **Skills that have no test with a real job:** `pr`, `triage`, `wayfinder`, `prototype`, `retro`, `research`,
      `implement-spec`, `grill-with-docs`, `improve-codebase-architecture`, `maintain-verification-skill`, and
      all skills outside the `dev-flow` packages. The flows in [evals/flows/](evals/flows/) show what is tested.
- [ ] **Copilot and Codex:** the packages install, but no agent there used the skills.
- [ ] **`implement` after its last correction:** it passed one time only. Run its flow again.
- [ ] **`trace.py` after its last correction:** only the free tests ran, and not the flows that use it.
- [ ] **3.1.0 from GitHub:** install it by name after the push. Only 3.0.0 was tested in this way.
- [ ] **`unity`:** installed in test projects only. No agent did a Unity job with it, and the MCP server did not run,
      because the Unity CLI was not installed. Test it together with `game-development-unity`: the instruction of
      `unity` can make the agent start `using-unity` where the skills of that package fit better.
- [ ] **Too many starts:** only 6 small requests test that no skill starts. Add more.
- [ ] **Value of the skills:** compare the flows with an agent that has no skills.
- [ ] **Large projects and other models:** all flows use small projects and one model.
- [ ] **`accessibility-audit`:** a person must test a corrected page with a real screen reader.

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
├── README.md                                # for people: apm gives it to no agent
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
- If you add, rename or remove a skill or agent, update the `README.md` of the package. A free test
  compares the two.
- All packages have the same `version` as the root `apm.yml`.
- Run `apm pack` and commit `.claude-plugin/marketplace.json` with the change.
- After each change, run the free tests. If you change what a skill does or its `description`, also run
  its test with a real agent: see [evals/README.md](evals/README.md) for both.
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

The `unity` package is a copy of [unity-agent-plugin](https://github.com/Unity-Technologies/unity-agent-plugin)
by Unity Technologies, at commit `c2eab5cfcc8a55234e43e3d7935742c1e4032710`. The Unity Companion License applies to it,
and not the MIT license of this repository. Its [README](packages/unity/README.md) lists the local changes.

The dev-flow skills come from [skills](https://github.com/mattpocock/skills) by Matt Pocock
(MIT). The copies start from commit `688f28b1fffc493a91d0d92f4a41ec1a8a853194`.
These upstream skills are not included: `ask-matt`, `teach`, and all skills in `in-progress`,
`misc` and `deprecated`. Local changes, to keep when you take new upstream changes:

- `tdd` is merged into `test-driven-development`, and `diagnosing-bugs` into `bug-fix-workflow`
  and `root-cause-analysis`.
- `implement` and `implement-spec` call those skills, and `verify-change` if it is installed.
- `to-spec`, `to-tickets`, `code-review` and `pr` use requirement IDs.
- `code-review` has a third axis, Defects, and rules for findings.
- `code-review`, `pr` and `retro` ask for proof by execution.
- `product-refinement` is new. It uses `grilling` and `domain-modeling`.
- `setup-matt-pocock-skills` mentions the `pr` skill only if that skill is installed.

The skills in `dev-flow-verification` come from [pstack](https://github.com/backnotprop/pstack)
by Lauren Tan (MIT), at commit `8b6f0a1f7f2bb11009816b76701f03ed5ebb56c7`. `verify-change` and
the always-on instruction are new. Some rules in `root-cause-analysis`, `bug-fix-workflow`,
`test-driven-development`, `pr` and `retro` also come from pstack.

The Python, TypeScript, C# and Svelte guides follow the
[Google style guides](https://google.github.io/styleguide/) (CC BY 3.0) for names, layout and comments. Python and
TypeScript also follow them for imports and exceptions, and Svelte for HTML and CSS. The text and the examples
are new. Where Google states a rule, that rule applies. Where Google only permits something, a guide can be
stricter, and rules on other subjects come from this repository.

The ideas of `plan-release`, `migrate-safely`, `add-observability`, `quality-bar` and
`accessibility-audit` come from [agent-skills](https://github.com/addyosmani/agent-skills) by Addy
Osmani (MIT), at commit `702dac3bb2282d8c88c003acb15070e21331cd08`. The text is new and shorter.
`floor_guard.py` is a Python port of its floor guard, with patterns for C#, Svelte and Odin. The Defects
axis of `code-review`, `PUBLIC-APIS.md` in `codebase-design`, and some rules for slow bugs, change
specs and ADRs also come from there.
