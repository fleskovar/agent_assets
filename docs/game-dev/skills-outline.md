# Outline of the game development skills

**Status, 25 December 2026:** the 12 skills exist, in [game-development](../../packages/game-development/README.md) and [game-development-unity](../../packages/game-development-unity/README.md). Your existing C# skills are unchanged, and nothing is committed. The scripts and tests haven't been run inside Unity yet.

It builds on the [video summary](video-research.md) and the [comparison with your C# skills](videos-vs-existing-skills.md).

## The short version

- **Your two kinds of multiplayer are compatible.** What you described is an established technique: the player's machine predicts, and the server corrects it.
- **Everything rests on one idea:** the game rules are a separate simulation that takes the current state plus player commands and produces the next state. Replays, undo, saves and multiplayer all build on it.
- **The biggest cost is physics.** Anything that affects the outcome can't use Unity's physics, character controller or navigation, because their inner state can't be saved and restored exactly. See [What this costs](#what-this-costs).
- **There are 12 skills:** 7 for any engine and 5 for Unity.
- **One finding affects your existing C# skills.** They recommend `record struct`, which Unity 6 doesn't compile by default. See [Edits to your existing C# skills](#edits-to-your-existing-c-skills).

## How the multiplayer would work

1. You press a button. Your machine applies the command straight away, so the game feels instant.
2. The command also goes to the server, which runs the same rules and decides what really happened.
3. The server's state arrives a moment later, so it describes the past.
4. Your machine goes back to that state, then replays the commands you've given since. If the prediction was right, you notice nothing.

Step 4 is why full rollback is mandatory. Undo, replay seeking and saves reuse the same ability to restore a state.

| Mode | What is sent | How exact the simulation must be |
| --- | --- | --- |
| Local play, and replays on the same machine | Nothing | Same result on the same version of the game |
| Replays shared with other people | The recording | Identical on every machine, unless the recording also holds regular snapshots that correct small differences |
| **Server decides, players predict (the default)** | Commands to the server, state back | Close is enough, because the server corrects small differences |
| No server, players exchange commands | Commands only | Identical on every machine, because nothing corrects a difference |

The no-server mode uses the same rules but is the strictest, so it would be a documented variant.

**Further reading:** [prediction and server correction](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html), [Unity's description of the same approach](https://docs.unity3d.com/Packages/com.unity.netcode@6.5/manual/intro-to-prediction.html), [sending only commands](https://gafferongames.com/post/deterministic_lockstep/), [sending state as well](https://gafferongames.com/post/state_synchronization/).

### What I tried

I wrote a small two-player simulation in plain C# to check the idea. The same rules code handled every case.

| Test | Result |
| --- | --- |
| Replay the same commands twice | Identical |
| Restore a snapshot from the middle, then replay the rest | Identical |
| No server, opponent's commands arrive late, roll back and replay | Identical to the true result |
| Server corrections, with a deliberate fault in the player's copy | Average position error of 16 units, against 424 with no server updates at all |

The results were the same in plain .NET and inside Unity 6.3. It ran on one machine with whole numbers and no real network. It says nothing about matching results between different processors.

## What this costs

| Cost | What it means for you |
| --- | --- |
| **No Unity physics in the rules** | Movement, hits and projectiles need simple shapes and checks of our own. Rigidbodies, triggers, the character controller, NavMesh and animation-driven movement are for display only. A game that is mainly about realistic physics fits this foundation poorly |
| **Rules must be fast** | One server update can mean replaying several steps in a single frame. Unity's own example is about 8 steps at a 200 ms round trip |
| **State must be plain data** | No timers, event handlers or object references inside it. The stat modifiers and poison effects in the videos need reshaping |
| **Other players can still jump** | Your own actions feel instant. Being hit or pushed by someone else can't be predicted, so it causes a visible correction, which the display smooths |
| **Sounds and effects could play twice** | Replaying steps repeats their events. The display layer must remember what it has already shown |

## Package 1: `game-development` (any engine)

Examples are in C#, written so that they also compile in Unity.

| Skill | Use it when | What it covers | Sources |
| --- | --- | --- | --- |
| `game-simulation-core` | Starting the rules of a game, or adding movement, hits or randomness | State, commands, fixed steps, seeded randomness, IDs, reporting events. Reference pages: movement and collision without the engine; keeping results repeatable | New material. [Command](video-research.md#command-turn-an-action-into-a-thing) |
| `game-prototype-to-production` | Starting a new game, or deciding whether a prototype is ready to grow | A small starter structure, what must be right on day one, and the signs that it's time to add more. Splitting into modules: one boundary around the rules at the start, others added one at a time | New material. [Path to production](videos-vs-existing-skills.md#from-prototype-to-production), [Assembly definitions](video-research.md#assembly-definitions) |
| `game-replay-undo-save` | Adding replays, undo, rewind or save games | Snapshots plus a command log, jumping to a moment, undo rules, saves that survive updates | [Memento](video-research.md#memento-take-a-snapshot) and new material |
| `game-multiplayer` | Making a game multiplayer, or fixing lag, jumps or mismatched players | The modes above, prediction, correction, cheating, hidden information, large player counts | New material |
| `gameplay-systems` | Building buffs, abilities, loot, quests or matching equipment sets | One reference page per system, all saved and rolled back safely | [6](video-research.md#6-gameplay-systems), [Abstract Factory](video-research.md#abstract-factory-things-that-must-match), [Decorator](video-research.md#decorator-stack-extras-on-top) |
| `game-behaviour-rules` | Writing enemy behaviour, character states or targeting | Enum first, signs that you need more, nested states, small rules built once | [5](video-research.md#5-state-and-history), [Combinators](video-research.md#combinator-and-processing-chains-build-rules-from-tiny-pieces), [Null Object](video-research.md#null-object-a-harmless-nothing) |
| `game-system-communication` | Systems know too much about each other, or it's unclear how they should talk | Choosing between a direct call, event, event bus, mediator, facade and registry; a table from code smell to fix | [4](video-research.md#4-how-systems-talk-to-each-other), [Registry](video-research.md#registry), [Refactoring](video-research.md#refactoring-spotting-where-a-pattern-belongs) |

## Package 2: `game-development-unity`

| Skill | Use it when | What it covers | Sources |
| --- | --- | --- | --- |
| `unity-game-shell` | Connecting the rules to a Unity scene | One start-up script, running fixed steps, smooth display between steps, turning input into commands, linking IDs to prefabs and sounds, resets between play sessions. Reference page: assembly definitions, including a rules module that can't use Unity, and the common surprises | [MVC and MVP](video-research.md#mvc-and-mvp), [13](video-research.md#13-the-game-loop-and-object-lifetime), [Assembly definitions](video-research.md#assembly-definitions) |
| `unity-config-files` | Adding or changing balance values | JSON loading, clear errors for bad values, reloading while playing, a version stamp for replays and multiplayer | New material |
| `unity-presentation` | Building UI, effects, animation or loading | Display reads state and never changes it. Coroutine, Awaitable or UniTask, pooling, hiding off-screen objects. Reference pages: UI data binding, R3 | [14](video-research.md#14-async-and-reactive-code), [15](video-research.md#15-user-interface), [16](video-research.md#16-performance) |
| `unity-testing-and-ci` | Setting up tests, automatic checks or agent access to Unity | Which tests need Unity, setting up test modules, the replay test on every push, Unity from the command line, tools for agents | [19](video-research.md#19-testing-automation-and-ai-tools) |
| `unity-tools-and-libraries` | Choosing, adding or removing an external library | When and how to use each tool from the videos, such as Reflex, UniTask, R3 and PrimeTween, the simpler option to try first, and links to the documentation | The tools named in the videos and their own documentation |

Both packages link to `software-developer-csharp` instead of repeating it, and install it as a dependency. The Unity package also installs the general one.

You already have a `prototype` skill, for throwaway code that answers one question. `game-prototype-to-production` is for a game you intend to keep growing. I'd word their descriptions so an agent picks the right one.

## Where each video topic goes

| Chapter of the summary | Destination |
| --- | --- |
| [2. Creating objects](video-research.md#2-creating-objects) | Abstract Factory goes to `gameplay-systems`. Builder, Factory, Flyweight and pooling are already in the C# package |
| [3. Swapping and combining](video-research.md#3-swapping-and-combining-behaviour) | Decorator goes to `gameplay-systems`, Command to `game-simulation-core`, Null Object and combinators to `game-behaviour-rules`. Strategy and Template Method are already in the C# package |
| [4. How systems talk](video-research.md#4-how-systems-talk-to-each-other) | `game-system-communication`, with Visitor as a short note |
| [5. State and history](video-research.md#5-state-and-history) | `game-behaviour-rules` and `game-replay-undo-save` |
| [6. Gameplay systems](video-research.md#6-gameplay-systems) | `gameplay-systems` |
| [7. Shared systems](video-research.md#7-getting-hold-of-shared-systems) | Registry goes to `game-system-communication`. The rest is already in the C# package |
| [8. Structuring code](video-research.md#8-structuring-code) | MVP goes to `unity-game-shell`, the smell table to `game-system-communication`. The rest is already in the C# package |
| [9. Unit testing](video-research.md#9-unit-testing) | Already in the C# package |
| [10. C# features](video-research.md#10-c-features-worth-knowing) | Dropped. Useful parts are in the C# package, and the rest is specialist |
| [11. Not in the videos](video-research.md#11-patterns-the-videos-dont-teach) | Dropped, except where a skill needs one |
| [12. ScriptableObjects and inspector](video-research.md#12-scriptableobjects-and-the-inspector) | Dropped, because you tune in code and config files. The ID-to-asset table is the exception |
| [13. Game loop and lifetime](video-research.md#13-the-game-loop-and-object-lifetime) | `unity-game-shell` |
| [14. Async and reactive](video-research.md#14-async-and-reactive-code), [15. UI](video-research.md#15-user-interface), [16. Performance](video-research.md#16-performance) | `unity-presentation`, without the internals of property bags |
| [17. Project structure](video-research.md#17-project-structure-and-dependency-injection) | Assembly definitions: when to split goes to `game-prototype-to-production`, how to do it in Unity goes to `unity-game-shell`, and test modules go to `unity-testing-and-ci`. Reflex goes to `unity-tools-and-libraries` |
| [18. Extension methods](video-research.md#18-extension-methods) | Dropped |
| [19. Testing and automation](video-research.md#19-testing-automation-and-ai-tools) | `unity-testing-and-ci` |

## Defaults I've chosen

You don't need to answer these. Tell me if one is wrong.

| Topic | Default | Why |
| --- | --- | --- |
| Numbers | Whole numbers for health, damage and time. Positions use one dedicated type from day one | Whole numbers match on every machine. The type starts with ordinary decimals, which suits a server that corrects. No-server play needs exact fixed-point numbers instead. One type keeps that switch contained, though it still means retesting and retuning |
| Undo | Lives above the rules: go back to an earlier moment and continue from there. The log records that it happened | The rules only see the current state, so they can't undo themselves |
| Undo and luck | Randomness is rolled back too | Undoing a bad roll and repeating the move gives the same roll |
| Undo in multiplayer | A request that the server accepts or refuses. Commands from the abandoned timeline are ignored | Otherwise late commands would leak into the new timeline |
| Saves | A snapshot with a version number that can be upgraded | A save must survive updates to the game |
| Replays | Commands, regular snapshots, and the game and config versions. Online, the server's confirmed game is the one recorded | Snapshots let a replay work on other machines. The versions matter because new rules or numbers change the result |
| Hidden information | A separate section in `game-multiplayer` | Players' machines shouldn't receive cards, maps or upcoming random rolls they mustn't see |
| Networking library | None required. The skills describe what it must do | You can choose per game |
| Unity version | Unity 6.7 LTS, the [current release](https://unity.com/blog/unity-6.7-lts-is-now-available) | You asked for the latest Unity 6 |

## Edits to your existing C# skills

Unity 6.7 [uses C# 9](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/overview-of-dot-net-in-unity/csharp-compiler), and `record struct` [arrived in C# 10](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-version-history). I tried one in Unity 6.3 with default settings and it was rejected. The advice is still right for modern .NET, so I'd add a Unity note and leave the rest.

There is a workaround: a compiler setting for C# 10 plus a small helper type. I'd mention it but not rely on it, because a plain `readonly struct` needs no special setup.

| Where | Change |
| --- | --- |
| [Supported versions](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L20) | Say that Unity uses C# 9. In Unity code, use a plain `readonly struct` where the skills show `record struct` |
| [Command example](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L228) | Add a Unity version that sends what the player wants, such as a direction, instead of the resulting movement |
| [Undo by reversing commands](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L233) | Add snapshots as the default for games that need rollback |
| [ScriptableObject event channels](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L169) | Prefer events or an event bus connected in code, because event channels are linked in the inspector |
| Tuning values, enemy types, self-running commands, small stored rules, event bus and registry | As listed in the [comparison](videos-vs-existing-skills.md#edits-your-existing-c-skills-would-need) |

**None of these edits have been made.** For now, the new skills say which advice wins in game code.

## What is checked and what isn't

| Checked | Not checked yet |
| --- | --- |
| The rules, replay, undo and prediction code: 19 tests in .NET | The same tests inside Unity |
| The config reader: 7 tests in .NET. The runner, views, input and start-up script: 7 tests in .NET, with stand-ins for Unity's types | The real scene in Unity, and the assembly definitions |
| All Unity scripts and samples compile against Unity 6.3, except the library samples | The library samples and install commands. They follow the documentation of each library |
| The .NET test project for CI, in a folder structure like Unity's | The GitHub workflow, especially its Unity part |
| Both packages install, and the repo's free tests pass | Whether an agent starts the right skill. The 12 trigger examples are written, but that test costs money |
