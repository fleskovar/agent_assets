# Where the videos and your C# skills disagree

This compares the 58 videos ([full summary](video-research.md)) with your `software-developer-csharp` package, and records what was decided for the new game skills. The [decisions](#decisions) and what follows from them are at the end.

## The short version

They want different things. The videos aim for code that is quick to extend and easy for designers to use inside the Unity editor. Your skills aim for game rules that run without Unity, create no garbage during play, and can be tested in milliseconds. Most disagreements follow from that.

| # | Topic | How big is it? | Decision |
| --- | --- | --- | --- |
| 1 | [Do ability effects act directly?](#1-do-ability-effects-act-directly) | **Large** | Blend the two |
| 2 | [Can assets hold live values?](#2-can-assets-hold-live-values) | **Large**, but only for half of the idea | Keep yours |
| 3 | [Can anything be reached from anywhere?](#3-can-anything-be-reached-from-anywhere) | **Large** | Keep yours |
| 4 | [Do commands run themselves?](#4-do-commands-run-themselves) | Medium | Keep yours |
| 5 | [Enum or state objects?](#5-enum-or-state-objects) | Small: they differ on when to upgrade | Assumed: keep yours |
| 6 | [Rules built from small pieces?](#6-rules-built-from-small-pieces) | Small to medium | Allow them if built once |
| 7 | [Add a dependency injection framework?](#7-add-a-dependency-injection-framework) | Barely a disagreement | Keep yours |

---

## 1. Do ability effects act directly?

**Example:** a fireball deals 10 damage and knocks the target back.

| | Videos | Your skills |
| --- | --- | --- |
| How it works | Each effect [does its own work](https://www.youtube.com/watch?v=6qd22ulEds4&t=62s): finds the target's health, subtracts, pushes the body | The rule [works out a result](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L487) ("10 damage, not dead") and a thin Unity script applies it |
| Adding an effect | One small class, then pick it from a list in the inspector | One rule, plus code that applies its result |
| Testing | Needs Unity objects with health and physics | Runs without Unity |
| Main risk | Rules and engine calls get mixed together, effect by effect | More code for simple effects |

**Where they agree:** abilities should be data, not a growing `if/else`. The videos also tell you to [keep logic out of MonoBehaviours](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=426s). The ability videos just don't apply that to effects.

**When the video way is fine:** pure spectacle, such as a sound or a particle.
**When yours is needed:** anything that affects the outcome, such as armour, critical hits and level scaling. That includes knockback, because it moves a character.

**Decision:** take the videos' effect list and apply your rule to the maths. Effects describe what they want, plain C# calculates the result, and one place applies it. The list lives in config files or code, not in the inspector. Lasting effects keep their timer on the target, which also avoids the [overwritten timer problem](video-research.md#6-gameplay-systems).

---

## 2. Can assets hold live values?

**Example:** the score.

ScriptableObjects do three different jobs, and only one is disputed:

| Job | Videos | Your skills | Conflict? |
| --- | --- | --- | --- |
| Settings, such as enemy stats | Yes | [Yes](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L257), copied into plain data before the rules use them | Minor |
| Events, such as "player died" | [Yes](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=518s) | [Yes](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L169), for infrequent events between systems | No |
| Live values, such as the current score | [Yes](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=182s) | [No](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L368) | **Yes** |

**Why the videos do it:** pickups and the UI share a score asset without knowing about each other. You can also watch and change it in the inspector while playing.

**Why your skills forbid it:** changes made during play stay in the asset in the editor, so testing can silently rewrite your designers' numbers.

**Fairness to the video:** it notices this problem. It stores the starting value separately and [resets when play begins](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=427s). That works, but every new kind of asset has to join in. One asset also means one value, so two players or two enemies can't each have their own without extra work.

**Decision:** keep your rule. Live values belong to the game state, which can then be saved, replayed and sent. Because you want little inspector use, settings also move to config files, and events are plain C#.

---

## 3. Can anything be reached from anywhere?

**Example:** the player fires and needs the closest enemy.

| | Videos | Your skills |
| --- | --- | --- |
| Shared systems | [Singletons](https://www.youtube.com/watch?v=LFOXge7Ak3E) in several flavours | [Handed over at start-up](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L326) by one script |
| Events between systems | A [global event bus](https://www.youtube.com/watch?v=4_DTAnigmaQ) | [Avoid changeable global data](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L328). No event bus advice |
| Finding things | A [global registry](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=791s) | [Avoid searching the scene](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L319). No registry advice |
| Setting up a new script | Nothing to do | It must be given what it needs |
| Reading a class | Its needs are hidden inside | Its needs are visible |
| Testing | Leftovers from one test can affect the next | Each test starts clean |

**Where they agree:** the videos don't really love singletons either. One [removes a score singleton](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=61s) because of the dependencies it creates, and another [walks from direct creation to dependency injection](https://www.youtube.com/watch?v=JSqE4C7ZZos&t=122s).

**A gap on your side:** your skills say what to avoid but don't answer "how do I find all enemies?" or "how do unrelated systems hear about this?". People reach for globals because those needs are real.

**Decision:** keep your rule. I'd also fill the gap. An event bus and a registry are both good ideas and neither has to be global. Create one of each at start-up and hand them to whoever needs them. Prototypes follow the same rule, so nothing has to be untangled later.

---

## 4. Do commands run themselves?

**Example:** "attack", queued as part of a combo.

| | Videos | Your skills |
| --- | --- | --- |
| A command is | An object that [knows how to do it](https://www.youtube.com/watch?v=GL1w7IZ1OYU&t=61s) | [A note saying what to do](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L236), and something else does it |
| Picture it as | A wind-up toy | A line on a to-do list |
| Combos and queues | Easy | Easy |
| Waiting for an animation | Natural, because the command waits for itself | The thing running it has to handle waiting |
| Saving, replaying, sending online | Hard, because it holds the live hero | Easy, because it is only data |
| Memory | A small object each time | None in a queue |

**A point against the video:** it says commands can be [saved and sent over the network](https://www.youtube.com/watch?v=GL1w7IZ1OYU). That is true of the pattern, but the commands it goes on to build hold a reference to the hero, so they'd need converting first.

**A point against your skill:** it says commands that run themselves [can't be logged or replayed](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L365). Logging does work, and one video [adds it neatly](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=785s). Saving and replaying are the real problems.

**Decision:** keep your rule, with no exceptions. A combo is a list of data commands, and the animation is Unity's reaction to them. I'd still correct the logging claim.

---

## 5. Enum or state objects?

**Example:** an enemy that idles, chases and attacks.

I overstated this one before. Your skill doesn't reject state objects. It says to [start with an enum](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L214) and use objects when states have [their own data and behaviour](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L216). The videos [start with objects](https://www.youtube.com/watch?v=NnH6ZK5jt7o), and one [adds nesting](https://www.youtube.com/watch?v=c-XoTg6Fba4) for complex characters.

| | Enum | State objects | Nested states |
| --- | --- | --- | --- |
| Good for | A few simple states | States that start and stop things: animations, timers, sounds | Several states that share the same logic |
| Saving the game | Trivial | You need to convert it | You need to convert it |
| Seeing it all at once | One short block | Spread over several files | Spread, with levels |
| Gets painful when | Every state needs enter and exit steps | The same check is copied into several states | The character is actually simple |

**Where they agree:** create state objects once and reuse them. Your skill [requires it](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L217), and the platformer video creates its states [during set-up](https://www.youtube.com/watch?v=NnH6ZK5jt7o&t=733s).

**Assumed, not confirmed:** keep your order. I'd replace "has genuinely become unreadable" with signs people can spot:

- Move from enum to objects when states need their own enter and exit steps, or their own timers.
- Move from flat to nested when you copy the same check into a third state.

---

## 6. Rules built from small pieces?

**Example:** "can target" means alive, in range and in line of sight.

| | Videos | Your skills |
| --- | --- | --- |
| Approach | Join small checks into [one reusable rule](https://www.youtube.com/watch?v=pPHdF2r6TmU), or pass a value through [a chain of steps](https://www.youtube.com/watch?v=DbOKwASHGVA) | [No chains of stored functions](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L439), and write plain loops in code that runs every frame |
| Reason | Reuse, and rules that read like sentences | Stored functions are slower to call and can create garbage |

**What the cost really is:** a stored function creates garbage when it is *made*, not each time it is *called*. Building the rule every frame is the expensive mistake. The targeting video starts that way and then [moves it to set-up](https://www.youtube.com/watch?v=pPHdF2r6TmU&t=429s). Your own skill recommends the same trick, [caching the function](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L130). A small calling cost remains, which matters for thousands of calls per frame and not for a few dozen.

The two videos also differ. The targeting rule uses small value types and no stored functions, so it fits your rules much better than the chain, which is [turned into a stored function](https://www.youtube.com/watch?v=DbOKwASHGVA&t=305s) on purpose.

**Decision:** allow the targeting style when it is built once and reused. Keep the longer chain for code that runs occasionally, such as damage calculation. Keep plain loops for anything that runs per bullet or per particle.

---

## 7. Add a dependency injection framework?

I overstated this one too. One video [introduces Reflex](https://www.youtube.com/watch?v=6bJmEnpxVoI) and recommends it. Your skill says to [use a framework if the project already has one](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L345), Reflex included, and otherwise to connect things by hand.

The DI principle video says every approach it shows is [a valid choice](https://www.youtube.com/watch?v=JSqE4C7ZZos&t=425s). Both sides agree on the principle that matters: classes are given what they need.

| | By hand | Framework |
| --- | --- | --- |
| Set-up | One script you can read | A package and its own rules |
| Mistakes | Most are caught when compiling, but a forgotten hand-over isn't | Often show up when the game runs |
| Gets painful when | The start-up script becomes huge | The project is small |

**Decision:** keep your rule.

---

## Smaller differences

These weren't discussed. The last column is my suggestion.

| Topic | Videos | Your skills | Suggestion |
| --- | --- | --- | --- |
| Builder | [A separate builder class](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=75s) | [Built-in C# syntax](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L41) | Yours for simple data. A builder when steps have an order or something must not be left out |
| Interfaces | [Start with them](https://www.youtube.com/watch?v=68SJ9m1sq0U) | [Only at real boundaries](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L363) | Yours. "Damageable" passes both tests because many things can be damaged |
| Dragging collaborators into the inspector | [Encouraged](https://www.youtube.com/watch?v=xcGPr04Mgm4), even for interfaces | [Only data and scene references](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L317) | Yours, and stricter: you want as little inspector use as possible |
| Visitor | [The full pattern](https://www.youtube.com/watch?v=Q2gQs6gIzCM) | [A switch over known types](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L40) | Yours. The author calls it the hardest pattern to learn |
| Template Method | [Taught with care](https://www.youtube.com/watch?v=sHmmK9ufkU4) | [Prefer composition](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L36) | Yours. The video ends up mixing in composition too |
| Test stand-ins | [A mocking library](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=565s); another video [writes one by hand](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=304s) | [Prefer hand-written](../../packages/software-developer-csharp/.apm/skills/testing-csharp/SKILL.md#L111), library allowed | Yours |
| Low-garbage LINQ | [ZLinq in every project](https://www.youtube.com/watch?v=gX5nD2LeAvQ&t=855s) | [No LINQ in per-frame code](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L71). ZLinq isn't mentioned | Open. ZLinq removes most of the garbage your rule is about |
| Returning several values | [Tuples](https://www.youtube.com/watch?v=mAfpfUYhpAs&t=489s), though the author says a named type is clearer for public code | [No tuples from public methods](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L187) | Yours |
| Leaving a method early | Common throughout | [One exit](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L503) | Yours, since it is a house style. Expect video code to need reworking |

## Where they already agree

- Numbers and settings live in data, not code.
- Keep game rules out of MonoBehaviours so they can be tested quickly.
- Prefer small components over deep inheritance.
- Reuse objects such as bullets instead of creating and destroying them.
- Always unsubscribe from events.
- Split the project so the compiler enforces who may use what.
- Be careful with destroyed Unity objects, because they only look null.

---

## Decisions

| # | Topic | Decision |
| --- | --- | --- |
| 1 | Ability effects | Effect lists as data, maths in plain C# |
| 2 | Live values in assets | Never |
| 3 | Global access | No. Everything is handed over at start-up |
| 4 | Commands | Data only. Saving, replaying and sending online must be easy |
| 5 | State machines | Enum first, as in your existing rule |
| 6 | Small-piece rules | Allowed if built once, not every frame |
| 7 | DI framework | Only if the project already has one |

**What the skills must support**

- Replays, undo and multiplayer are key requirements.
- In multiplayer, every player runs the simulation and a server decides the actual state.
- Undo means rolling back the full state, so that the same feature supports rollback in multiplayer.
- Tuning happens in code and config files. The Unity inspector is used as little as possible.
- A prototype must be able to grow into a long-lived project without a rewrite.

## What follows from these decisions

### The game rules become a separate simulation

Replays, undo and multiplayer all need the same thing: the rules take *current state plus commands* and produce the *next state*, with nothing else sneaking in. Unity then only shows the result and collects input. This idea should be the spine of the new skills.

| Rule | Why | What it changes in the video advice |
| --- | --- | --- |
| Commands and state refer to things by ID, not by object | An object reference can't be saved or sent | The [combo commands](https://www.youtube.com/watch?v=GL1w7IZ1OYU&t=61s) hold the hero directly |
| Time advances in fixed steps, and durations are counted in steps | Everyone must agree when a buff ends | [Buff timers](https://www.youtube.com/watch?v=gYYfrtq6MrA&t=368s) and [poison timers](https://www.youtube.com/watch?v=L0cXb-ettK4&t=127s) run on frame time |
| Random rolls come from one seeded generator stored in the state | Replays must roll the same loot | The [loot pickers](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=182s) already accept a generator, which helps |
| Order is always explicit | Two machines must loop through things in the same order | The [registry](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=791s) uses a set, which promises no order. Buffs need a fixed order too |
| Anything that affects the outcome is decided by the rules | Otherwise players see different results | Knockback moves a character, so it is a rule. Sound, particles and camera shake are not |
| The rules report what happened, and Unity reacts | Effects can be skipped when fast-forwarding a replay | Fits [command versus notification](https://www.youtube.com/watch?v=za91AjX-V7M&t=367s) |
| Coroutines, UniTask and R3 stay on the display side | They depend on frame timing | Still useful for animation, loading and UI |

Undo restores a [snapshot](https://www.youtube.com/watch?v=sDNLXnIJP6k&t=793s) of the full state. The same feature gives you save games, lets a replay jump to a point in time, and lets multiplayer correct a wrong prediction.

### Tuning moves out of the inspector

- Enemy stats, abilities, loot tables and effect lists live in config files or C#. They are loaded and checked at start-up, then treated as read-only.
- Files can be compared in Git, edited in any editor and changed by an agent. The cost is losing drag-and-drop, so clear error messages for bad values matter.
- A replay should record which config version it used, because changing a number changes the outcome.
- Prefabs, sprites and sounds still have to be linked somewhere. One table from ID to asset keeps that in a single place.
- Several video topics drop out: custom inspectors, dragging in interfaces, Alchemy and Odin, and ScriptableObject variables.

### From prototype to production

The trick is to separate what is **cheap now but expensive to add later** from what can safely wait.

| From day one, even in a prototype | Add later, when this happens |
| --- | --- |
| Rules in plain C#, in their own module that can't use Unity | More [modules](video-research.md#assembly-definitions): when compile times or unwanted dependencies hurt |
| Player actions as data commands | Networking: when the game is fun locally |
| Fixed steps and seeded randomness | Object pooling: when the profiler shows garbage |
| IDs instead of object references | State objects or nested states: when the enum shows the signs in [topic 5](#5-enum-or-state-objects) |
| Tuning values in one config place | Config checks and live reload: when several people edit it |
| One start-up script that connects everything | DI framework: when that script becomes hard to manage |
| One test that replays the same commands twice and compares the result | A larger test suite: as rules settle |

The last row on the left is the most valuable. That single test catches most accidental breaks in replay and multiplayer support on the day they happen.

A prototype can still be ugly. It can use placeholder art, one level and hard-coded menus. What it shouldn't do is let Unity objects own the rules.

### Edits your existing C# skills would need

| Now | Change | Reason |
| --- | --- | --- |
| [Tuning values belong in a ScriptableObject](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L215) | Allow config files or code, and make them the default here | Your tuning preference |
| [Enemy types as ScriptableObjects](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L257) | Same. The step that converts to plain data stays | Same |
| [Self-running commands can't be logged or replayed](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L365) | They can be logged, but not saved or replayed easily | Accuracy |
| [No chains of stored functions](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L439) | Allow small rules that are built once | Decision 6 |
| [`record struct` for small values](../../packages/software-developer-csharp/.apm/skills/clean-code-csharp/SKILL.md#L177) | Add a Unity note: use a plain `readonly struct` | Unity 6.7 uses C# 9, and `record struct` needs C# 10 |
| [ScriptableObject event channels as the usual Unity choice](../../packages/software-developer-csharp/.apm/skills/design-patterns-csharp/SKILL.md#L169) | Prefer events or an event bus connected in code | Event channels are assets linked in the inspector |
| No advice on event buses or registries | Add both, handed over at start-up and with a fixed order | Fills the gap from topic 3 |

None of these edits have been made.

## Your answers

| Question | Answer |
| --- | --- |
| What kind of multiplayer? | Both. Each player runs the simulation, then syncs with the server's state |
| What does undo mean? | Full state rollback. Mandatory |
| Which config format? | JSON for data, C# for anything with logic |
| State machines | Enum first |
| Unity version | Unity 6, latest available |
| Packages | Two, organised by problem, linking to `software-developer-csharp` |

The [skills outline](skills-outline.md) turns these into a list of skills for you to approve.
