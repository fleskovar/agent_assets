---
name: game-behaviour-rules
description: >-
  How to write enemy behaviour, character states and targeting rules so that they stay readable and work with replays and
  rollback. Starts with an enum, and gives the signs for nested states, state objects or a behaviour tree. Also covers
  small reusable yes/no rules and computer players.
  Use when writing or untangling enemy AI, a state machine, character states such as jump and dash, target selection, or
  many boolean flags.
---

# Behaviour rules

**Start with an enum.** A unit is in exactly one mode, and the mode is a value in the state. Move on only when you see a sign below.

```csharp
public enum GuardMode : byte { Patrol, Chase, Attack, Dead }

public struct Guard { public GuardMode Mode; public int ModeSinceTick; public int Health; public SimId Target; }

public static class GuardRules
{
    /// <summary>The one place that decides the next mode. The first line that fits wins, so the order is the priority.</summary>
    public static GuardMode Next(in Guard guard, bool seesTarget, bool inReach, int tick)
    {
        if (guard.Health <= 0) return GuardMode.Dead;
        if (guard.Mode == GuardMode.Attack && tick < guard.ModeSinceTick + 30) return GuardMode.Attack;   // finish the blow
        if (seesTarget && inReach) return GuardMode.Attack;
        if (seesTarget) return GuardMode.Chase;
        return GuardMode.Patrol;
    }

    /// <summary>The one place that changes the mode, so that "on enter" work can't be forgotten.</summary>
    public static void Enter(ref Guard guard, GuardMode next, int tick)
    {
        if (guard.Mode == next) return;
        guard.Mode = next;
        guard.ModeSinceTick = tick;
        if (next == GuardMode.Patrol) guard.Target = default;
    }
}
```

What each mode *does* is a `switch` over the mode, in the tick.

- **Pros:** impossible combinations can't exist, the full logic is on one page, and one byte is easy to copy, save and send.
- **Cons:** the `switch` grows with each mode, and shared logic is repeated.
- **Flags** such as `isJumping` and `isDashing` are the warning before this step. If two flags must never be true together, they are one enum.

## Signs that you need more

| Sign | Next step |
| --- | --- |
| The same lines in several modes ("still on the ground?") | **Nested modes:** an outer enum (`Grounded`, `Airborne`, `Dead`) and an inner one. Shared logic belongs to the outer one |
| Two independent things: legs run while arms shoot | **Two enums**, one for each part. Not one enum with all combinations |
| Each mode is longer than a screen | One static function for each mode. The enum stays |
| Many kinds of units with the same modes and other numbers | The same code, with the numbers from the config |
| Changing mode takes several steps, such as getting into a car | A mode of its own ("Entering") with an end tick |
| Many goals compete, and the priority changes with the situation | Give each option a score and take the highest, or use a behaviour tree |

**State objects**, one class for each state, are useful outside the rules: menus, screens and the flow of the application. Inside the rules, they need extra
care: the object must have no data of its own, because a snapshot does not contain it.

**Behaviour tree or a library:** the running node and all timers must be in the state. Most libraries keep them in their own objects, so
they can't be rolled back. Use them only if the server alone runs the AI and restarts it after a rollback.

## Small rules, built once

A targeting rule often combines the same checks. Give each check a name, combine them once, and keep the result:

```csharp
/// <summary>May unit "self" choose unit "other"?</summary>
public delegate bool TargetRule(GameState state, int self, int other);

public static class Targeting
{
    public static readonly TargetRule Alive = (s, self, other) => s.Units[other].Mode == UnitMode.Active;
    public static readonly TargetRule Enemy = (s, self, other) => s.Units[other].Owner != s.Units[self].Owner;
    public static TargetRule Within(float range) => (s, self, other) =>
        (s.Units[other].Position - s.Units[self].Position).LengthSquared <= range * range;

    public static TargetRule All(params TargetRule[] rules) => (s, self, other) =>
    {
        foreach (var rule in rules) if (!rule(s, self, other)) return false;
        return true;
    };

    // Built once, when the program starts.
    public static readonly TargetRule Archer = All(Alive, Enemy, Within(8f));

    /// <summary>The nearest allowed unit, or -1. If two are equally near, the lower index wins, always.</summary>
    public static int Nearest(GameState state, int self, TargetRule rule)
    {
        int best = -1;
        float bestDistance = float.MaxValue;
        for (int i = 0; i < state.UnitCount; i++)
        {
            if (i == self || !rule(state, self, i)) continue;
            float distance = (state.Units[i].Position - state.Units[self].Position).LengthSquared;
            if (distance < bestDistance) { best = i; bestDistance = distance; }
        }
        return best;
    }
}
```

- **Build once, use often.** Calling `Within(8f)` in each tick creates garbage. Keep results in `static readonly` fields, or build them when the config is loaded.
- **Only read.** A rule answers a question. It never changes the state and never rolls a random number.
- **Skip it** if a rule is used once. A plain `if` is easier to read and debug.
- `clean-code-csharp` warns against chains of stored functions. This is the exception: small, named, built once.

## Computer players

- **A bot sends commands**, like a person, if it plays a player's role. Then it can't cheat, and it can replace a player who left.
- **Creatures** of the world can be decided directly inside the rules.
- **Think less often.** Decide every 10 or 20 ticks, and spread the units: `(tick + id) % 10 == 0`. Acting still happens in each tick.
- **Let it make mistakes:** a delay before a reaction and a random aim, from the seed in the state.

## "Nothing" as a harmless value

A unit without a weapon needs no check for `null` everywhere. Make entry 0 of the config a weapon "none" with no damage and no range. Use this only when
doing nothing is *correct*. A missing sound file should be reported, not silently replaced.

## Check

- Test `Next` as a table: situation → expected mode. Include two reasons at the same time, such as dead *and* seeing the target.
- Look for quick changes back and forth. If a unit switches between chase and patrol at the edge of its sight, use a larger distance for leaving than for entering.
- Show the mode above the unit during development. Most AI bugs are visible at once.

**Further reading:** [State](https://gameprogrammingpatterns.com/state.html),
[video: finite state machine](https://www.youtube.com/watch?v=NnH6ZK5jt7o), [video: nested states](https://www.youtube.com/watch?v=c-XoTg6Fba4),
[video: rules from small pieces](https://www.youtube.com/watch?v=pPHdF2r6TmU)
