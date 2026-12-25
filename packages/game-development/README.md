# game-development

Guides for games that need replays, undo, saves or multiplayer. They work with any engine. The code is C#.

## Install

```bash
apm install game-development@agent-assets --target claude
```

This also installs `software-developer-csharp`.

## Skills

| Name | What it does |
| --- | --- |
| `game-simulation-core` | The foundation: game rules as a separate simulation with commands, ticks and a seed. With code to copy |
| `game-prototype-to-production` | What must be right on day one, what can wait, and the sign to add each later part |
| `game-replay-undo-save` | Replays, undo, rewind and saves from snapshots plus a log of commands. With code to copy |
| `game-multiplayer` | Every player runs the rules, and the server decides. Prediction, corrections, cheating, hidden information. With code to copy |
| `gameplay-systems` | Buffs, abilities, loot, quests, and sets that must match |
| `game-behaviour-rules` | Enemy behaviour and character states, starting with an enum |
| `game-system-communication` | Direct call, event, event bus, mediator, facade or registry, and which code smell needs which |

## Good to know

- **Start with** `game-simulation-core` for the rules, or `game-prototype-to-production` for a new game.
- **The rules can't use the physics of the engine.** Its inner state can't be restored exactly, so undo and prediction would fail. Games that are about realistic physics don't fit well.
- **The code has no network part and no file format.** You choose both for each game.
- **Unity:** install `game-development-unity` too.
- Many ideas come from the videos of [git-amend](https://www.youtube.com/@git-amend). The skills link to them.

The [main README](../../README.md) has the setup, the other packages and the known issues.
