# Stats and buffs

**Problem.** Attack is 10. A potion doubles it for 5 seconds, a curse takes 3 away, a sword adds 5 until it is removed. If each of them
edits the number, nobody can undo them in the right order.

**Idea.** The base value never changes. Active modifiers are a list in the state, and the result is calculated when it is needed.

```csharp
public enum Stat : byte { Attack, Speed, MaxHealth }
public enum ModifierKind : byte { Add, Percent }

/// <summary>One active bonus. It is part of the game state.</summary>
public struct Modifier
{
    public SimId Owner, Source;        // who has it, and what gave it: a sword, a spell
    public Stat Stat;
    public ModifierKind Kind;
    public int Amount;                 // Percent: 50 means +50 %, -30 means -30 %
    public int EndsAtTick;             // 0: stays until its source is removed
}

public static class Stats
{
    /// <summary>All flat bonuses first, then all percentages added together. The order of the list has no effect.</summary>
    public static int Value(int baseValue, SimId owner, Stat stat, Modifier[] modifiers, int count)
    {
        int add = 0, percent = 100;
        for (int i = 0; i < count; i++)
        {
            ref readonly Modifier m = ref modifiers[i];
            if (m.Stat != stat || !m.Owner.Equals(owner)) continue;
            if (m.Kind == ModifierKind.Add) add += m.Amount; else percent += m.Amount;
        }
        return Math.Max(0, (baseValue + add) * Math.Max(0, percent) / 100);
    }

    /// <summary>Call once in each tick, at a fixed place in Step. Keeps the order of the others.</summary>
    public static int RemoveExpired(Modifier[] modifiers, int count, int tick)
    {
        int kept = 0;
        for (int i = 0; i < count; i++)
            if (modifiers[i].EndsAtTick == 0 || modifiers[i].EndsAtTick > tick) modifiers[kept++] = modifiers[i];
        return kept;
    }
}
```

With the example: (10 + 5 − 3) × 200 % = 24, whatever came first.

## Decide these with the user

| Question | Usual answer |
| --- | --- |
| Do two +50 % give +100 % or +125 %? | +100 %. Adding percentages is easy to explain and grows slowly. Multiplying is exciting and gets out of control |
| The same buff twice? | Restart its time. Alternatives: stack up to a limit, or keep the stronger one |
| Maximum health goes down while health is full? | Limit health to the new maximum. When it goes up again, don't heal |
| Is there a limit, such as at most 80 % less damage? | Put the limit in `Value`, so that nobody can forget it |

## Pros, cons, limits

- **Pro:** potions, swords, curses and level bonuses are one system, and each one disappears cleanly.
- **Con:** the value is calculated at each use. That is fine for small lists. If the profiler shows it, store the result for each unit and
  calculate it again when a modifier is added or removed. The stored result must then be copied and hashed too, or calculated
  again after each rollback.
- **Speed and position:** give speed as a whole number too, such as hundredths, and convert it when you move the unit.

**Seen in:** [Broker Chain](https://www.youtube.com/watch?v=gYYfrtq6MrA). There, modifiers apply in the order in which they were added, so the
result depends on which potion was first. The fixed order above avoids that.
**More:** [Dirty Flag](https://gameprogrammingpatterns.com/dirty-flag.html)
