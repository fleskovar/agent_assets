# Agent assets

A marketplace of skills, agents and instructions for coding agents, for
[APM](https://github.com/microsoft/apm) (`apm`).

Each folder in `packages/` is one APM package. There are two families. Each family has
one base package and some add-on packages. Install the base and the add-ons that you need.
`apm-authoring` is independent.

| Package | Content |
| --- | --- |
| `software-developer` | **Base.** Craft agents, TDD, human-readable tests, bug-fix workflow, ponytail, simple-english, and wording rules |
| `software-developer-csharp` | Clean code, design patterns and testing guides for C# and Unity |
| `software-developer-odin` | The same three guides for Odin and raylib |
| `software-developer-python` | The same three guides for Python |
| `software-developer-typescript` | The same three guides for TypeScript and JavaScript |
| `software-developer-svelte5` | The same three guides for Svelte 5. Also installs `software-developer-typescript` |
| `product-management` | **Base.** simple-english and workshop-facilitation |
| `product-management-artifacts` | Discovery, problem framing, PRDs, user stories, story maps, strategy and roadmaps |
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

`software-developer` has two always-on instructions: ponytail and the wording rules. In a
project that has only the `claude` target, `apm install` puts them in `.claude/rules/` and
you are done. For all other targets, also run `apm compile`. It writes the instructions to
`AGENTS.md`.

You can also install a package without the marketplace. Use
`fleskovar/agent_assets/packages/software-developer`, or the path of the package folder in a
local clone.

Use `apm` to install these packages. The plugin commands of Claude Code and Copilot CLI
cannot load them, because the content is in `.apm/`.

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
