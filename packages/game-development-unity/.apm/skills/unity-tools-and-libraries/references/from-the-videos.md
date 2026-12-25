# Other packages from the videos

Most of them are small. Reading them teaches you more than installing them. Status on 25 December 2026.

## By the author of the videos

| Package | What | Licence | Advice |
| --- | --- | --- | --- |
| [Unity-Utils](https://github.com/adammyhre/Unity-Utils) | Extension methods for everyday tasks | MIT | Copy the few methods that you use. The entire package also needs Unity's Core RP Library |
| [Improved Timers](https://github.com/adammyhre/Unity-Improved-Timers) | Timers in Unity's player loop | MIT | For the display only. Call `Dispose`. The rules use tick numbers. [Video](https://www.youtube.com/watch?v=ilvmOQtl57c) |
| [Event Bus](https://github.com/adammyhre/Unity-Event-Bus) | One static channel for each event type | MIT | Read it for the idea. It is global, so prefer a bus that you create in the start-up script: see `game-system-communication`. [Video](https://www.youtube.com/watch?v=4_DTAnigmaQ) |
| [Hierarchical StateMachine](https://github.com/adammyhre/Unity-Hierarchical-StateMachine) | Nested states | Unlicense | For menus and the flow of the application. In the rules, use enums. [Video](https://www.youtube.com/watch?v=c-XoTg6Fba4) |
| [Serialized Interface](https://github.com/adammyhre/Unity-Serialized-Interface) | Interfaces in the inspector | Unlicense | Not needed if the parts are connected in code. [Video](https://www.youtube.com/watch?v=xcGPr04Mgm4) |
| [Dependency Injection Lite](https://github.com/adammyhre/Unity-Dependency-Injection-Lite) | A small DI example | **None** | Learn from it, but don't copy it. Use Reflex or VContainer |
| [Stats and Modifiers](https://github.com/adammyhre/Unity-Stats-and-Modifiers) | Buffs with a broker | **None** | Learn from it, but don't copy it. `gameplay-systems` has a version that works with undo. [Video](https://www.youtube.com/watch?v=gYYfrtq6MrA) |
| [Unity CLI demo](https://github.com/adammyhre/unity-cli-ci-demo) | A workflow for GitHub Actions | Check it | [unity-testing-and-ci](../../unity-testing-and-ci/SKILL.md) has a workflow of its own |

## By others

| Package | What | Advice |
| --- | --- | --- |
| [Tekly packages](https://github.com/matt-tekly/tekly-packages) | Among others, nested states for the flow of an application (MIT) | An alternative for menus and loading, with an editor window |
| [Scene reference attribute](https://github.com/KyleBanks/scene-ref-attribute) | Fills references to components and checks them in the editor (MIT, 0.15.1) | Useful in projects with many prefabs. With one start-up script, there is little to fill |
| [SOAP](https://obvious-game.gitbook.io/soap) | Shared values and events as assets (paid) | **Avoid it here.** Changing values would live in assets, outside the game state. Undo, replay and rollback would miss them. [Video](https://www.youtube.com/watch?v=bO8WOHCxPq8) |
| [Unity3D-NSubstitute](https://github.com/Thundernerd/Unity3D-NSubstitute) | NSubstitute as a Unity package | **Archived since 2023.** See [NSubstitute](code-libraries.md#nsubstitute) |

The videos also recommend Asset Store products that make the editor more comfortable, such as better hierarchies, consoles and fonts, often with affiliate links. They are a matter of taste, and no part of the game depends on them. Decide for yourself, and
don't let the project need them.
