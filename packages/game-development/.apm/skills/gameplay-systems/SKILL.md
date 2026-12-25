---
name: gameplay-systems
description: >-
  Recipes for common gameplay systems: stats with buffs and debuffs, abilities as lists of effects, damage over time,
  weighted loot, quests, and equipment sets that must match. Each one is plain data plus one function, so it works with
  replays, undo, saves and multiplayer.
  Use when building or repairing buffs, abilities, spells, poison, loot tables, drop rates, quests, equipment or card bonuses.
---

# Gameplay systems

Each recipe has the same form: **a definition** (config, never changes in a match), **a small record in the state** (what is active now),
and **one function** in the rules that uses both.

| You need | Read | Main idea |
| --- | --- | --- |
| Buffs, debuffs, equipment bonuses | [Stats and buffs](references/stats-and-buffs.md) | Never change the base value. Calculate the result from a list of modifiers |
| Spells, skills, poison, stun | [Abilities and effects](references/abilities-and-effects.md) | An ability is a list of effects. An effect that lasts belongs to its target |
| Drops, chests, card packs | [Loot](references/loot.md) | Weights instead of percentages, and rolls from the seed in the state |
| Quests, achievements, tutorials | [Quests](references/quests.md) | Count progress inside the rules, with goals as data |
| Themed sets, stacked card bonuses | [Matching sets and stacked bonuses](references/sets-and-stacking.md) | List what belongs together in one entry |

## Rules for all of them

1. **Definitions are data, and the maths is code.** The config says `Damage 20, Burn 3 s`. The code knows what damage and burn are.
   Don't put formulas or little scripts into the config: they can't be checked, tested or found.
2. **What is active is in the state.** An active buff is an entry with target, amount and end tick. It is not an object with a timer. An
   object would not be copied by a snapshot, so the buff would survive an undo.
3. **Refer to definitions by ID.** The state says "ability 12". The config says what that is.
4. **Say the order.** Flat bonuses before percentages, damage before healing, or something else, but always the same. Players notice.
5. **Clean up when the owner dies or disappears.** Decide for each list what happens then.
6. **One place for each kind.** A new effect kind is a new enum value and a new case in one `switch`. If you must edit several files, bring them together.

Rules in [game-simulation-core](../game-simulation-core/SKILL.md) apply: whole numbers, ticks, IDs, and each new list in `CopyFrom` and `Hash`.

## When not to use these recipes

- **One buff in the whole game:** a field such as `StrongUntilTick` is enough. Change to a list at the third one.
- **Each ability is completely unique**, as in some puzzle games: write a function for each. A shared list of effects would have one user for each kind.
- **Not a multiplayer or replay game, and it never will be:** the order and data rules are still useful, but objects with timers do work.

## Finish

Test each system with one normal case, one case where two effects meet, and one rollback in the middle of an active effect. The last
one finds the forgotten fields.
