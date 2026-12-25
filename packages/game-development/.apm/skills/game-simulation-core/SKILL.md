---
name: game-simulation-core
description: >-
  The foundation for a game that needs replays, undo, saves or multiplayer. The game rules are a separate
  simulation that turns the current state plus player commands into the next state, in plain C# without the engine.
  Covers state, commands, fixed ticks, seeded randomness, IDs, events, movement and collision.
  Use when starting the rules of a game, adding movement, hits, timers or randomness to them, or when the same
  match gives different results.
---

# Game simulation core

The game rules are one function:

> current state + commands of this tick → next state + a list of what happened

Everything else is outside it: input, graphics, sound, network, files. Replays, undo, saves and multiplayer then
need no changes to the rules, because all of them do one of two things: restore a state, or run ticks again.

**Start from the example.** Copy [GameRules.cs](assets/GameRules.cs) and [GameRulesTests.cs](assets/GameRulesTests.cs)
into the project, then replace the units and commands with those of the game. It is a small arena game in one
file, in C# 9, so that Unity 6 compiles it.

## The parts

| Part | What it is | Rule |
| --- | --- | --- |
| **State** | All data that changes during a match and affects the outcome | Plain values in arrays. No references to objects, timers, delegates or engine types |
| **Command** | What a player *wants*: "move left", "attack unit 7" | Plain data. Never the result ("lose 10 health"), because then a cheater decides the result |
| **Config** | Balance values | Loaded and checked before the match. Never changed during it |
| **Step** | Runs one tick | Reads only its arguments |
| **Event** | What happened: "unit 7 lost 10 health" | For the display only. No rule reads it |

## The rules

1. **Time is a tick counter.** Use 60 ticks for each second. A cooldown is stored as the tick at which it ends,
   not as a timer that counts down with frame time.
2. **Randomness is part of the state.** Keep the seed in the state, and use one function to roll. Then a rollback
   also takes back the luck.
3. **Refer to things by ID.** A reference points to the old object after a rollback. An ID still works.
   An ID is never used twice in a match.
4. **Whole numbers for health, damage, money and time.** Use percentages, such as 150 for +50 %, instead of 1.5.
5. **One type for positions.** Only `SimVector` holds a position or direction. If the game later needs exact numbers
   on every machine, that change starts in one place.
6. **Fixed order.** Loop over arrays by index. The order of a `Dictionary` or `HashSet` is not guaranteed.
   Sort commands by player before the tick.
7. **Decide first, apply after.** Collect the damage of a tick, then subtract it. Otherwise the player who is first in
   the array wins each tie.
8. **Check every command in the rules:** owner, range, cooldown, target alive. Ignore a bad command. Do not throw.
9. **No engine in the rules.** No physics engine, character controller, navigation or animation events: their inner state
   can't be saved and restored exactly. See [movement and collision](references/movement-and-collision.md).

## Add something to the rules

1. Add the field to the state. Add it to `CopyFrom` and to `Hash` in the same edit.
2. Add a command kind if a player starts it, and the checks for it.
3. Add the change to `Step`. Put it at a fixed place in the order, and say why if the place matters.
4. Add an event kind if the display must show it.
5. Add a test that plays the new feature. Then add the new command to the bot in the "same commands, same result" test.

A missing field in `CopyFrom` is the most common bug of this design: everything works until the first rollback.
If the state is large, put related fields in one struct, because a struct is copied as a whole.

## The one test that you must have

Play the same commands twice and compare `Hash()` after each tick. Then restore a snapshot from the middle, play the
rest, and compare again. This test finds most accidental breaks of replay and multiplayer on the day they happen. Both
versions are in [GameRulesTests.cs](assets/GameRulesTests.cs). If it fails, see
[repeatable results](references/repeatable-results.md).

## What it costs

| Advantage | Cost |
| --- | --- |
| Replays, undo, saves and prediction share one mechanism | You write simple movement and hit checks yourself |
| Rules are tested in milliseconds, without the engine | The display needs a small layer that reads the state |
| Bugs can be repeated from a recording | Each new field needs care: copy it and hash it |

**It fits badly** when realistic physics *is* the game, such as a tower of falling blocks. Then say so before you start:
undo and prediction would need a physics engine that can save its state. For a game without replay, undo or multiplayer
plans, the split into rules and display is still useful, but the strict points above are optional.

## Which advice wins

The skills of `software-developer-csharp` apply here too. Where they differ, this skill wins inside the rules:

| They say | Here |
| --- | --- |
| `record struct` for small values | `readonly struct`, because Unity 6 uses C# 9 |
| Commands may run or undo themselves | Commands are data, and `Step` runs them. Undo restores a state |
| State objects for a state machine | An enum in the state first: see [game-behaviour-rules](../game-behaviour-rules/SKILL.md) |
| Balance values in ScriptableObjects | Config files or code, passed in as plain data |

## Next

- Replays, undo and saves: [game-replay-undo-save](../game-replay-undo-save/SKILL.md)
- Online play: [game-multiplayer](../game-multiplayer/SKILL.md)
- Buffs, abilities, loot and quests: [gameplay-systems](../gameplay-systems/SKILL.md)

## Further reading

- [Fix your timestep](https://gafferongames.com/post/fix_your_timestep/): why the rules run in fixed steps
- [Command](https://refactoring.guru/design-patterns/command) and [Game Loop](https://gameprogrammingpatterns.com/game-loop.html)
