# Tools from Unity

They fit your editor version. Install them in the Package Manager by name, and choose the version that it recommends. The links lead to the version that was checked.

## Newtonsoft.Json

**What:** reads and writes JSON. **Package:** `com.unity.nuget.newtonsoft-json`.
**Docs:** [Unity package](https://docs.unity3d.com/Packages/com.unity.nuget.newtonsoft-json@3.2/manual/index.html), [library](https://www.newtonsoft.com/json/help/html/Introduction.htm).

- **Use it** for config files and save files.
- **Why not `JsonUtility`:** it ignores wrong names, and can't read a dictionary or a list at the top level.
- **Traps:** IL2CPP builds can lose fields, see [unity-config-files](../../unity-config-files/SKILL.md). Never set `TypeNameHandling` for files that somebody else can change, because a prepared
  file could run code.

## Unity CLI

**What:** installs editors, runs tests, makes builds, and connects agents. **Docs:** [start](https://docs.unity.com/en-us/unity-cli), [reference](https://docs.unity.com/en-us/unity-cli/reference),
[security](https://docs.unity.com/en-us/unity-cli/unity-cli-security).

- **Use it** in CI, and for agents that work with the editor. See [unity-testing-and-ci](../../unity-testing-and-ci/SKILL.md).
- **It replaces** the MCP server in `com.unity.ai.assistant`, which is [deprecated](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli).

**Seen in:** [video](https://www.youtube.com/watch?v=4FbE0G8kcxk)

## Input System

**What:** keyboard, mouse, gamepad and touch with named actions. **Package:** `com.unity.inputsystem`. **Docs:** [manual](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.17/manual/index.html).

- **Use it** in each new project. Only the input class of the shell knows it, and turns it into commands: [unity-game-shell](../../unity-game-shell/SKILL.md#input).
- **Trap:** read presses in each frame and not in a tick, or some get lost.

## Test Framework

**What:** NUnit tests in the editor and in play mode. **Package:** `com.unity.test-framework`. **Docs:** [manual](https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/index.html).

- **Use it** for everything that touches Unity. The rules can run in plain .NET, which is faster.
- For speed and garbage, add the [performance testing package](https://docs.unity3d.com/Packages/com.unity.test-framework.performance@3.0/manual/index.html). It gives numbers, not a pass or fail.

## UI Toolkit

**What:** user interface with layout files and style sheets. Part of Unity. **Docs:** [manual](https://docs.unity3d.com/6000.3/Documentation/Manual/UIElements.html).

- **Use it** for menus, windows and HUD in new projects.
- **uGUI** remains good for elements in the 3D world, and in projects that already have it.

## ObjectPool and CullingGroup

Part of Unity: [ObjectPool](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/Pool.ObjectPool_1.html), [CullingGroup](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/CullingGroup.html).
When and how: [performance](../../unity-presentation/references/performance.md).

## Burst, Collections, Properties

| Package | Use it when | Docs |
| --- | --- | --- |
| Burst | The profiler shows a large, simple calculation in the display | [manual](https://docs.unity3d.com/Packages/com.unity.burst@1.8/manual/index.html) |
| Collections | You use jobs or Burst, and need lists without garbage | [manual](https://docs.unity3d.com/Packages/com.unity.collections@2.5/manual/index.html) |
| Properties | You write your own tools that go through all fields of an object. UI Toolkit uses it inside | [manual](https://docs.unity3d.com/Packages/com.unity.properties@2.1/manual/index.html) |

Burst in the game rules can give other results than normal C#. If you need it there, compare the hashes on all target machines.
