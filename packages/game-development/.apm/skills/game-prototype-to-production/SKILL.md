---
name: game-prototype-to-production
description: >-
  Starts a game as a small prototype that can grow into the finished product without a rewrite. Lists the few things
  that must be right on day one, what can wait, and the sign that tells you to add each later part, such as modules,
  pooling, networking or a dependency injection framework.
  Use when starting a new game or game jam project that may grow, deciding whether a prototype is ready for production,
  or judging whether a new layer, pattern or library is needed yet.
---

# From prototype to production

Separate what is **cheap now and expensive later** from everything that can wait. Do the first group on day one, even in a
rough prototype. Refuse the second group until its sign appears.

**Not for throwaway code.** If the code only answers one question ("is this jump fun?") and is then deleted, skip this skill.
Use the `prototype` skill if it is installed. If you don't know whether the game will continue, use this skill: day one costs
little.

## Day one

| Do this | Because later it means |
| --- | --- |
| Rules in plain code, in their own module that can't use the engine | Untangling rules from every scene object |
| Player actions as data commands | Rewriting input, AI and network code together |
| Fixed ticks and a seed in the state | Hunting for differences in the whole code base |
| IDs instead of object references | Changing almost every line of the rules |
| Balance values in one config class | Searching for numbers in many files |
| One start-up script that connects everything | Finding out who creates what, and when |
| One test that plays the same commands twice and compares the result | Finding a month of small breaks at once |

[game-simulation-core](../game-simulation-core/SKILL.md) has the code for all of this. For Unity, `unity-game-shell` connects it to a
scene, if the `game-development-unity` package is installed.

**What may stay ugly:** placeholder art, one level, menus with fixed text, no sound, one file for all rules, an `if` where a
pattern would be nicer. **What may not:** an engine object that owns a rule, such as health in a scene object.

## A first structure

```
Rules/        state, commands, step, config class     (no engine)
Shell/        start-up script, runner, input, views   (engine)
RulesTests/   the replay test, then one test for each rule that broke
Config/       balance values as text, when you need them
```

Three modules are enough at the start: rules, shell and tests.

## Later, when you see the sign

| Add | When you see this | Not because |
| --- | --- | --- |
| Config files with checks and live reload | You tune numbers every day, or a second person does | "We may have designers one day" |
| Another module | Two parts change at different times, or someone uses code that they shouldn't | A folder exists |
| Checkpoints in the recording | Jumping back is slow | |
| Networking library | The game is fun with two people on one machine, or with bots | It is on the roadmap |
| Object pooling | The profiler shows garbage or pauses | Many videos recommend it |
| State objects or nested states | The signs in [game-behaviour-rules](../game-behaviour-rules/SKILL.md) | The enum has four values |
| Event bus | Many unrelated listeners in different scenes need the same news | Two classes must talk |
| Dependency injection framework | The start-up script is hard to change even after you split it into functions | It looks more professional |
| More tests | A rule is settled, or a bug came back | A coverage number |
| Reactive or async libraries | Code that waits or combines input is hard to follow | |

Before adding something, name the sign that you saw. If you can't, write the idea down and go on.

## Split into modules

1. Start with the wall around the rules. It is the only wall that matters on day one.
2. Add one module at a time. Take the code that depends on nothing else first.
3. Split by responsibility and by how often things change. "Managers", "Utilities" and "Helpers" are not responsibilities.
4. Dependencies point towards the stable part: shell → rules, never the other way.
5. If two modules need each other, the cut is in the wrong place. Join them, or move the shared part down.
6. If two modules always change together, join them.

## Is this prototype ready to grow?

Answer from the code, not from memory:

- [ ] Can the rules run in a test without the engine?
- [ ] Does the same recording give the same result twice?
- [ ] Is there one place where a match is created?
- [ ] Can you change a balance value without searching?
- [ ] Do commands say what the player wants, not what the result is?
- [ ] Can a display object be deleted without changing the outcome of a match?

**All yes:** continue, and add parts by their signs. **Some no:** repair those first, one rule at a time. Move the rule into the
simulation, let the old object only display it, add a test, then take the next rule. **Mostly no, and small:** write the rules new
from what you learned. Keep the art, levels and numbers. Tell the user which case applies, and why, before you start.

## Pros and cons

- **Pro:** no big rewrite between "fun" and "product". Bugs in the prototype can already be replayed.
- **Pro:** the later parts are optional, so a small game stays small.
- **Con:** the first hour is slower than putting logic into scene objects.
- **Con:** the engine's physics and character controller are not available for the rules. For a game that is about physics,
  see the costs in [game-simulation-core](../game-simulation-core/SKILL.md#what-it-costs).
