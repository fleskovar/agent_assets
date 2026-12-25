---
name: unity-game-shell
description: >-
  Connects game rules written in plain C# to a Unity scene: one start-up script, fixed ticks, smooth display between
  ticks, input as commands, IDs linked to prefabs and sounds, assembly definitions, and clean restarts of play mode.
  Use when setting up a new Unity project, structuring scenes and MonoBehaviours, adding input or views, splitting code with
  asmdef files, or when movement stutters, button presses get lost, or things behave differently the second time you press Play.
---

# Unity shell around the game rules

Unity shows the game and does not decide it. The rules are a plain C# module, as in
[game-simulation-core](../game-simulation-core/SKILL.md). This skill is the thin layer between that module and the scene.

```
input ──commands──▶ GameRunner ──ticks──▶ rules
                        │
views ◀──state, events──┘
```

## Set it up

1. Copy these files into the project:

| File | Folder | Job |
| --- | --- | --- |
| `GameRules.cs` of `game-simulation-core`, with [Game.Rules.asmdef](assets/Game.Rules.asmdef) | `Assets/Rules` | The rules. This module can't use Unity, and the compiler checks it |
| `GameRulesTests.cs`, with [Game.Rules.Tests.asmdef](assets/Game.Rules.Tests.asmdef) | `Assets/RulesTests` | Tests in the editor, without starting the game |
| [GameRunner.cs](assets/GameRunner.cs), [UnitViews.cs](assets/UnitViews.cs), [AssetCatalog.cs](assets/AssetCatalog.cs), [GameStart.cs](assets/GameStart.cs), with [Game.Unity.asmdef](assets/Game.Unity.asmdef) | `Assets/Shell` | Everything that touches Unity |

2. Put `GameStart` on one empty object in an empty scene, and press Play. Two capsules walk to each other and back.
3. Replace the bots with input, the capsules with prefabs, and the rules with your own. Press Play after each change.

## The start-up script

`GameStart` is the only script that knows all parts. It loads the config, creates the match, the runner, the views and the input, and hands each
one what it needs.

- No singleton, no `FindObjectOfType`, no order between many `Awake` methods.
- When it becomes long, split it into functions. A dependency injection framework is the step after that. See
  [unity-tools-and-libraries](../unity-tools-and-libraries/SKILL.md).

## Change the mode

The runner and the views work with any `IMatch`.

| Mode | `CreateMatch` returns | Also needed |
| --- | --- | --- |
| Local | `SimpleMatch` | |
| Record and undo | `Timeline` | After `UndoTo` or `GoTo`: `runner.Snap()` |
| Watch a recording | `Playback` | No input sources |
| Online, player's side | `PredictedGame` | The three points below |

Online:

1. **Only the local player's input** is a command source. Bots and other players run on the server.
2. **Send** the commands of each tick to the server, together with `Branch`.
3. **When a server state arrives**, call `OnServerState` with an empty list for the events, and give that list to `runner.Report`. Replayed events come twice, so filter them where the
   display listens: `runner.Happened += e => { if (shown.IsNew(e)) Play(e); };` with one `ShownEvents` of [game-multiplayer](../game-multiplayer/SKILL.md). Do this between frames on the main thread, and not
   in the middle of a tick.

## Ticks and smooth display

Unity's frame rate changes, but the rules run at a fixed rate. `GameRunner` collects frame time and runs a tick whenever enough has passed: sometimes none in a
frame, sometimes two.

- **Views blend** between the previous and the current state (`Blend`). Without this, movement stutters. The cost is a delay of one tick.
- **After a long freeze**, the runner drops time. Otherwise it would need more and more ticks to catch up.
- **After a jump** (undo, replay, respawn, teleport), don't blend: call `runner.Snap()`.
- **Don't use `FixedUpdate`** for the rules. It belongs to Unity's physics and follows the time scale.
- **Pause** by disabling the runner. Online, one player can't pause alone. Slow motion is a feature of the display or of the rules, and not of
  `Time.timeScale`.

## Input

Two problems need care. A press can come in a frame without a tick, and would be lost. And a frame can have two ticks, and would count it twice. So read
Unity's input in each frame, keep it, and let the next tick take it:

