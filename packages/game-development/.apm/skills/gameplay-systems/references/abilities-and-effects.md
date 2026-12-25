# Abilities and effects

**Problem.** Each new spell adds a condition to a large method, until nobody dares to change it.

**Idea.** An ability is a list of small effects. The code runs the list and doesn't know the spell.

```json
{ "Id": "fireball", "CooldownTicks": 180, "Range": 8,
  "Effects": [ { "Kind": "Damage", "Amount": 20 },
               { "Kind": "Burn", "Amount": 2, "EveryTicks": 30, "DurationTicks": 180 } ] }
```

```csharp
public enum EffectKind : byte { Damage, Heal, Burn, Stun }

/// <summary>Part of the config.</summary>
public sealed class EffectDef { public EffectKind Kind; public int Amount, EveryTicks, DurationTicks; }

/// <summary>Part of the config.</summary>
public sealed class AbilityDef { public string Id = ""; public int CooldownTicks; public float Range; public EffectDef[] Effects = new EffectDef[0]; }

/// <summary>An effect that lasts. Part of the state: one new entry for each cast and target.</summary>
public struct ActiveEffect
{
    public SimId Target, Source;
    public EffectKind Kind;
    public int Amount, EveryTicks, NextTick, EndsAtTick;
}

/// <summary>Collected in the tick and applied at its end, so that the order of the units has no effect.</summary>
public struct HealthChange { public SimId Target, Source; public int Amount; }

public static class Effects
{
    /// <summary>The one place that knows what each kind does at the start.</summary>
    public static void Start(EffectDef def, SimId source, SimId target, int tick, List<ActiveEffect> active, List<HealthChange> changes)
    {
        switch (def.Kind)
        {
            case EffectKind.Damage: changes.Add(new HealthChange { Target = target, Source = source, Amount = -def.Amount }); break;
            case EffectKind.Heal: changes.Add(new HealthChange { Target = target, Source = source, Amount = def.Amount }); break;
            case EffectKind.Burn:
            case EffectKind.Stun:
                active.Add(new ActiveEffect
                {
                    Target = target, Source = source, Kind = def.Kind, Amount = def.Amount, EveryTicks = def.EveryTicks,
                    NextTick = tick + def.EveryTicks, EndsAtTick = tick + def.DurationTicks
                });
                break;
            default: throw new ArgumentOutOfRangeException(nameof(def), def.Kind, "unknown effect");
        }
    }

    /// <summary>Call once in each tick, before the changes are applied.</summary>
    public static void Run(List<ActiveEffect> active, int tick, List<HealthChange> changes)
    {
        for (int i = 0; i < active.Count; i++)
        {
            var e = active[i];                       // a copy: write it back after a change
            if (e.Kind != EffectKind.Burn || tick != e.NextTick || tick > e.EndsAtTick) continue;
            changes.Add(new HealthChange { Target = e.Target, Source = e.Source, Amount = -e.Amount });
            e.NextTick += e.EveryTicks;
            active[i] = e;
        }
        active.RemoveAll(e => tick >= e.EndsAtTick);
    }
}
```

`active` belongs to the state, so copy it and hash it. Check the config when you load it: a burn needs `EveryTicks` above 0.

## Decisions

- **The target owns the effects on it.** When the target dies or is removed, remove its effects. When the *caster* dies, the poison normally
  goes on, and `Source` still says who gets the points.
- **One entry for each cast.** Never keep a timer or a target in the definition. All casts share the definition, so the second cast would
  overwrite the first.
- **Can the same effect be there twice?** Choose for each kind: a second entry, a new end time, or the stronger one.
- **Everything with health can be a target.** Doors and barrels are units without a player, so they burn too.
- **Casting time** is a unit mode ("casting until tick 540"). A stun changes the mode, and that ends the cast.
- **Target selection** (one unit, all in a circle, the caster) is a second small enum in the ability and not an effect.
- **Animation, sound and particles** are not in the ability of the rules. The display finds them with the ability ID.

## Pros and cons

- **Pro:** most new abilities are only config. The number of effect kinds stays small.
- **Con:** a mistake moves from code to data. Good checks at loading are necessary.
- **When an ability doesn't fit:** add a new effect kind with a clear name. If a kind has five optional numbers, it is really two kinds.

**Seen in:** [Using Data to Drive Gameplay Systems](https://www.youtube.com/watch?v=6qd22ulEds4),
[Flexible, Long Running Effects](https://www.youtube.com/watch?v=L0cXb-ettK4)
