# unity

[Unity's official agent plugin](https://github.com/Unity-Technologies/unity-agent-plugin), repackaged for APM. One skill with 38 guides for Unity 6 and newer: projects, packages, UI, 2D, physics, audio, URP, multiplayer, live services, purchases, ads, XR, builds and performance.

This is a copy of version `0.1.12-beta`, commit `c2eab5cfcc8a55234e43e3d7935742c1e4032710`. Unity did not make this package and does not support it.

## Install

```bash
apm install unity@agent-assets --target claude
```

Do not also install Unity's own copies, because the agent then finds each guide twice. `/plugin install`, `unity setup <agent>` and `unity skill install <agent>` install them.

## Skills

| Name | What it does |
| --- | --- |
| `using-unity` | Lists the 38 guides. The agent reads only the guide that fits the request |

## Always-on instruction

`unity` tells the agent to load `using-unity` first when it works on a Unity project. For a target other than `claude`, run `apm compile` after the installation.

## MCP server

The package registers the server `unity`, which runs `unity mcp --tool-groups`. It lets an agent control the open Unity editor.

- **It is not in Unity's plugin.** That plugin has no MCP definition. This one follows Unity's documentation of `unity mcp configure`, in the `unity-cli` guide.
- **It needs** the [Unity CLI](https://docs.unity.com/en-us/unity-cli/use-unity-cli) on the `PATH`, and the package `com.unity.pipeline` in the Unity project (`unity pipeline install`). Without the CLI, the server does not start. The guides work without it.
- **It can run C# code in the editor** with the rights of your user account.
- **Unity recommends the CLI** and not the MCP server for agents that can run shell commands, such as Claude Code. To install without the server, use `apm install unity@agent-assets --target claude --only apm`. Use `--only apm` each time that you run `apm install` in that project, because a plain `apm install` adds the server.
- **Unity's Issue Tracker server** is not included, because its address is not in the documentation that comes with the plugin. `unity bug mcp <client>` registers it.

## What changed from Unity's plugin

| In Unity's plugin | Here |
| --- | --- |
| `skills/using-unity/`, 390 files | `.apm/skills/using-unity/`, with the changes below |
| `hooks/hooks.json`, `rules/AGENTS.md`, `com.github.copilot/rules/unity.mdc` | One always-on instruction. The three files give the same sentence to different agents, and APM does that from one file |
| `plugin.json` and the manifests for Claude, Codex, Antigravity and the marketplaces | `apm.yml`, and the marketplace of this repository |
| `assets/`, 3 icons | `assets/`. APM has no field for an icon, so no agent shows them |
| `LICENSE.md` | Here, and also in the skill folder, so that each installation contains it |
| `.github/`, `scripts/` and `.gitignore` | Not copied. They build and publish Unity's plugin. No agent uses them |
| `README.md` | This file |

Three folders in `references/` have shorter names, because Windows has a limit for the length of a path. The files in them keep their names:

| Before | Now |
| --- | --- |
| `create-tile-palette-or-rule-tiles/` | `create-tile-palette/` |
| `implement-in-app-purchases/` | `in-app-purchases/` |
| `validate-urp-render-graph-renderer-feature/` | `validate-urp-render-graph/` |

In `SKILL.md`, the three paths in the index and one sentence about folders changed. All other files are the same as Unity's.

To take a new version, copy `skills/using-unity/` again, make these changes again, and compare the hook and the rules with the instruction.

## License

**Not MIT.** The [Unity Companion License](https://unity.com/legal/licenses/unity-companion-license) applies to this package: see [LICENSE.md](LICENSE.md). It permits use only together with a valid license for the Unity engine, and rights in changed copies go to Unity. Unity's [trademark guidelines](https://unity.com/legal/branding-trademarks) apply to the name and the icons.

The [main README](../../README.md) has the setup, the other packages and the known issues.
