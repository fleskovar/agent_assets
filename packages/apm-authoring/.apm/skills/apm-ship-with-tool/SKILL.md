---
name: apm-ship-with-tool
description: Ship APM packages (Agent Package Manager, `apm`) inside your own CLI, library or app, and install them from the folder where the tool is installed. Use when a tool must bring its own skills, agents, instructions or MCP server, when you add a command such as `my-tool apm install`, when an install leaves unnecessary files in the project, or when users must be able to remove the package with `apm` alone. To write the content of the package, use apm-package-authoring. To publish packages in a marketplace, use apm-marketplace.
---

# Ship an APM package with your tool

Put the finished APM package inside the distributable of the tool. Then run `apm install`
with the path of that folder. The project gets no copy that your tool must manage, and `apm`
owns the update and the uninstall.

```
my-tool (installed)                          project
└── dist/apm/my-tool/        apm install     ├── apm.yml          the path of the package
    ├── apm.yml            ───────────────►  ├── apm.lock.yaml    the hash of each file
    └── .apm/                                └── .claude/, .mcp.json, ...
```

In this skill, `my-tool` is the name of your tool and also the name of its package.

## When to use a different method

| Situation | Method |
| --- | --- |
| The content belongs to one version of the tool | This skill |
| The content is useful without the tool | A marketplace. See `apm-marketplace` |
| Users cannot keep the tool installed at a fixed path | A package in a git repository, with a tag |

## Procedure

