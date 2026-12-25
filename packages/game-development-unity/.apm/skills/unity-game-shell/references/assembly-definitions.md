# Assembly definitions

By default, Unity compiles nearly all game code into one module, where everything can use everything. An `.asmdef` file turns its folder into a module of its own. It
compiles faster after small changes. The larger advantage is that a dependency you didn't declare is a compile error.

**Skip them** in a throwaway project. In a game that should grow, one wall is needed on day one: the rules on one side, Unity on the other.

## When to add a module

| Add one when | Don't add one because |
| --- | --- |
| Someone uses code that they shouldn't | There is a folder. Folders help people to find things, and modules limit who may use what |
| A part changes rarely, and the rest changes daily | "Utilities" seems tidy. It is not a responsibility |
| Editor tools or tests must stay out of the finished game | Other projects have forty |
| Two teams or packages need a clear border | |

Dependencies point towards the stable part: editor tools and tests → shell → rules. If two modules need each other, Unity refuses. The cut is
then in the wrong place: join them, or move the shared part down.

**In an existing project**, start with code that depends on nothing else. A module can't use code that is still in Unity's default module
(`Assembly-CSharp`), but the default module can use yours.

## Settings that matter

| Setting | Use |
| --- | --- |
| **No Engine References** | On for the rules. `UnityEngine` is then not available |
| **Assembly Definition References** | All modules that this one uses. **Use GUIDs** is safer when you rename modules, but harder to read in a diff |
| **Override References** | Only for ready-made libraries (`.dll`), such as NUnit or Newtonsoft.Json. It does not affect references to other modules |
| **Auto Referenced** | Off for tests. The default module then can't use it |
| **Include Platforms: Editor** | For editor tools and Edit Mode tests |
| **Define Constraints: `UNITY_INCLUDE_TESTS`** | For tests, so that they are not in the build |

## Surprises

| You notice | Reason and fix |
| --- | --- |
| The build fails because of `UnityEditor` | A folder named `Editor` *inside* a module belongs to that module. Give it its own `.asmdef` for the editor only |
| "Type not found", although a module that you use has access to it | Dependencies are not passed on. Declare each module that you use directly |
| A module needs scripts from another folder | Put an assembly definition **reference** (`.asmref`) there instead of moving files |
| You don't know to which module a script belongs | Select the script. The inspector shows it |
| Internal members are needed in tests | `[assembly: InternalsVisibleTo("Game.Rules.Tests")]` in the rules |
| A package can't be found | Packages have their own modules. Add the name, such as `Unity.InputSystem`, to the references |
| `record struct`, or `{ get; init; }` without a helper type, doesn't compile | Unity 6 uses C# 9. Use `readonly struct` |

**Sources:** [video](https://www.youtube.com/watch?v=OqKEaiQrDHY),
[Unity manual](https://docs.unity3d.com/6000.3/Documentation/Manual/assembly-definition-files.html)
