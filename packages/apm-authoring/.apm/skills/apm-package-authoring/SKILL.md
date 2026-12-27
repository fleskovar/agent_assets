---
name: apm-package-authoring
description: Write or change a package for APM, the Microsoft Agent Package Manager (`apm`). Use when the task is to create an APM package, add a skill, agent, instruction or MCP server to one, write a package `apm.yml`, split a package into a base and add-ons, or find out why a packaged file does not reach the harness. To list or release a package in a marketplace, use apm-marketplace. To ship a package inside a CLI, library or app, use apm-ship-with-tool.
---

# Write an APM package

An APM package is a folder with an `apm.yml` file and a `.apm/` folder. `apm install`
copies the content of `.apm/` to the folders that each harness reads.

## Procedure

1. Read the `apm.yml` and one skill of an existing package in the same repository. Use the
   same conventions.
2. Decide where the content belongs. See [Base or add-on](#base-or-add-on).
3. Create the files. See [Layout](#layout).
4. Write `apm.yml`. See [Manifest](#manifest).
5. Install the package in a scratch project. See [Test](#test).
6. If the repository is a marketplace, use the `apm-marketplace` skill to list the package.

## Layout

```
my-package/
├── apm.yml
└── .apm/
    ├── skills/<name>/SKILL.md               # plus references/, scripts/, assets/
    ├── agents/<name>.agent.md
    ├── instructions/<name>.instructions.md
    ├── prompts/<name>.prompt.md             # slash commands
    └── hooks/<name>.json
```

- Give the folder the same name as the package. Give each package folder a unique name.
- Do not commit the output of `apm install` (`.claude/`, `.agents/`, `apm_modules/`) as
  package source. The source is `.apm/`.

### Skills

- The `name` field must equal the folder name. Use lowercase letters, digits and hyphens.
- Write the `description` as a trigger: what the skill does, then "Use when ...". The
  harness reads only this field when it selects a skill.
- Put long reference text in `references/` and link to it from `SKILL.md`.
- Skill names share one folder after installation, across all packages. If two packages
  have a skill with the same name, only one copy is installed.

### Agents

- APM copies the file without a change to Claude Code, Copilot and OpenCode. The frontmatter must be
  valid in all of them.
- Write `name`, `description` and `mode: all`. Without `mode`, OpenCode does not let a different agent
  start this one. Claude Code ignores the field. Copilot ignores it too, but shows a warning.
- Do not write `tools`. Claude Code and Copilot read a list of names, but OpenCode reads a mapping and
  rejects the agent if it gets a list. Without `tools`, the agent gets the default tools of its harness.
- Do not write `model`. Each harness has different model names.
- Do not write a field for Claude Code only, for example `disallowedTools`. OpenCode adds each field that
  it does not know to the request to the model.
- For an agent that must not change files, say so in the body. Also write `permission:` with `edit: deny`.
  Only OpenCode enforces that field.
- An agent refers to an MCP tool as `mcp__<server>__<tool>`. If you rename the server, that
  reference breaks.

### Instructions

| Purpose | `applyTo` |
| --- | --- |
| Rule for some files | A glob, for example `"**/*.py"` |
| Rule that is always on | Leave the field out |

Do not use `applyTo: "**"` for a rule that is always on. Claude Code then gets a rule with
`paths:`, and loads it only when it works with a file. `apm compile` prints a warning about
the missing field. Ignore that warning.

Do not put always-on text in `.apm/context/`. That folder is only for files that an
instruction links to.

A project that has only the `claude` target gets instructions from `apm install`. Other
harnesses can also need `apm compile`, which writes `AGENTS.md`. Tell the users of the
package.

### Links

- A relative link to a file in the same package works. APM corrects it if necessary.
- A link to a skill in another package works only when both packages are installed. Write it
  as `../<skill>/SKILL.md`, because all skills land in the same folder.

## Manifest

```yaml
name: my-package
version: 1.0.0
description: One or two sentences that tell a person what the package gives.
author: your-name
includes: auto
```

- `includes: auto` publishes all content of `.apm/`.
- Leave `targets:` out. That field limits the harnesses that get the package.
- Start `version` at the version that the repository uses. The `apm-marketplace` skill has
  the version rules.

### Dependencies

```yaml
dependencies:
  apm:
    - ../sibling-package           # a package in the same repository
    - owner/repo#v1.2.0            # a package in a different repository
  mcp:
    - name: my-server
      registry: false              # not from an MCP registry
      transport: stdio
      command: my-command
      args: [serve]
      env:
        API_TOKEN: "${API_TOKEN}"  # a reference, never the secret
```

- A relative path also works for users who install from git. It must stay in the repository.
- APM holds back a self-defined MCP server when the package is only a dependency of another
  package. The user must approve it, or install the package directly. For this reason, do
  not hide a package with an MCP server behind a dependency.
- If two packages declare an MCP server with the same name, only one is installed. The
  order on the command line does not select it. A declaration in the `apm.yml` of the
  project wins. Write this in the README.

## Base or add-on

APM has no option to install variants of a package. Use a base package and add-ons:

- **Base** (`my-kit`): content that each user needs.
- **Add-on** (`my-kit-python`): content for one variant. The user installs both packages.

Rules:

- An add-on can refer to the base. If the base refers to an add-on, the text must still make
  sense without that add-on.
- Keep files that refer to each other in the same package.
- Add a dependency only when the package is not usable without it.

## Test

Use an empty scratch folder. Do not run `apm install` in the package repository.

```bash
mkdir scratch && cd scratch
apm install <path to the package> --target claude,copilot
apm compile          # only if the package has instructions
apm audit
```

Then examine the result:

1. The output shows the correct number of skills, agents and instructions.
2. Each file is in the harness folder, for example `.claude/skills/<name>/SKILL.md`.
3. The frontmatter of agents and rules is correct after the conversion.
4. `.mcp.json` has the MCP server.
5. `apm audit` finds no drift and no hidden characters.

Test an add-on together with its base. If the package has instructions, test again in a new
folder with `--target claude` only, because the result is different.

## Common problems

| Symptom | Cause |
| --- | --- |
| A rule for Claude Code does not load at the start | `applyTo: "**"` is set |
| Instructions are not in `AGENTS.md` | The project has only the `claude` target, or `apm compile` did not run |
| An MCP server is missing | It comes from a dependency and waits for approval |
| The wrong skill or MCP server is installed | Two packages use the same name |
| `No harness detected` | Add `--target`, or set `targets:` in the `apm.yml` of the project |

For all fields, see the
[manifest schema](https://microsoft.github.io/apm/reference/manifest-schema/) and the
[package guide](https://microsoft.github.io/apm/producer/create-a-package/).
