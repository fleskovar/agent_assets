---
name: unity-presentation
description: >-
  Builds the visible side of a Unity game (UI, effects, sound, animation, loading) as a layer that reads the game state and never
  changes it. Covers coroutine, Awaitable or UniTask, UI data binding, pooling, and hiding off-screen objects.
  Use when adding menus, HUD, health bars, damage numbers, effects, fades or loading screens in Unity, when async code
  leaks or continues after its object is destroyed, or when the display causes garbage or stutter.
---

# Presentation in Unity

**The display reads the game state and never changes it.** If you switch it off, each match must end in the same way. This makes the display the safe place for everything that the rules
must not contain: Unity physics, tweens, coroutines, random numbers without a seed, and real time.

## Two sources

| Source | Use for | Example |
| --- | --- | --- |
| **State**, read in each frame | What lasts | Position, health bar, timer, "stunned" icon |
| **Events**, once | What happens | Hit sound, flash, damage number, screen shake |

If something shows a wrong value after an undo or a rollback, it was built from events although it lasts. Read it from the state.

```csharp
public sealed class HealthBar : MonoBehaviour
{
    [SerializeField] private Transform _fill;
    private GameRunner _runner;
    private SimId _unit;
    private int _startHealth, _shown = -1;

    public void Bind(GameRunner runner, SimId unit, int startHealth)
    { _runner = runner; _unit = unit; _startHealth = startHealth; _shown = -1; }

    private void LateUpdate()
    {
        if (_runner == null) return;
        int i = _runner.Current.IndexOf(_unit);
        int health = i < 0 ? 0 : _runner.Current.Units[i].Health;
        if (health == _shown) return;                  // touch the UI only after a change
        _shown = health;
        _fill.localScale = new Vector3((float)health / _startHealth, 1, 1);
    }
}
```

## What do you need?

| Task | Default | More |
| --- | --- | --- |
| Wait, fade, load, "do this, then that" | `Awaitable`, which is part of Unity 6 | [Waiting and loading](references/waiting-and-loading.md) |
| Move, scale and colour with easing | A few lines with `Mathf.Lerp` or an `AnimationCurve`. A tween library if you have many | [unity-tools-and-libraries](../unity-tools-and-libraries/SKILL.md) |
| Menus and HUD | UI Toolkit, with one class for each window | [User interface](references/user-interface.md) |
| Many bullets, sparks, numbers | `ObjectPool<T>`, after the profiler shows garbage | [Performance](references/performance.md) |
| Hide or switch off what nobody sees | `CullingGroup` | [Performance](references/performance.md) |

## Rules

1. **A click becomes a command.** A button "buy" doesn't take the money. It sends a command, and the display follows the new state.
2. **Show a reaction at once, and a result when it is certain.** The button moves immediately. The item appears when the state has it.
3. **Hit-stop, slow motion and shake belong to the display.** Freeze the picture or slow down the blending. The rules go on.
   If the pause must affect the game, it is a rule and is counted in ticks.
4. **An animation never decides.** "The sword hits at 40 % of the animation" is a tick number in the config. The animation is made to fit it.
5. **Everything that is started is also stopped:** subscriptions, waits, tweens, pooled objects.
6. **Real physics is welcome for show:** debris, ragdolls, cloth, shells.

## Check

- Undo or jump in a replay: no bar, icon or model shows old data, and no old sound plays.
- Destroy a view in the middle of a fade: no error in the console.
- Play for five minutes with the profiler: there is no garbage in each frame while nothing happens.

**Seen in:** [UniTask, coroutines and Awaitable](https://www.youtube.com/watch?v=OlNJ2GkaPTE), [CullingGroup](https://www.youtube.com/watch?v=eYM3Wv3R6uA),
[UI Toolkit binding](https://www.youtube.com/watch?v=Fy88eYKGed0)