```csharp
/// <summary>Keeps what the player pressed until a tick takes it.</summary>
public sealed class PlayerInput : ICommandSource
{
    private readonly int _player;
    private readonly Func<GameState, SimId> _findTarget;
    private readonly Func<GameState> _state;
    private int _x, _y;
    private bool _attack;

    public PlayerInput(int player, Func<GameState> state, Func<GameState, SimId> findTarget)
    { _player = player; _state = state; _findTarget = findTarget; }

    /// <summary>Call in each frame, before the runner.</summary>
    public void Read(Vector2 move, bool attackPressed)
    {
        _x = Math.Abs(move.x) < 0.5f ? 0 : Math.Sign(move.x);
        _y = Math.Abs(move.y) < 0.5f ? 0 : Math.Sign(move.y);
        _attack |= attackPressed;                      // stays true until a tick uses it
    }

    public void Collect(int tick, List<Command> into)
    {
        if (WantsOtherDirection(_state())) into.Add(Command.SetMove(tick, _player, _x, _y));
        if (_attack) into.Add(Command.Attack(tick, _player, _findTarget(_state())));
        _attack = false;
    }

    // Compare with the state, not with what was sent last. After an undo or a lost command, the state is right.
    private bool WantsOtherDirection(GameState state)
    {
        for (int i = 0; i < state.UnitCount; i++)
        {
            ref readonly Unit unit = ref state.Units[i];
            if (unit.Owner == _player && unit.Mode == UnitMode.Active) return unit.Direction.X != _x || unit.Direction.Y != _y;
        }
        return false;
    }
}
```

With the [Input System](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.17/manual/index.html), a small MonoBehaviour with
`[DefaultExecutionOrder(-100)]` calls `Read(move.ReadValue<Vector2>(), attack.WasPressedThisFrame())` in `Update`. The low number makes it run before the runner.

## Views

- A view **reads** the state and never changes it. Delete all views, and the match must have the same result.
- **State for what lasts** (position, health bar, stunned). **Events for what happens once** (sound, flash, damage number).
- One view for each unit ID. `UnitViews` compares the IDs in each frame: a new ID gets a view, and a missing one loses it. This also works after an undo, which can bring units back.
- `AssetCatalog` links a text ID ("skeleton") to a prefab or sound. It is the only list in the inspector. Numbers stay in code or
  [config files](../unity-config-files/SKILL.md).
- A menu or a complex window can have a *presenter*: a plain C# class between the data and the window, which can be tested without Unity.

More about effects, UI and loading: [unity-presentation](../unity-presentation/SKILL.md).

## Modules

Start with three: `Game.Rules`, `Game.Unity`, `Game.Rules.Tests`. The setting *No Engine References* on the rules is the most valuable line: a
`Vector3` or `Time.deltaTime` in the rules is then a compile error. When to split further, and what surprises people:
[assembly definitions](references/assembly-definitions.md).

## Clean start of each play session

Unity can enter play mode without reloading the code. This is much faster, but **static data then survives from the last session**.

- Best: have no static data that changes. The structure above needs none.
- If you must: reset it before each session.

```csharp
public static class Session
{
    public static int Counter;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Reset() => Counter = 0;
}
```

- Static **events** need the same, or old listeners are called.
- ScriptableObjects changed in play mode keep their new values in the editor. Treat them as read-only.
- Steps added to Unity's player loop must be removed at the end, or they run twice. Avoid them: one `GameRunner` does the job.

**Test:** press Play twice in a row. The second session must be equal to the first.

## Traps

| Trap | Instead |
| --- | --- |
| `?.` and `??` on Unity objects. They ignore that a destroyed object counts as null | `if (thing != null)` |
| A rule in `OnTriggerEnter` or an animation event | A check in the rules. The display follows |
| `Time.deltaTime` in the rules | Ticks |
| Position of the `Transform` as the truth | Position in the state. The Transform is a copy |
| A type name that Unity also has. Unity 6.3 has its own `EntityId`, for example | Another name. This is why the rules use `SimId` |

**Seen in:** [assembly definitions](https://www.youtube.com/watch?v=OqKEaiQrDHY), [player loop and leftovers](https://www.youtube.com/watch?v=ilvmOQtl57c),
[MVC and MVP](https://www.youtube.com/watch?v=v2c589RaiwY). **More:** [Fix your timestep](https://gafferongames.com/post/fix_your_timestep/)
