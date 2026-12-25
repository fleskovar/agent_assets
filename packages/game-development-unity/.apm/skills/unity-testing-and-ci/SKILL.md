---
name: unity-testing-and-ci
description: >-
  Sets up tests and automatic checks for a Unity game: which tests need Unity and which don't, test modules, running
  tests from the command line, a GitHub Actions workflow, and safe access to the Unity editor for coding agents.
  Use when adding tests to a Unity project, running them in CI or without opening the editor, handling the Unity licence on a
  build server, or connecting Claude or another agent to Unity through the Unity CLI or MCP.
---

# Tests and automatic checks for Unity

**Run most tests without Unity.** The rules are plain C#, so `dotnet test` runs them in seconds, on any machine, without a licence. Unity is needed only for what
touches Unity.

| Level | Proves | Needs | When |
| --- | --- | --- | --- |
| **1. Rules in .NET** | Rules, replay, undo, prediction | .NET SDK | Each save and each push |
| **2. Edit Mode** | The same tests compile and pass in Unity's C#. Config files, presenters | Unity editor | Before each commit, and in CI |
| **3. Play Mode** | The scene starts, views appear, nothing is missing | Unity editor | A few tests, in CI |
| **4. A real build** | Removed code, file paths, speed | Build of the target | Each week, and before a release |
| **5. A person** | Feel, picture, sound | You | Each feature |

How to write a good test is in `testing-csharp` and `test-driven-development`, if they are installed. This skill is about where tests run.

## Level 1: .NET

Copy [RulesTests.csproj](assets/RulesTests.csproj) into a folder `RulesTests` **beside** `Assets`, not inside it. It uses the same source files as Unity, and C# 9. Then:

```bash
dotnet test RulesTests
```

If it compiles here but not in Unity, the code uses something that Unity doesn't have. Level 2 finds that.

**The most valuable test** plays the same commands twice and compares each tick. It is in `game-simulation-core`. Add real recordings of matches that once had a bug.

## Level 2 and 3: Unity

Tests need their own module. `Game.Rules.Tests.asmdef` of [unity-game-shell](../unity-game-shell/SKILL.md) is for Edit Mode. For Play Mode, use the same file with another name, without
`"includePlatforms": ["Editor"]`, and with a reference to `Game.Unity`.

Run them in the window *Test Runner*, or from the command line while the project is closed in the editor:

```bash
Unity -batchmode -nographics -projectPath . -runTests -testPlatform EditMode -testResults results.xml -logFile -
```

Don't add `-quit` to this command: it can end Unity before the tests have run. Check the result file, too. If it doesn't exist, no test ran.

**One Play Mode test gives most of the value:** load the start scene, wait a second, and check that the tick went up, the expected views exist and no error was logged.

## Automatic checks

[unity-tests.yml](assets/unity-tests.yml) is a GitHub Actions workflow with two jobs. The first runs level 1 and needs no secrets. The second runs Edit Mode tests with the Unity CLI, and starts only if you
switch it on, because it needs a licence.

Begin with the first job. Add the second one when the project has code that only Unity can check. Details, licence and alternatives:
[Unity from the command line](references/command-line-and-ci.md).

## Agents and the Unity editor

An agent can do most of the work with files, `dotnet test` and the command line. It needs the editor for scenes, prefabs and materials.
Read [agent access](references/agent-access.md) first, because such access has all rights of the user.

## When something fails

| Symptom | Look at |
| --- | --- |
| Passes in .NET, doesn't compile in Unity | C# version, or a library that Unity doesn't have |
| Passes alone, fails together with others | Static data that stays from another test |
| Passes on your machine, fails in CI | Line endings, language settings, upper and lower case in file names, packages that were not restored |
| Zero tests found | The test module, its `UNITY_INCLUDE_TESTS` line, and its platform |
| Unity stops immediately in CI | Licence. The reason is in the log |
| "Project already open" | The editor is open with this project |

Repair flaky tests or delete them. A test that fails from time to time teaches everybody to ignore red.

**Seen in:** [Unity CLI and GitHub Actions](https://www.youtube.com/watch?v=4FbE0G8kcxk), [tests for MVP](https://www.youtube.com/watch?v=Wh27sG0DXzU).
**More:** [Unity Test Framework](https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/index.html)