1. Write the package. See `apm-package-authoring`.
2. Render or copy it into the distributable at build time. See [Build](#build).
3. Decide which path `apm.yml` will record. See [Path](#path).
4. Document the plain `apm` commands, or add a command to the tool. See
   [The install command](#the-install-command).
5. Do the [acceptance tests](#acceptance-tests) with the packed artifact.

## Build

- Keep one source for the content. If the assets also feed other formats, render the package
  from them in the build. Do not commit a second copy.
- Delete the output folder before each render, so that a deleted asset leaves the package.
- Stop the build with an error when an asset has no place in an APM package. Do not skip it.
- Set the `version` in the `apm.yml` of the package to the version of the tool.
- Keep the same folder in each release, for example `dist/apm/<package>/`. Projects record
  this path, so a different folder breaks them.
- Make sure that the packed artifact contains `dist/apm/<package>/apm.yml` and `.apm/`. Some
  build tools leave out folders that start with a dot. Make the release fail without them.

Render a second copy only if the content depends on the harness. For example, APM copies the
`tools` field of an agent unchanged, and the names in it are different for each harness. Then
ship `dist/apm/claude/<package>/` with the field and `dist/apm/any/<package>/` without it.

## Path

`apm` reads the package from the recorded path at each `apm install`. If the path does not
exist, the command stops with exit code 1, and the other packages of the project are also not
updated. Thus the folder must stay in place between installs.

| Where the tool is installed | Path to record | Works on |
| --- | --- | --- |
| In the project, for example `node_modules/` | Relative, `./node_modules/my-tool/dist/apm/my-tool` | Each clone, after the dependencies are installed |
| Globally, below the home folder | `~/...` | Machines with the same layout below the home folder |
| Globally, in a different place | Absolute, with forward slashes | Machines with the same folder |

- Recommend the project install to teams. It gives the same path on each machine.
- If the project contains the tool, use that copy, also when a global copy runs the command.
  If not, the global copy replaces the shared path with a path of one machine.
- Refuse to install from a temporary cache, for example the cache of `npx` or `uvx`.
- For a different package manager, examine the path first. A Python virtual environment, for
  example, has different folders on Windows and Linux, so one relative path does not work for
  both.

## The install command

The tool does not always need a command. These commands are sufficient for one package and a
project install:

```bash
npm install -D my-tool
apm install ./node_modules/my-tool/dist/apm/my-tool --target claude
```

Add `my-tool apm install` when users must not find the path themselves, or when you ship
variants. Start `apm` as a subprocess. Do not import its code or write its files. The command
does these steps:

1. Make sure that `apm` is on the PATH. If not, stop and give the install link.
2. Find the package folder and the path to record. See [Path](#path).
3. Find the targets: the `--target` option together with the `targets` in the `apm.yml` of
   the project. If both are empty, use the active rows of `apm targets --json`. If there is no
   target, stop.
4. Run `apm install <path> --target <targets> --dry-run`. If it fails, stop. The old install
   is then unchanged.
5. Run `apm uninstall <old path>` for each other variant of your package, and for your package
   at a different path.
6. Run `apm install <path> --target <targets>`. Return its exit code.
7. Add missing targets to `targets` in `apm.yml`. `apm` writes this field only when it creates
   the file. Without the field, a plain `apm install` selects the harnesses by detection.

`my-tool apm uninstall` runs `apm uninstall <path>` for each entry of your package in
`apm.yml`.

Rules:

- Never use `apm install --force`. It also overwrites files that the user wrote.
- Never delete the package folder in an uninstall. It belongs to the installed tool.
- Do not run `apm compile` for the user. It writes `AGENTS.md` and `CLAUDE.md`. If the package
  has instructions, tell the user when the command is necessary.
- Tell the user to commit `apm.yml` and `apm.lock.yaml`.

### Variants

APM has no option to select a part of a package. Ship one package for each variant, for example
`my-tool` and `my-tool-reviewer`. Give each folder the name of its package. A base with add-ons
is also possible. See `apm-package-authoring`.

## What stays in the project

| File | In git | Function |
| --- | --- | --- |
| `apm.yml`, `apm.lock.yaml` | Yes | The packages, and the hash of each installed file |
| `.claude/`, `.mcp.json` and the files of other harnesses | See below | The installed content |
| `.gitattributes` | Yes | `apm` 1.0 marks the installed files as generated. The uninstall removes the marks |
| `apm_modules/` | No. `apm` adds it to `.gitignore` | A copy of each installed package |
| `.apm-local/` | No. It contains its own `.gitignore` | An id that lets `apm` prove which files it wrote |

This is the minimum for a package that `apm` can update and remove. Do not delete
`apm_modules/` or `.apm-local/` after the install, and do not tell users that the project has
no other files.

Recommend that projects do not commit the installed content. Each clone then runs
`apm install`. If a project commits it, `apm` can refuse to update it in a clone. See
[refused files](references/refused-files.md).

## Update and uninstall

| Situation | Command |
| --- | --- |
| The tool has a new version at the same path | `apm install` |
| The path changed | `my-tool apm install`, or uninstall the old path and install the new path |
| Remove the package | `apm uninstall <path>`, with the path from `apm.yml` |
| The tool is already gone, same project folder | The same command |
| The tool is already gone, in a clone or a copy of the project | The same command with `--trust-lockfile` |

Give the path to `apm uninstall`, not the name of the package. `apm` refuses the name.

`apm install` stops with exit code 1 when a new version changes a file that the user edited.
It does not change any file in that case. The message tells the user which file to move.

## Methods that do not work

| Method | Problem |
| --- | --- |
| Render the package into the project, for example `.my-tool-apm/` | One more folder in each project, and your tool must update and delete it |
| Render into a temporary folder and delete it | `apm.yml` records a path that does not exist, so the next `apm install` fails |
| Install an `apm pack` bundle | `apm` cannot uninstall a bundle ([issue 3887](https://github.com/microsoft/apm/issues/3887), closed as not planned) |
| Copy the files into `.claude/` yourself | `apm` does not know the files, so it cannot update, audit or remove them |

## Acceptance tests

Install the packed artifact, for example the output of `npm pack`, in an empty git project. Do
not use the source folder of the tool. Automate the tests with the real `apm`, and skip them on
machines that do not have it.

1. Install. `apm.yml` has the correct path and targets. `git status` shows only the files from
   the table above.
2. Run `apm install --frozen` and `apm audit --ci`. Both return 0.
3. Change a file and remove a file in the package folder. Run `apm install`. The project has
   the new file and does not have the removed file.
4. Install with an unknown target. The command fails, and the old install still works.
5. If you ship variants, install a different one. Only one variant stays in `apm.yml`.
6. Uninstall the tool, then run `apm uninstall <path>`. The skills, agents, instructions and
   MCP server are gone. For Codex, Cursor and Gemini, an empty config file can stay.
7. Clone the project, install the dependencies and run `apm install`. It returns 0.

These tests can write records to `~/.apm`. `apm` also holds a lock for the full machine, so
tests that run in parallel wait for each other.

This method was tested with apm 0.39.1 and 1.0.1, on Windows, with a tool from npm. Do all
tests again for a different operating system or package manager, and for pnpm, which uses links
in `node_modules/`.
