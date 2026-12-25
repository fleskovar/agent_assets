# game-development-unity

Guides for Unity 6 that connect game rules in plain C# to a scene. Numbers live in code and config files, and not in the inspector.

## Install

```bash
apm install game-development-unity@agent-assets --target claude
```

This also installs `game-development` and `software-developer-csharp`.

## Skills

| Name | What it does |
| --- | --- |
| `unity-game-shell` | One start-up script, ticks, smooth display, input as commands, assembly definitions, clean restarts. With code to copy |
| `unity-config-files` | Balance values in JSON, with checks, reload while playing, and a version stamp. With code to copy |
| `unity-presentation` | UI, effects and loading that read the game state and never change it |
| `unity-testing-and-ci` | Which tests need Unity, a GitHub Actions workflow, and safe editor access for agents |
| `unity-tools-and-libraries` | When and how to use Reflex, UniTask, R3, PrimeTween and other tools, with links to their documentation |

## Good to know

- **Start with** `unity-game-shell`. It needs the code of `game-simulation-core`.
- **Not tested yet inside Unity:** the scripts are type-checked against Unity 6.3 and tested in .NET, some of them with stand-ins for Unity's types. Nobody has run them in the editor. The Unity job of the CI workflow has not run either.
- **The install commands of the libraries** come from their documentation and were not tried.
- **C# 9:** Unity 6 doesn't compile `record struct`. These skills use `readonly struct`.

The [main README](../../README.md) has the setup, the other packages and the known issues.
