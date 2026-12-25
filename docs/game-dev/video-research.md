# Game development patterns: what the 58 videos teach

This is a reading summary of 58 git-amend videos, backed up by [refactoring.guru](https://refactoring.guru/design-patterns/csharp) and [unitydesignpatterns.com](https://www.unitydesignpatterns.com/). It exists to help decide what goes into the future skills, so it covers ideas, uses and trade-offs and contains almost no code.

**How it is organised**

- [Chapter 1](#1-pattern-index) lists every pattern, the game system it was used to build, and a link to that moment in the video.
- [Part 1](#part-1-ideas-that-work-in-any-engine) covers ideas that work in any engine.
- [Part 2](#part-2-unity-specific) covers things that only exist in Unity.
- [Chapter 20](#20-what-goes-into-the-skills) has my suggestion for what to keep, plus the choices only you can make.
- The [appendix](#appendix-every-video-in-one-line) has one line per video.

**How to read the claims**

- Anything under "In the videos", and any sentence with a video link, comes from the videos.
- Points from the two websites are attributed to them by name.
- Pros, cons, "Why it matters" and "Skip it when" are my synthesis, unless they carry a link or name a source.
- **My note** marks corrections, warnings, and places where two sources disagree.

The videos were read as transcripts, not watched. Anything shown only on screen, such as code that was never spoken aloud, may be missing.

---

## 1. Pattern index

"Existing skill" shows whether your current `design-patterns-csharp` skill already deals with the pattern: **yes** (it has a section), **brief** (one table row or a passing mention), or **no**. Your other two C# skills overlap with some topics too. That is covered in the chapters and in [chapter 20](#20-what-goes-into-the-skills).

### Classic patterns

| Pattern | What the videos build with it | Watch | Chapter | Existing skill |
| --- | --- | --- | --- | --- |
| Builder | Enemies with many optional settings; multiplayer lobby options | [1 at 1:15](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=75s), [1 at 3:47](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=227s) | [2](#2-creating-objects) | brief |
| Builder | Battle commands; loot droppers; an ability hotbar that can't be built without its view | [22 at 10:40](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=640s), [25 at 8:00](https://www.youtube.com/watch?v=HqUTF6lIp-E&t=480s), [20 at 10:07](https://www.youtube.com/watch?v=v2c589RaiwY&t=607s) | [2](#2-creating-objects) | brief |
| Factory | Swappable weapons for a knight; enemy spawner; hack-and-slash weapons | [2 at 2:01](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=121s), [22 at 4:00](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=240s), [23 at 6:08](https://www.youtube.com/watch?v=OnlR4TczIPY&t=368s) | [2](#2-creating-objects) | yes |
| Abstract Factory | Matching weapon and shield sets for RTS units; themed undead and beast encounters | [2 at 6:50](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=410s), [18 at 1:44](https://www.youtube.com/watch?v=s1Pa48sxjck&t=104s) | [2](#2-creating-objects) | no |
| Flyweight | Projectile settings shared by every fireball; enemy base stats | [11 at 0:00](https://www.youtube.com/watch?v=qHn4sschAro), [22 at 1:16](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=76s) | [2](#2-creating-objects) | yes |
| Singleton | Audio manager and other global managers, in several variants | [12 at 1:50](https://www.youtube.com/watch?v=LFOXge7Ak3E&t=110s) | [7](#7-getting-hold-of-shared-systems) | brief |
| Strategy | Hero spells (shield, projectile, orbiting fireballs); spawn placement; loot drop rules; target selection | [3 at 1:20](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=80s), [22 at 6:10](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=370s), [25 at 4:00](https://www.youtube.com/watch?v=HqUTF6lIp-E&t=240s), [28 at 13:24](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=804s) | [3](#3-swapping-and-combining-behaviour) | yes |
| Template Method | Enemy attack sequence: approach, attack, retreat | [16 at 0:00](https://www.youtube.com/watch?v=sHmmK9ufkU4) | [3](#3-swapping-and-combining-behaviour) | brief |
| Decorator | Stackable cards in a card game; logging added to battle commands | [4 at 1:43](https://www.youtube.com/watch?v=o5Iwu5wpINQ&t=103s), [22 at 13:05](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=785s) | [3](#3-swapping-and-combining-behaviour) | brief |
| Command | Skill combos the player can reorder; hotbar abilities; enemy battle actions | [5 at 0:00](https://www.youtube.com/watch?v=GL1w7IZ1OYU), [20 at 9:30](https://www.youtube.com/watch?v=v2c589RaiwY&t=570s), [22 at 9:05](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=545s) | [3](#3-swapping-and-combining-behaviour) | yes |
| Observer | Health value that notifies the UI; score that reacts to pickups | [9 at 3:00](https://www.youtube.com/watch?v=Qa8QUru6hc0&t=180s), [9 at 0:00](https://www.youtube.com/watch?v=Qa8QUru6hc0) | [4](#4-how-systems-talk-to-each-other) | yes |
| Mediator | AI agents messaging each other; a front desk for hero stats | [13 at 0:00](https://www.youtube.com/watch?v=rRsfikzuobQ), [13 at 11:34](https://www.youtube.com/watch?v=rRsfikzuobQ&t=694s) | [4](#4-how-systems-talk-to-each-other) | no |
| Facade | One call to switch post-processing mood (horror, cinematic, artistic) | [10 at 0:00](https://www.youtube.com/watch?v=qXs6FHuFQ28) | [4](#4-how-systems-talk-to-each-other) | brief |
| Visitor | Power-ups that affect health and mana; coin pickups; AI message payloads | [6 at 0:00](https://www.youtube.com/watch?v=Q2gQs6gIzCM), [21 at 14:25](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=865s), [13 at 2:00](https://www.youtube.com/watch?v=rRsfikzuobQ&t=120s) | [4](#4-how-systems-talk-to-each-other) | brief |
| State | Platformer locomotion, jump and dash; nested player states | [19 at 2:13](https://www.youtube.com/watch?v=NnH6ZK5jt7o&t=133s), [41 at 0:00](https://www.youtube.com/watch?v=c-XoTg6Fba4) | [5](#5-state-and-history) | yes |
| Memento | Saved hotbar loadouts, switched with a button | [8 at 9:00](https://www.youtube.com/watch?v=sDNLXnIJP6k&t=540s) | [5](#5-state-and-history) | no |
| Chain of Responsibility | Quest messages (start, complete, fail); a debug message pipeline | [15 at 0:00](https://www.youtube.com/watch?v=5BxHZOKTxt0), [15 at 7:15](https://www.youtube.com/watch?v=5BxHZOKTxt0&t=435s) | [6](#6-gameplay-systems) | no |
| Adapter, Bridge, Composite, Proxy, Prototype, Iterator | Not taught in the videos; covered from the two websites | none | [11](#11-patterns-the-videos-dont-teach) | mixed |

### Game and architecture patterns

| Pattern | What the videos build with it | Watch | Chapter | Existing skill |
| --- | --- | --- | --- | --- |
| Event Bus | Health and mana orbs reacting to player events | [7 at 0:00](https://www.youtube.com/watch?v=4_DTAnigmaQ), [7 at 11:30](https://www.youtube.com/watch?v=4_DTAnigmaQ&t=690s) | [4](#4-how-systems-talk-to-each-other) | no |
| Broker Chain (Mediator plus Chain of Responsibility) | Attack and defence stats with timed buffs, debuffs and equipment | [14 at 2:53](https://www.youtube.com/watch?v=gYYfrtq6MrA&t=173s) | [6](#6-gameplay-systems) | no |
| Combinator | Targeting rules: alive AND in range AND in line of sight | [17 at 1:58](https://www.youtube.com/watch?v=pPHdF2r6TmU&t=118s) | [3](#3-swapping-and-combining-behaviour) | no |
| Generic processing chain | Distance to score to yes/no; suggested for damage maths | [45 at 0:00](https://www.youtube.com/watch?v=DbOKwASHGVA) | [3](#3-swapping-and-combining-behaviour) | no |
| Null Object | Empty hotbar slots; passive enemy; default spawn placement | [12 at 8:20](https://www.youtube.com/watch?v=LFOXge7Ak3E&t=500s), [16 at 4:05](https://www.youtube.com/watch?v=sHmmK9ufkU4&t=245s), [22 at 6:10](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=370s) | [3](#3-swapping-and-combining-behaviour) | no |
| Object Pool | Fireballs and ice projectiles | [11 at 4:00](https://www.youtube.com/watch?v=qHn4sschAro&t=240s) | [2](#2-creating-objects) | yes |
| Registry | "Which enemies exist right now?" for targeting | [28 at 13:24](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=804s) | [7](#7-getting-hold-of-shared-systems) | no |
| Service Locator | Finding the ability system; global access to a hero mediator | [27 at 5:03](https://www.youtube.com/watch?v=JSqE4C7ZZos&t=303s), [13 at 14:12](https://www.youtube.com/watch?v=rRsfikzuobQ&t=852s) | [7](#7-getting-hold-of-shared-systems) | yes |
| Dependency Injection | Ability system handed to the hero; scene and project containers | [27 at 5:03](https://www.youtube.com/watch?v=JSqE4C7ZZos&t=303s), [49 at 0:00](https://www.youtube.com/watch?v=6bJmEnpxVoI) | [7](#7-getting-hold-of-shared-systems), [17](#17-project-structure-and-dependency-injection) | yes |
| Hierarchical state machine | Grounded (idle, move) and airborne; GTA-style "getting into a car" | [41 at 1:30](https://www.youtube.com/watch?v=c-XoTg6Fba4&t=90s), [41 at 28:34](https://www.youtube.com/watch?v=c-XoTg6Fba4&t=1714s) | [5](#5-state-and-history) | brief |
| MVC / MVP | MMO hotbar; coin counter | [20 at 3:51](https://www.youtube.com/watch?v=v2c589RaiwY&t=231s), [21 at 6:35](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=395s) | [8](#8-structuring-code) | no |
| Data-driven abilities and effects | Fireball that damages and knocks back; damage over time | [30 at 0:00](https://www.youtube.com/watch?v=6qd22ulEds4), [55 at 1:07](https://www.youtube.com/watch?v=L0cXb-ettK4&t=67s) | [6](#6-gameplay-systems) | no |
| Weighted random tables | Loot rarity rolls | [58 at 0:00](https://www.youtube.com/watch?v=uZEFhS1VAlE) | [6](#6-gameplay-systems) | no |
| ScriptableObject variables and events | Score and health shared without direct references | [29 at 0:00](https://www.youtube.com/watch?v=bO8WOHCxPq8), [29 at 8:38](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=518s) | [12](#12-scriptableobjects-and-the-inspector) | brief |
| CRTP (a base class that knows its own subclass) | Type-safe state machine | [44 at 2:10](https://www.youtube.com/watch?v=6sNJ57gnBvg&t=130s) | [10](#10-c-features-worth-knowing) | no |
| Memory Arena | Crafting-tree simulation | [39 at 0:00](https://www.youtube.com/watch?v=qIJxPAJ3R-I) | [16](#16-performance) | no |
| Reactive streams | Double-click detection; HP that drives an "is dead" flag | [36 at 0:00](https://www.youtube.com/watch?v=xaP-EPP7n2Q), [36 at 11:20](https://www.youtube.com/watch?v=xaP-EPP7n2Q&t=680s) | [14](#14-async-and-reactive-code) | no |
| Blackboard | Named only, as a cousin of Mediator and a building block for behaviour trees | [13 at 15:13](https://www.youtube.com/watch?v=rRsfikzuobQ&t=913s) | [4](#4-how-systems-talk-to-each-other) | no |

The author gives two pieces of advice on where to start. If you learn only four patterns, make them [Abstract Factory, Factory, fluent Builder and Strategy](https://www.youtube.com/watch?v=OnlR4TczIPY&t=1465s). In day-to-day work the ones used most are [Factory, Builder, then Command](https://www.youtube.com/watch?v=GL1w7IZ1OYU&t=614s).

---

# Part 1: Ideas that work in any engine

## 2. Creating objects

**The problem.** Games create a huge variety of things: goblins with different stats, weapons, projectiles, UI. If every script builds what it needs directly, each new variety means editing scripts that shouldn't care.

### Builder: assemble something with many options

**Idea.** Instead of one constructor with eight parameters, you describe the object step by step ("named Goblin, speed 5, carrying a club") and ask for the finished result.

**In the videos.** An enemy with several optional settings, then a [wall of multiplayer lobby options](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=184s) turned into a readable sequence. The warning signs are more than four constructor parameters, or several constructors that each add one more. Two extensions follow: a [director](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=375s) that always runs the steps in the right order, and [chained interfaces](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=510s) where each step only offers the valid next step.

**Why it matters.** You can have [a thousand varied goblins](https://www.youtube.com/watch?v=Wud_ooJKdzU&t=123s) without a prefab variant for each, and the code that makes them reads like a description.

- **Pros:** readable; sensible defaults; can refuse to build something incomplete. The [hotbar controller](https://www.youtube.com/watch?v=v2c589RaiwY&t=607s) can't be built without a view.
- **Cons:** extra classes. unitydesignpatterns.com adds that builders fit MonoBehaviours poorly, because Unity creates those itself. Its advice is to let the builder produce data and a factory create the object.
- **Skip it when** there are two or three required values and no options.

**References:** [When, Why, and How to use Builder and Fluent Builder Programming Patterns](https://www.youtube.com/watch?v=Wud_ooJKdzU); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Generics vs. Inheritance: When to Use Each in Game Development](https://www.youtube.com/watch?v=HqUTF6lIp-E); [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY); [Builder (refactoring.guru)](https://refactoring.guru/design-patterns/builder); [Builder (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/builder)

### Factory: one place that knows how to make things

**Idea.** The code that uses a weapon asks for "a weapon" and does not know which class it gets or how it was set up.

**In the videos.** A knight whose start-up code picks sword or bow with a [switch statement](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=121s). Every new weapon would mean editing the knight. Moving creation into factory assets lets a designer [drag in a different factory](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=244s) and the knight never changes. A smaller version is a clearly named creation method such as [create and register](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=38s), for when creating a network player must also trigger game logic.

**Why it matters.** Adding content stops being a code change in unrelated places. It is also the natural place to add pooling later.

- **Pros:** decouples users from concrete types; one place to change. Factories can supply more than game objects, for example [network configuration or save-data access](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=674s).
- **Cons:** another layer. refactoring.guru warns that it can grow into many small subclasses.
- **Skip it when** there is one type and no sign of a second.

**References:** [When to use Factory and Abstract Factory Programming Patterns](https://www.youtube.com/watch?v=Z1CDJASi4SQ); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Code Like a Pro: Refactoring to Patterns!](https://www.youtube.com/watch?v=OnlR4TczIPY); [Factory Method (refactoring.guru)](https://refactoring.guru/design-patterns/factory-method); [Factory (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/factory)

### Abstract Factory: things that must match

**Idea.** A factory that hands out a whole family of objects guaranteed to belong together.

**In the videos.** The best argument for it is a counter-example. A flexible generic factory happily produces [a sword that fires a laser with a plasma explosion](https://www.youtube.com/watch?v=s1Pa48sxjck&t=60s). Every part is valid alone and the combination is nonsense. In the author's words, that approach "enforces categories, but not relationships". An undead factory can only make undead enemies, projectiles and effects.

The final version moves the relationship into data: [one config asset](https://www.youtube.com/watch?v=s1Pa48sxjck&t=340s) lists the enemy, projectile and effect that belong together, and the factory simply reads it.

- **Pros:** impossible to mix themes by accident; a new theme is a new asset.
- **Cons:** refactoring.guru notes the number of classes and interfaces grows quickly. The data version avoids much of that.
- **Skip it when** parts are meant to be mixed freely, as in a loot-heavy game where odd combinations are the fun.

**References:** [Your Factory Pattern Might Be Wrong and You Don't Even Know It](https://www.youtube.com/watch?v=s1Pa48sxjck); [When to use Factory and Abstract Factory Programming Patterns](https://www.youtube.com/watch?v=Z1CDJASi4SQ); [Abstract Factory (refactoring.guru)](https://refactoring.guru/design-patterns/abstract-factory)

### Flyweight and object pooling: share data, reuse objects

**Idea.** These are two separate savings that work well together. *Flyweight* means a thousand fireballs share one copy of the values that never differ. *Pooling* means finished fireballs are switched off and reused instead of destroyed.

**In the videos.** Fire and ice projectiles share a settings asset, and a factory keeps [one pool per projectile type](https://www.youtube.com/watch?v=qHn4sschAro&t=240s). The same idea fixes the enemy spawner, where [every enemy carried its own copy](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=76s) of identical starting stats.

**Why it matters.** Constant creating and destroying causes garbage collection, which players feel as stutter. Shared settings also give designers one place to tune.

- **Pros:** less memory, fewer spikes, one place to balance.
- **Cons:** pooled objects must be fully reset. unitydesignpatterns.com recommends pre-filling pools and choosing their size by profiling.
- **Skip it when** objects are few or long-lived.

**References:** [Flyweight Factory with Unity Object Pooling](https://www.youtube.com/watch?v=qHn4sschAro); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Flyweight (refactoring.guru)](https://refactoring.guru/design-patterns/flyweight); [Object Pooling (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/objectpooling)

---

## 3. Swapping and combining behaviour

**The problem.** "What this thing does" changes more often than anything else in a game. If behaviour is a growing block of `if` statements, every new variation risks breaking the old ones.

### Strategy: make behaviour a replaceable part

**Idea.** Give a behaviour its own object and let the owner hold whichever one it needs.

**In the videos.** A hero whose spells are separate assets: [shield](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=80s), [projectile](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=218s) and [orbiting fireballs](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=390s). The hero only knows how to "cast". The same idea returns for [spawn placement](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=370s), [whether loot should drop](https://www.youtube.com/watch?v=HqUTF6lIp-E&t=240s) and [which enemy to target](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=914s). Strategies can also [contain other strategies](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=672s), such as a spell with its own targeting style.

- **Pros:** add behaviour without touching the owner; easy to test alone; pairs well with data assets.
- **Cons:** refactoring.guru notes it is overkill for a few algorithms that rarely change, and that a plain function often does the job.
- **Skip it when** there are two fixed behaviours. An `if` is fine.

**References:** [Clean Code using the Strategy Pattern](https://www.youtube.com/watch?v=QrxiD2dfdG4); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Generics vs. Inheritance: When to Use Each in Game Development](https://www.youtube.com/watch?v=HqUTF6lIp-E); [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U); [Strategy (refactoring.guru)](https://refactoring.guru/design-patterns/strategy); [Strategy (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/strategy)

### Template Method: fixed steps, variable details

**Idea.** The base class owns the order of the steps, and subclasses fill in individual steps.

**In the videos.** Every enemy attack is [approach, attack, retreat](https://www.youtube.com/watch?v=sHmmK9ufkU4). Subclasses change how each step works but can't skip or reorder them. Optional steps ("hooks") have default behaviour.

The second half is the more useful lesson. A healer enemy that returns [negative damage](https://www.youtube.com/watch?v=sHmmK9ufkU4&t=366s) works mathematically but misleads everyone who reads "damage". The fix is to rename the step "perform action" and plug in a damage action or a heal action, which combines this pattern with Strategy.

- **Pros:** guarantees order; removes duplicated sequences.
- **Cons:** relies on inheritance, so a badly behaved subclass can break code that trusts the base class.
- **Skip it when** the order itself needs to vary. Use composition instead.

**References:** [Template Method: The Pattern That Saves You from Inheritance Headaches](https://www.youtube.com/watch?v=sHmmK9ufkU4); [Template Method (refactoring.guru)](https://refactoring.guru/design-patterns/template-method)

### Decorator: stack extras on top

**Idea.** Wrap an object in another that looks the same from outside but adds something. Wrappers can be stacked.

**In the videos.** A [card game](https://www.youtube.com/watch?v=o5Iwu5wpINQ&t=103s) where bonus cards are played on top of a base card. [Stacking order matters](https://www.youtube.com/watch?v=o5Iwu5wpINQ&t=793s), and here that is a feature: working out the best order is the game. Armour with accessories is suggested as another use. A quieter example wraps battle commands to [add logging](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=785s) without editing them.

- **Pros:** combine effects freely without a class for each combination.
- **Cons:** results depend on order. A card that decorates itself causes [infinite recursion](https://www.youtube.com/watch?v=o5Iwu5wpINQ&t=671s). refactoring.guru notes it is hard to remove a wrapper from the middle, and unitydesignpatterns.com notes that `GetComponent` won't find wrapped objects.
- **Skip it when** effects expire or get removed individually. Use the stat modifiers in [chapter 6](#6-gameplay-systems).

**References:** [How to use the Decorator Pattern (Card Game Example)](https://www.youtube.com/watch?v=o5Iwu5wpINQ); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Decorator (refactoring.guru)](https://refactoring.guru/design-patterns/decorator); [Decorator (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/decorator)

### Command: turn an action into a thing

**Idea.** Wrap "do this" in an object. You can then store it, queue it, reorder it, delay it, save it or [send it over the network](https://www.youtube.com/watch?v=GL1w7IZ1OYU).

**In the videos.** Players [rearrange their own skill combo](https://www.youtube.com/watch?v=GL1w7IZ1OYU&t=552s). The same mechanism is suggested for queuing orders to several RTS units and running them all at once. It also drives the [MMO hotbar](https://www.youtube.com/watch?v=v2c589RaiwY&t=570s), where the next ability can be queued once the current one is nearly finished.

- **Pros:** queues, combos and replays come cheaply; players and AI can issue the same commands. The websites add undo and key rebinding.
- **Cons:** an extra layer between input and action. Undo needs a reverse for every command, and [Memento can be simpler](https://www.youtube.com/watch?v=sDNLXnIJP6k&t=793s).
- **Skip it when** an action happens immediately and is never stored.

**References:** [How to use the Command Pattern (Skill Combos Example)](https://www.youtube.com/watch?v=GL1w7IZ1OYU); [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Memento: Capture Game State Snapshots in Unity](https://www.youtube.com/watch?v=sDNLXnIJP6k); [Command (refactoring.guru)](https://refactoring.guru/design-patterns/command); [Command (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/command)

### Null Object: a harmless "nothing"

**Idea.** Instead of leaving something empty and checking for it everywhere, use an object that does nothing.

**In the videos.** [Empty hotbar slots](https://www.youtube.com/watch?v=LFOXge7Ak3E&t=500s) hold a do-nothing command, so pressing them is safe. A [passive enemy](https://www.youtube.com/watch?v=sHmmK9ufkU4&t=245s) overrides each step with nothing. A [default spawn placement](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=370s) leaves the enemy where it is.

- **Pros:** removes repeated null checks.
- **Cons (my note):** it can hide mistakes. If a slot is empty because of a setup error, nothing complains.

**References:** [Better Singletons in Unity C#](https://www.youtube.com/watch?v=LFOXge7Ak3E); [Template Method: The Pattern That Saves You from Inheritance Headaches](https://www.youtube.com/watch?v=sHmmK9ufkU4); [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q)

### Combinator and processing chains: build rules from tiny pieces

**Idea.** A *combinator* joins small yes/no checks with and, or and not. A *processing chain* passes a value through a series of small steps. Both let you write a rule once and reuse the parts.

**In the videos.** A targeting rule made from [alive, in range, in line of sight](https://www.youtube.com/watch?v=pPHdF2r6TmU). Enemies can reuse the same pieces in another arrangement. The chain example turns [a position into a distance, then a score, then a decision](https://www.youtube.com/watch?v=DbOKwASHGVA&t=62s). Its advanced version only offers steps that are valid at that point, so nobody can assemble them in the wrong order. The author suggests this for [skill bonuses](https://www.youtube.com/watch?v=DbOKwASHGVA&t=918s), where multiplying before adding gives a different number.

- **Pros:** small reusable parts; rules read like sentences; order can be enforced.
- **Cons:** the advanced chain needs a lot of supporting code. The author expects many viewers to call it [too complex](https://www.youtube.com/watch?v=DbOKwASHGVA&t=1041s) and says the simple version already gives most of the benefit.
- **Skip it when** the rule is used once.

**References:** [This Coding Trick Feels Like LEGOs!](https://www.youtube.com/watch?v=pPHdF2r6TmU); [Level Up Your Unity Skills – Master Type-Safe, Reusable Game Logic Chains](https://www.youtube.com/watch?v=DbOKwASHGVA)

---

## 4. How systems talk to each other

**The problem.** The player takes damage. The health bar, sound, camera shake, achievements and AI all care. If the player calls each of them, the player knows about everything and nothing can be removed safely.

### Which one to use

| Situation | Use |
| --- | --- |
| This must happen now, and I know who does it | A direct call |
| Something happened, and others may want to know | Observer / events |
| Same, but sender and listeners shouldn't know each other at all | Event Bus |
| Several peers need to coordinate or message each other | Mediator |
| I want a simple front for a complicated subsystem | Facade |
| Different things should react to me in their own way | Visitor |

The most reusable idea here is [command versus notification](https://www.youtube.com/watch?v=za91AjX-V7M&t=367s). "Take damage" is a command and must happen, so call it directly. "Health changed" is a notification and works with zero listeners. Keeping gameplay on direct calls and leaving UI, audio and effects to events keeps the game correct even when nobody is listening.

### Observer: tell whoever is interested

**In the videos.** Collectibles raise an event and the [score reacts](https://www.youtube.com/watch?v=Qa8QUru6hc0). A reusable [observable value](https://www.youtube.com/watch?v=Qa8QUru6hc0&t=180s) announces its own changes, so health can drive a health bar with no extra wiring.

- **Pros:** the sender doesn't know its listeners; new reactions need no changes to the sender.
- **Cons:** forgetting to unsubscribe causes leaks and errors. refactoring.guru warns that you shouldn't rely on notification order. unitydesignpatterns.com warns that static events keep stale subscribers.

**References:** [How to do MORE with the Observer Pattern](https://www.youtube.com/watch?v=Qa8QUru6hc0); [Delegates, Events, and Closures in Unity — Finally Explained](https://www.youtube.com/watch?v=za91AjX-V7M); [Observer (refactoring.guru)](https://refactoring.guru/design-patterns/observer); [Observer (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/observer)

### Event Bus: a shared notice board

**In the videos.** One [channel per event type](https://www.youtube.com/watch?v=4_DTAnigmaQ). A hero and the health and mana orbs in the UI communicate without a reference between them. All channels are cleared when play mode ends.

- **Pros:** maximum decoupling, including across scenes.
- **Cons (my note):** it becomes hard to answer "who reacts to this?". Use it for game-wide events and use plain events within one object.

**References:** [Learn to Build an Advanced Event Bus - Unity Architecture](https://www.youtube.com/watch?v=4_DTAnigmaQ); [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY)

### Mediator: the air-traffic controller

**Idea.** Planes don't talk to each other. They all talk to the tower.

**In the videos.** AI agents join a [chat room](https://www.youtube.com/watch?v=rRsfikzuobQ) and message one agent, or everyone who meets a condition such as being nearby. The second example tackles code that reaches through the hero to get at its stats. A [hero mediator](https://www.youtube.com/watch?v=rRsfikzuobQ&t=789s) gives the UI and leaderboard one place to ask.

- **Pros:** replaces a web of references with one hub; participants become reusable.
- **Cons:** mediators [tend to become god objects](https://www.youtube.com/watch?v=rRsfikzuobQ&t=852s). unitydesignpatterns.com suggests splitting them by responsibility, such as UI and combat.

The *Blackboard*, a shared board where AI agents read and write facts, is named as a relative and a stepping stone to behaviour trees. No video in this list builds one.

**References:** [Mediator Pattern - Reduce Chaotic Dependencies](https://www.youtube.com/watch?v=rRsfikzuobQ); [Mediator (refactoring.guru)](https://refactoring.guru/design-patterns/mediator); [Mediator (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/mediator)

### Facade: one simple button

**In the videos.** Three post-processing tools hidden behind calls such as [set up horror](https://www.youtube.com/watch?v=qXs6FHuFQ28) or cinematic. Weather and audio are suggested as further uses.

- **Pros:** callers stay simple; you can replace what's behind it.
- **Cons:** the author warns [not to use it to hide messy code](https://www.youtube.com/watch?v=qXs6FHuFQ28&t=733s). refactoring.guru adds that a facade can become a god object.

**References:** [How I Simplify Unity Development with the Façade Pattern](https://www.youtube.com/watch?v=qXs6FHuFQ28); [Facade (refactoring.guru)](https://refactoring.guru/design-patterns/facade); [Facade (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/facade)

### Visitor: let each part react in its own way

**Idea.** A visitor goes to each part of an object, and each part gives it the matching treatment.

**In the videos.** A [power-up](https://www.youtube.com/watch?v=Q2gQs6gIzCM) visits the hero's health and mana, and each responds differently. The author calls it the [hardest pattern to learn](https://www.youtube.com/watch?v=Q2gQs6gIzCM&t=308s). There are two variants. In one, the [logic lives in the visited component](https://www.youtube.com/watch?v=Q2gQs6gIzCM&t=358s), so its data needn't be public. The other uses [reflection](https://www.youtube.com/watch?v=Q2gQs6gIzCM&t=433s) to keep the interface tiny, at a performance cost.

- **Pros:** new kinds of power-up need no change to the components.
- **Cons:** hard to follow. refactoring.guru points out that adding a new *component* type means updating every visitor.
- **Skip it when** the set of visited things keeps growing, or an interface like "damageable" is enough.

**References:** [Visitor: How I Mastered the Toughest Programming Pattern](https://www.youtube.com/watch?v=Q2gQs6gIzCM); [Mediator Pattern - Reduce Chaotic Dependencies](https://www.youtube.com/watch?v=rRsfikzuobQ); [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU); [Visitor (refactoring.guru)](https://refactoring.guru/design-patterns/visitor)

---

## 5. State and history

### Finite state machine: one thing at a time

**The problem.** A character with flags for jumping, dashing and grounded soon reaches impossible combinations, such as dashing while attacking while dead.

**Idea.** The character is always in exactly one state. Each state holds its own behaviour, and separate rules say when to switch.

**In the videos.** A platformer hero with [locomotion, jump and dash](https://www.youtube.com/watch?v=NnH6ZK5jt7o&t=133s), where the switching rules are small replaceable conditions. There is a useful trap too. "From any state" rules can fight each other, so [two rules that both return to locomotion](https://www.youtube.com/watch?v=NnH6ZK5jt7o&t=1103s) had to be merged, or the hero could drop back to running in mid-jump.

- **Pros:** impossible combinations disappear; each state is small and readable.
- **Cons:** more classes. refactoring.guru calls it overkill for a few states that rarely change, and unitydesignpatterns.com says an enum is enough for two or three.

**References:** [Build a Better Finite State Machine in Unity](https://www.youtube.com/watch?v=NnH6ZK5jt7o); [Level Up Your Unity Code With Advanced Generics](https://www.youtube.com/watch?v=6sNJ57gnBvg); [Code Like a Pro: Refactoring to Patterns!](https://www.youtube.com/watch?v=OnlR4TczIPY); [State (refactoring.guru)](https://refactoring.guru/design-patterns/state); [State (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/state)

### Hierarchical state machine: states inside states

**The problem.** Idle, walk and run all need the same "am I still on the ground?" logic. A flat machine repeats it in each one.

**Idea.** Put shared logic in a parent (*grounded*) and specifics in children (*idle*, *move*). Moving between two states only exits and enters the levels that actually differ.

**In the videos.** A player with [grounded and airborne branches](https://www.youtube.com/watch?v=c-XoTg6Fba4), plus a sequencer that runs [activities during a transition](https://www.youtube.com/watch?v=c-XoTg6Fba4&t=1427s), one after another or in parallel. The example is [getting into a car in Grand Theft Auto](https://www.youtube.com/watch?v=c-XoTg6Fba4&t=1714s): camera, controls, radio and animation all change before you are "driving".

- **Pros:** no duplicated shared logic; complicated transitions get a proper home.
- **Cons:** advanced. The author aims it at experienced developers.
- **Skip it when** a flat machine has no duplicated logic.

**References:** [Build HIERARCHICAL State Machines FAST and EASY in Unity](https://www.youtube.com/watch?v=c-XoTg6Fba4); [Build a Better Finite State Machine in Unity](https://www.youtube.com/watch?v=NnH6ZK5jt7o)

### Memento: take a snapshot

**Idea.** An object can save and restore its own state without exposing its internals.

**In the videos.** Different [hotbar loadouts](https://www.youtube.com/watch?v=sDNLXnIJP6k&t=540s) that swap back instantly. Also suggested for [gear sets, puzzles, checkpoints and undo](https://www.youtube.com/watch?v=sDNLXnIJP6k&t=793s). For undo it is often easier than Command, because you return to an earlier state instead of writing a reverse for each action.

- **Pros:** simple undo; the object's internals stay private.
- **Cons:** memory grows with each snapshot. unitydesignpatterns.com suggests capping undo at 50 to 100 and copying reference types properly, or the "snapshot" changes along with the original.
- **Skip it when** state is huge and changes are tiny. Store the changes instead.

**References:** [Memento: Capture Game State Snapshots in Unity](https://www.youtube.com/watch?v=sDNLXnIJP6k); [Memento (refactoring.guru)](https://refactoring.guru/design-patterns/memento); [Memento (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/memento)

---

## 6. Gameplay systems

These are the closest thing in the list to ready-made recipes, because each combines several of the patterns above.

### Stats, buffs and debuffs

**The problem.** Base attack is 10. A potion doubles it for 5 seconds, a curse subtracts 10, a magic sword adds 1 until removed. If each effect edits the number directly, undoing them in the right order becomes a mess.

**Idea.** Never change the base value. Keep a list of modifiers and calculate the result whenever someone asks.

**In the videos.** Stats that ask a [central broker](https://www.youtube.com/watch?v=gYYfrtq6MrA) for their final value. Each active modifier gets a chance to adjust it. Timed ones [expire by themselves](https://www.youtube.com/watch?v=gYYfrtq6MrA&t=307s), and equipment stays until removed.

- **Pros:** buffs stack and vanish cleanly; pickups, equipment and environment effects share one system.
- **Cons:** the value is worked out on every read. *Dirty Flag* ([chapter 11](#11-patterns-the-videos-dont-teach)) solves that if it matters.
- **My note:** in this version modifiers apply in the order they were added, so "double, then minus 10" and "minus 10, then double" give different results depending on which pickup you touched first. Decide on a fixed order, such as flat bonuses before multipliers. The [ordered chain](https://www.youtube.com/watch?v=DbOKwASHGVA&t=918s) in another video is one answer.

**References:** [EASY Stats and Modifiers in Unity - Broker Chain Pattern](https://www.youtube.com/watch?v=gYYfrtq6MrA); [Level Up Your Unity Skills – Master Type-Safe, Reusable Game Logic Chains](https://www.youtube.com/watch?v=DbOKwASHGVA); [Chain of Responsibility (refactoring.guru)](https://refactoring.guru/design-patterns/chain-of-responsibility); [Dirty Flag (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/dirtyflag)

### Abilities and effects as data

**The problem.** "One more condition, one more parameter, one more edge case." The author describes a project that reached [40,000 lines](https://www.youtube.com/watch?v=6qd22ulEds4) this way and then lost its original developer.

**Idea.** An ability is a list of small effects: damage, knockback, burn. The code runs the list and doesn't care what is in it.

**In the videos.** One video builds a [fireball from damage plus knockback](https://www.youtube.com/watch?v=6qd22ulEds4&t=62s) with cast time, animation and visuals as data. Another handles [effects that last](https://www.youtube.com/watch?v=L0cXb-ettK4&t=67s), like poison. Its key decision is that the [target owns its active effects](https://www.youtube.com/watch?v=L0cXb-ettK4&t=450s), so when an enemy dies everything on it is cancelled properly. Effects target [anything damageable](https://www.youtube.com/watch?v=L0cXb-ettK4&t=232s), so a barrel can burn too.

- **Pros:** designers build abilities without code; adding an effect type rarely breaks existing ones.
- **Cons:** editor tooling is needed to make it pleasant ([chapter 12](#12-scriptableobjects-and-the-inspector)). Debugging moves from code into data.
- **My note:** in the long-running version, the damage-over-time effect stores its own timer and target. Casting the same ability on a second enemy while the first still burns would overwrite them. Create a fresh effect for each cast.

**References:** [Using Data to Drive Gameplay Systems in Unity](https://www.youtube.com/watch?v=6qd22ulEds4); [Using C# Generic Interfaces for Flexible, Long Running Effects](https://www.youtube.com/watch?v=L0cXb-ettK4); [D in SOLID - I wish I learned the LAST letter FIRST](https://www.youtube.com/watch?v=JSqE4C7ZZos)

### Quests and message handling: Chain of Responsibility

**Idea.** Pass a request along a line of small handlers. Each deals with it, changes it, or passes it on.

**In the videos.** There are two styles side by side. For [quests](https://www.youtube.com/watch?v=5BxHZOKTxt0), the start, complete and fail handlers each check whether the message is theirs, and the first match stops the chain. For [debugging](https://www.youtube.com/watch?v=5BxHZOKTxt0&t=435s), every handler does its part (check, log, write to file) and passes the message on. The author's motivation was a long series of conditions that sometimes needed [a different order](https://www.youtube.com/watch?v=5BxHZOKTxt0).

- **Pros:** steps can be reordered, added or removed separately.
- **Cons:** a request can reach the end [without anyone handling it](https://www.youtube.com/watch?v=5BxHZOKTxt0&t=367s), so decide what should happen then.

**References:** [Clean and Extensible: Chain of Responsibility in Unity Projects](https://www.youtube.com/watch?v=5BxHZOKTxt0); [Chain of Responsibility (refactoring.guru)](https://refactoring.guru/design-patterns/chain-of-responsibility)

### Loot

**Structure.** One video turns a class with [a separate method for every drop scenario](https://www.youtube.com/watch?v=HqUTF6lIp-E) into three swappable parts: the *bag* (what can drop), the *rule* (whether it drops, by chance or environment) and the *dropper* (who drops it). The type system can then insist that a chest only uses chest rules, for example ones that know whether it is locked.

**Rolling.** The simple approach, a ladder of hard-coded percentages, breaks whenever [one rarity changes](https://www.youtube.com/watch?v=uZEFhS1VAlE). With weights, each item just says how common it is relative to the others, and totals needn't reach 100. There are two ways to pick:

| Method | Plain description | Best for |
| --- | --- | --- |
| [Prefix sum](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=122s) | Lay the weights end to end on a line, throw a dart, look up where it landed | Most games; easy to understand |
| [Alias](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=267s) | Pre-cut everything into equal boxes, pick a box, flip a coin | Large tables rolled very often that rarely change |

The odds are identical. In the five-item demo the "faster" alias method was actually [slower](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=669s), a good reminder to measure before choosing the clever option. Weights can also come from a [curve](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=548s) that designers draw. Pity timers are mentioned as a related topic covered in a video outside this list.

**References:** [Generics vs. Inheritance: When to Use Each in Game Development](https://www.youtube.com/watch?v=HqUTF6lIp-E); [Two Ways to Roll Weighted Loot](https://www.youtube.com/watch?v=uZEFhS1VAlE)

---

## 7. Getting hold of shared systems

**The problem.** The hero needs the ability system. Where does it come from?

One video walks through [each answer in turn](https://www.youtube.com/watch?v=JSqE4C7ZZos&t=120s), and stresses that they are all valid and differ mainly in complexity:

| Step | How the hero gets it | Good | Bad |
| --- | --- | --- | --- |
| 1 | Creates it directly | Simplest | Locked to one class |
| 2 | Same, but refers to an interface | Can be swapped | Still creates it itself |
| 3 | Dragged in through the editor | Visible, no code | Repeated for every object and scene |
| 4 | Asks a factory | Change it in one place | One factory per system |
| 5 | Asks a service locator | One place for all systems | Everything depends on the locator |
| 6 | Is given it (dependency injection) | Class knows nothing about where it came from | More machinery |

Behind this is **dependency inversion**, the D in SOLID: important code should depend on a description of what it needs, not on a specific class.

### Singleton

**In the videos.** A tidy reusable version, a [persistent](https://www.youtube.com/watch?v=LFOXge7Ak3E&t=184s) one that survives scene changes, and a "[regulator](https://www.youtube.com/watch?v=LFOXge7Ak3E&t=245s)" where the newest copy replaces older ones.

- **Pros:** trivial access; suits things that really are unique.
- **Cons:** hidden dependencies and awkward tests. refactoring.guru says it can mask bad design. unitydesignpatterns.com reserves it for truly global systems. A later video [replaces a score singleton](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=61s) for exactly this reason.

**References:** [Better Singletons in Unity C#](https://www.youtube.com/watch?v=LFOXge7Ak3E); [Improve your Game Architecture with Scriptable Objects](https://www.youtube.com/watch?v=bO8WOHCxPq8); [Singleton (refactoring.guru)](https://refactoring.guru/design-patterns/singleton); [Singleton (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/singleton)

### Registry

**Idea.** Things sign in when they appear and sign out when they go, so anyone can ask "which enemies exist?" without searching the scene.

**In the videos.** Enemies register themselves and the player asks for a target, [supplying the selection rule](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=852s) such as closest. The registry owns the data and the caller owns the decision.

- **Pros:** fast, simple, always current.
- **Cons:** forgetting to sign out leaves ghosts. It is global state, so clear it between runs.

**References:** [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U)

### Service Locator and Dependency Injection

unitydesignpatterns.com recommends starting DI by hand, with one start-up script that connects everything, and adding a framework later if needed. It lists hidden dependencies as the main drawback of service locators, and suggests DI is unnecessary for tiny prototypes. The Unity framework from the videos is in [chapter 17](#17-project-structure-and-dependency-injection).

**References:** [D in SOLID - I wish I learned the LAST letter FIRST](https://www.youtube.com/watch?v=JSqE4C7ZZos); [Finally, a Unity Dependency Injection Framework That Just Works](https://www.youtube.com/watch?v=6bJmEnpxVoI); [Mediator Pattern - Reduce Chaotic Dependencies](https://www.youtube.com/watch?v=rRsfikzuobQ); [Service Locator (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/servicelocator); [Dependency Injection (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/dependencyinjection)

---

## 8. Structuring code

### Composition, inheritance or generics?

| Question | Choose |
| --- | --- |
| Is it truly a kind of that thing? | Inheritance |
| Does it merely have that thing? | Composition |
| Same behaviour, different types? | Generics (one inventory for potions, weapons, armour) |
| Same action, different behaviour? | Inheritance (every enemy attacks in its own way) |
| *Only* the behaviour changes? | Strategy |

**In the videos.** A car [is a vehicle but has a colour](https://www.youtube.com/watch?v=mAfpfUYhpAs&t=60s), so "black car" should never be a class. Applied to a game, a tree of stone, iron and special [resource nodes](https://www.youtube.com/watch?v=mAfpfUYhpAs&t=183s) collapses into one class with a resource setting. The author adds that there are no absolutes and most systems use both. The [generics rule of thumb](https://www.youtube.com/watch?v=HqUTF6lIp-E&t=794s) comes from the loot refactor.

**References:** [SIMPLE Tip For Better Unity Game Architecture](https://www.youtube.com/watch?v=mAfpfUYhpAs); [Generics vs. Inheritance: When to Use Each in Game Development](https://www.youtube.com/watch?v=HqUTF6lIp-E)

### Five small habits

One video collects the habits with the best return for [newer developers](https://www.youtube.com/watch?v=68SJ9m1sq0U):

1. Start with interfaces, so the weapon hits "something damageable" and not "an enemy".
2. Keep logic out of engine classes, so it can be tested alone.
3. Keep numbers in data: "[code decides what happens, data decides the values](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=547s)".
4. React to events, so AI or a test can press the same buttons as the player.
5. Use a registry when many things need to be found.

**References:** [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U); [D in SOLID - I wish I learned the LAST letter FIRST](https://www.youtube.com/watch?v=JSqE4C7ZZos)

### MVC and MVP

**Idea.** Split a feature into *model* (the data and its rules), *view* (what the player sees) and *controller* or *presenter* (the go-between that makes decisions).

**In the videos.** An [MMO hotbar](https://www.youtube.com/watch?v=v2c589RaiwY&t=231s) and a [coin counter](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=395s). The author's real point is [separation of concerns](https://www.youtube.com/watch?v=v2c589RaiwY). The names and exact wiring matter less than keeping the three jobs apart. The author also separates quality from over-engineering, which is building for [situations that may never occur](https://www.youtube.com/watch?v=v2c589RaiwY&t=182s).

- **Pros:** the UI can be redesigned without touching rules; the logic can be tested without running the game.
- **Cons:** more files per feature. unitydesignpatterns.com says not to bother for a single-button prototype.
- **My note:** the video says the main difference in MVP is that the [view reads the model directly](https://www.youtube.com/watch?v=v2c589RaiwY&t=120s). The usual definition is the reverse: in MVP the view is passive and the presenter feeds it, which is also how unitydesignpatterns.com describes it. A skill should use the usual definition.

**References:** [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY); [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU); [MVP (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/mvp)

### Refactoring: spotting where a pattern belongs

Two videos start from ordinary code and improve it. The method matters more than the result: find the smell, then pick the pattern.

| What you notice | What it suggests | Seen in |
| --- | --- | --- |
| The same numbers copied onto every enemy | Flyweight / shared config | [22 at 1:16](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=76s) |
| Creating and positioning mixed together | Factory | [22 at 4:00](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=240s) |
| Only one way to place, target or attack | Strategy | [22 at 6:10](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=370s) |
| An action chosen by a text name and `if/else` | Command | [22 at 9:05](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=545s) |
| Too many constructor parameters | Builder | [1 at 0:00](https://www.youtube.com/watch?v=Wud_ooJKdzU) |
| Logging mixed into gameplay | Decorator | [22 at 13:05](https://www.youtube.com/watch?v=2l3vLLmrX7Q&t=785s) |
| Near-identical classes | Remove the repetition first; patterns often follow | [23 at 2:01](https://www.youtube.com/watch?v=OnlR4TczIPY&t=121s) |
| Adding one weapon means editing many files | Count the touch points, then a base class, config and factory | [23 at 1:01](https://www.youtube.com/watch?v=OnlR4TczIPY&t=61s) |

- **Pros:** you only pay for patterns where there is real pain.
- **Cons (my note):** the enemy spawner ends up with six patterns. That suits a teaching video and would be a lot for a small spawner.

refactoring.guru groups smells into five families: bloaters, object-orientation abusers, change preventers, dispensables and couplers. That grouping would make a good checklist.

**References:** [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q); [Code Like a Pro: Refactoring to Patterns!](https://www.youtube.com/watch?v=OnlR4TczIPY); [When, Why, and How to use Builder and Fluent Builder Programming Patterns](https://www.youtube.com/watch?v=Wud_ooJKdzU); [Code smells (refactoring.guru)](https://refactoring.guru/refactoring/smells)

---

## 9. Unit testing

**The problem.** Game developers often skip tests because games feel untestable. Usually the *engine* parts are hard to test and the rules aren't.

**In the videos.** The [author's priority list](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=426s): test the central logic first, since logic mistakes are by far the most common, then missing references, then off-by-one errors. Key ideas:

- **[Stand-ins](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=565s).** A *mock* returns whatever you tell it to. A *spy* records how it was called. With both you can check "collecting one coin updates the display once, with the value 1" without any UI.
- **[Given, when, then](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=918s).** Set up, act, check.
- **[Parameterised tests](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=794s).** One test, many number combinations.
- **[Test one thing](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=1042s).** Using the real player and the real coin is an end-to-end test. A fake visitor isolates the part you care about.

- **Pros:** confidence to change things. Interfaces and separated logic make tests [almost effortless](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=426s).
- **Cons:** needs the structure from [chapter 8](#8-structuring-code) first.
- **Already in your skills:** `testing-csharp` covers fakes, mocks, NSubstitute and the edit/play mode split.
- **Suggested first step:** write [one test for one core piece of logic](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=426s).

**References:** [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU); [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U); [DevOps for Game Devs: New Unity CLI + GitHub Actions](https://www.youtube.com/watch?v=4FbE0G8kcxk)

---

## 10. C# features worth knowing

These apply to any C# project, including Godot or MonoGame, and are not about game design. Your `clean-code-csharp` skill already covers closures, boxing and records, and both it and `testing-csharp` mention BenchmarkDotNet. Variance, CRTP and expression trees are not covered.

| Topic | In plain words | Why a game developer cares | Watch out for | Reference |
| --- | --- | --- | --- | --- |
| Delegates and events | A variable that holds "what to call" | The base of every event system; lets the enemy announce a hit without knowing the player | Small inline functions that use outside variables (*closures*) [create garbage](https://www.youtube.com/watch?v=za91AjX-V7M&t=583s) | [Delegates, Events, and Closures in Unity — Finally Explained](https://www.youtube.com/watch?v=za91AjX-V7M) |
| Variance | Whether a "factory of bosses" counts as a "factory of enemies" | Lets a spawner accept [either factory](https://www.youtube.com/watch?v=aX4S2Erj6qM&t=426s) safely | Only works when values flow in one direction | [Advanced C# Generics for Unity Developers: Variance Demystified](https://www.youtube.com/watch?v=aX4S2Erj6qM) |
| CRTP | A base class that knows its own subclass | Catches state machine wiring mistakes when compiling | Harder to read; an ordinary state machine is usually enough (my view) | [Level Up Your Unity Code With Advanced Generics](https://www.youtube.com/watch?v=6sNJ57gnBvg) |
| Records | Small data types with copying and comparison built in | Good for [event messages and settings](https://www.youtube.com/watch?v=hXYRd-lLzIw&t=318s) that shouldn't change | Needs [setup in Unity](https://www.youtube.com/watch?v=hXYRd-lLzIw&t=217s), repeated for each assembly | [Unlocking C# 10 in Unity: How to Use Records and Record Structs](https://www.youtube.com/watch?v=hXYRd-lLzIw) |
| Expression trees | Building small functions while the game runs | [Damage formulas or behaviour from data](https://www.youtube.com/watch?v=J0yr9bvTj2w&t=380s) | [Problems on iOS and WebGL](https://www.youtube.com/watch?v=J0yr9bvTj2w&t=855s); advanced | [Expression Trees in Unity: The SECRET to Flexible Game Logic](https://www.youtube.com/watch?v=J0yr9bvTj2w) |
| Benchmarking | Measuring speed and memory properly | Shows [hidden costs](https://www.youtube.com/watch?v=yIRBO7xQ43o&t=136s) such as an interface quietly copying a value to the heap | Can't measure Unity types; run it in release mode | [Is Your C# Code Fast? Benchmarking to Find Hidden Costs](https://www.youtube.com/watch?v=yIRBO7xQ43o) |

**My notes**

- The benchmarks ran on modern .NET, not on Unity's own runtimes. Trust the *kinds* of cost they reveal and not the exact numbers.
- The records video presents its event message as free of garbage, but passes it through an interface. That copies it to the heap, which is exactly the hidden cost the benchmarking video demonstrates.

---

## 11. Patterns the videos don't teach

These come from the two websites. They are short because the videos offer no worked example.

| Pattern | In plain words | Game use | Main caution | Source |
| --- | --- | --- | --- | --- |
| Adapter | A plug converter | Hide ad, analytics or store SDKs behind your own interface, and use fakes in tests | Sometimes changing the original is simpler | [Adapter (refactoring.guru)](https://refactoring.guru/design-patterns/adapter); [Adapter (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/adapter) |
| Composite | Treat one and many the same way | Damage an enemy or a whole squad; menus; behaviour trees | Never let a group contain itself | [Composite (refactoring.guru)](https://refactoring.guru/design-patterns/composite); [Composite (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/composite) |
| Proxy | A stand-in for the real thing | Placeholder while assets load; remote players in multiplayer | Can delay the response | [Proxy (refactoring.guru)](https://refactoring.guru/design-patterns/proxy); [Proxy (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/proxy) |
| Prototype | Copy a configured original | Unity's `Instantiate` already does this | Clone shared data before changing it at runtime | [Prototype (refactoring.guru)](https://refactoring.guru/design-patterns/prototype); [Prototype (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/prototype) |
| Bridge | Split two things that vary separately | Weapon type and element as two parts, not every combination (my example) | Can overcomplicate a class that is already cohesive | [Bridge (refactoring.guru)](https://refactoring.guru/design-patterns/bridge) |
| Iterator | Walk through a collection without knowing its shape | C# has this built in | Overkill for simple lists | [Iterator (refactoring.guru)](https://refactoring.guru/design-patterns/iterator) |
| Dirty Flag | Recalculate only when something changed | Player power from gear and buffs | Forgetting to mark a change gives stale values | [Dirty Flag (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/dirtyflag) |
| Spatial Partition | Divide the world into cells | "Who is near me?" with many units | Try the engine's physics queries first | [Spatial Partition (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/spatialpartition) |

Adapter, Dirty Flag and Spatial Partition are already in your existing C# patterns skill.

---

# Part 2: Unity-specific

## 12. ScriptableObjects and the inspector

### ScriptableObjects as data

**Idea.** A ScriptableObject is a data file that lives in the project and not in a scene. It is Unity's natural home for the "data decides the values" habit.

**Where the videos use it.** Almost everywhere: [weapon factories](https://www.youtube.com/watch?v=Z1CDJASi4SQ&t=183s), [spells](https://www.youtube.com/watch?v=QrxiD2dfdG4&t=80s), [projectile settings](https://www.youtube.com/watch?v=qHn4sschAro), [resource types](https://www.youtube.com/watch?v=mAfpfUYhpAs&t=245s), [themed enemy sets](https://www.youtube.com/watch?v=s1Pa48sxjck&t=340s) and [abilities](https://www.youtube.com/watch?v=6qd22ulEds4&t=62s).

- **Pros:** designers make variations without code; many objects share one asset.
- **Cons:** changing an asset while playing changes the shared original. unitydesignpatterns.com advises cloning it first.

**References:** [When to use Factory and Abstract Factory Programming Patterns](https://www.youtube.com/watch?v=Z1CDJASi4SQ); [Clean Code using the Strategy Pattern](https://www.youtube.com/watch?v=QrxiD2dfdG4); [Your Factory Pattern Might Be Wrong and You Don't Even Know It](https://www.youtube.com/watch?v=s1Pa48sxjck); [Using Data to Drive Gameplay Systems in Unity](https://www.youtube.com/watch?v=6qd22ulEds4); [Prototype (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/prototype)

### ScriptableObjects as architecture (SOAP)

**The problem.** A score singleton that the UI, pickups and player all refer to directly.

**Idea.** Put the score itself in an asset. Pickups change the asset, the UI watches it, and neither knows about the other. Events can be assets too. The approach comes from a [2017 Unite talk by Ryan Hipple](https://www.youtube.com/watch?v=bO8WOHCxPq8).

- **Pros:** very little coupling; systems can be connected and tested in the inspector.
- **Cons:** values [must be reset](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=427s) when play starts, and there is a lot of boilerplate. My note: with many assets, "who changes this value?" becomes hard to answer.
- **My note:** the second part of the video recommends a paid asset for this. The author says its creator is a [member of their community](https://www.youtube.com/watch?v=bO8WOHCxPq8&t=853s), so treat it as a friendly recommendation.

**References:** [Improve your Game Architecture with Scriptable Objects](https://www.youtube.com/watch?v=bO8WOHCxPq8); [How to do MORE with the Observer Pattern](https://www.youtube.com/watch?v=Qa8QUru6hc0)

### Making the inspector cooperate

Unity's inspector doesn't handle some things that these patterns rely on:

| Need | Option from the videos | Trade-off |
| --- | --- | --- |
| A list of different effect types on one ability | [Custom drawer](https://www.youtube.com/watch?v=6qd22ulEds4&t=450s), or Odin | The drawer is modest work, done once |
| Drag in "anything damageable" (an interface) | [A small reference wrapper](https://www.youtube.com/watch?v=xcGPr04Mgm4) with its own drawer | Some editor code to maintain |
| Buttons, groups, tabs, read-only fields | [Alchemy](https://www.youtube.com/watch?v=L0nBN6ME7VQ): free, open source, 30+ attributes | Plainer than Odin; needed patching for Unity 6.5 |
| Dictionaries, sets, optional values | [Alchemy's serialisation](https://www.youtube.com/watch?v=L0nBN6ME7VQ&t=456s) or Odin's free serialiser | The author isn't sure how battle-tested Alchemy's is and suggests Odin for complicated nested data |

- **Why it matters:** data-driven design only pays off if designers can edit the data comfortably.
- **My note:** Alchemy and Unity 6.5 details date quickly. A skill should state the need and list tools as options.

**References:** [How to Serialize Interfaces in Unity (Drag and Drop Support)](https://www.youtube.com/watch?v=xcGPr04Mgm4); [Using Data to Drive Gameplay Systems in Unity](https://www.youtube.com/watch?v=6qd22ulEds4); [Unity Devs Are Sleeping on This Free Alternative to Odin](https://www.youtube.com/watch?v=L0nBN6ME7VQ)

---

## 13. The game loop and object lifetime

### Hooking into Unity's player loop

**Idea.** Unity runs a fixed list of steps every frame, and you can insert your own. Plain C# systems can then update without a GameObject.

**In the videos.** A [timer manager](https://www.youtube.com/watch?v=ilvmOQtl57c) that ticks every timer in the game. Timers start, register themselves and disappear when finished. The author reuses these timers for cast times and poison in other videos.

- **Pros:** no helper objects in scenes, one update for everything.
- **Cons:** thinly documented by Unity. The main trap is that if you don't remove your step when play mode ends, it is [added twice and timers run at double speed](https://www.youtube.com/watch?v=ilvmOQtl57c&t=551s).
- **Skip it when** one MonoBehaviour that ticks everything would do.

**References:** [The Unity HACK that the PROS know](https://www.youtube.com/watch?v=ilvmOQtl57c); [Using C# Generic Interfaces for Flexible, Long Running Effects](https://www.youtube.com/watch?v=L0cXb-ettK4)

### Leftovers between play sessions

A theme that recurs in several videos: with fast play-mode settings, Unity [doesn't guarantee that static data is cleared](https://www.youtube.com/watch?v=ilvmOQtl57c&t=734s). Event buses, registries, timers and shared assets all need a reset. This is cheap to put in a skill as a checklist item, and it is a bug that wastes hours.

**References:** [Learn to Build an Advanced Event Bus - Unity Architecture](https://www.youtube.com/watch?v=4_DTAnigmaQ); [Improve your Game Architecture with Scriptable Objects](https://www.youtube.com/watch?v=bO8WOHCxPq8); [The Unity HACK that the PROS know](https://www.youtube.com/watch?v=ilvmOQtl57c)

### Destroyed objects that aren't quite null

**In the videos.** Unity overrides how "is this null?" works for its own objects, but C#'s [shortcut null operators](https://www.youtube.com/watch?v=Q2gQs6gIzCM&t=552s) ignore that override. A destroyed component can therefore look alive. Helper methods such as "get or add" and "or null" avoid the trap.

**My note:** the video suggests this happens because destruction is delayed. The mismatch actually lasts for good. The C# object remains after Unity has destroyed its own side, so the shortcut operators are never safe with Unity objects. Your `clean-code-csharp` skill already says this, and also warns about static data between sessions.

**References:** [Visitor: How I Mastered the Toughest Programming Pattern](https://www.youtube.com/watch?v=Q2gQs6gIzCM); [Easy and Powerful Extension Methods - Unity C#](https://www.youtube.com/watch?v=Nk49EUf7yyU)

---

## 14. Async and reactive code

### Waiting for things: coroutines, Awaitable and UniTask

| | Coroutine | Unity Awaitable | UniTask |
| --- | --- | --- | --- |
| Comes with Unity | Yes | Yes, from 2023 | No, free library |
| Can return a result | Not directly | Yes | Yes |
| Can catch errors around a wait | No | Yes | Yes |
| Stops with its object | Yes, automatically | Pass a cancellation token | Pass a cancellation token |
| Garbage | Some, especially repeated wait objects | Little (reused objects) | Close to none |
| Extras | None | A few | Wait for all or any, streams, tracking window |

**Lessons from the videos**

- Asynchronous work is [cancelled, not stopped](https://www.youtube.com/watch?v=OlNJ2GkaPTE&t=549s). Pass the token all the way through.
- "Wait for any" [doesn't cancel the others](https://www.youtube.com/watch?v=OlNJ2GkaPTE&t=1219s). You have to do that yourself.
- Never [await the same UniTask or Awaitable twice](https://www.youtube.com/watch?v=OlNJ2GkaPTE&t=1409s).
- UniTask and coroutines [can be mixed](https://www.youtube.com/watch?v=OlNJ2GkaPTE&t=1037s) by converting one into the other. Coroutines are still fine for simple sequences (my view).
- Later videos add helpers for Awaitable: [run heavy work on a background thread and return safely](https://www.youtube.com/watch?v=Ix_dchQ2XAQ&t=305s), or wait a number of frames.

**My note:** one helper [polls a condition from a background task](https://www.youtube.com/watch?v=AQueZlN4CRs&t=300s). Most Unity calls only work on the main thread, so don't use that version for conditions that touch game objects.

**References:** [UniTask: How It Replaces Coroutines, Tasks and Awaitable](https://www.youtube.com/watch?v=OlNJ2GkaPTE); [10 More Extension Methods Every Unity Developer Needs](https://www.youtube.com/watch?v=Ix_dchQ2XAQ); [Unity Extension Methods You’ll Wish You Knew Sooner](https://www.youtube.com/watch?v=AQueZlN4CRs)

### Reactive programming with R3

**Idea.** Treat events as a stream you can filter, combine and time.

**In the videos.** Double-click detection goes from [about 50 lines](https://www.youtube.com/watch?v=xaP-EPP7n2Q&t=60s) of flags and coroutines to a short description. Health becomes a value that [automatically drives an "is dead" flag](https://www.youtube.com/watch?v=xaP-EPP7n2Q&t=680s), which in turn disables a button. Collisions become a stream [filtered down to rewards](https://www.youtube.com/watch?v=xaP-EPP7n2Q&t=865s).

- **Pros:** excellent for anything involving timing or combinations.
- **Cons:** its own vocabulary, hundreds of operators, an external dependency, and subscriptions that [must be disposed of](https://www.youtube.com/watch?v=xaP-EPP7n2Q&t=762s).
- **Skip it when** ordinary events do the job. The author says that without operators it is not really different from Observer.

**References:** [R3: Observer Pattern on Steroids](https://www.youtube.com/watch?v=xaP-EPP7n2Q); [How to do MORE with the Observer Pattern](https://www.youtube.com/watch?v=Qa8QUru6hc0)

---

## 15. User interface

### Data binding in UI Toolkit

**Idea.** Connect a label or slider to a value once and let Unity keep them in step.

**In the videos.** A [boss-selection carousel](https://www.youtube.com/watch?v=Fy88eYKGed0) where health and other details follow the selected character, and a slider edits them. The preferred approach is hybrid: [set up the connections visually](https://www.youtube.com/watch?v=Fy88eYKGed0&t=605s) and only swap the data source in code.

- **Pros:** much less "update the label" code.
- **Cons:** by default it [refreshes every frame](https://www.youtube.com/watch?v=Fy88eYKGed0&t=730s) and creates garbage for simple numbers. Two interfaces that report real changes cut that down.

**References:** [Advanced UI Toolkit: Run Time Binding for Character Selection](https://www.youtube.com/watch?v=Fy88eYKGed0); [Discover the HIDDEN POWER of Unity Property Bags and Visitors](https://www.youtube.com/watch?v=G4CWxkdxDp4)

### Property bags: what's underneath

**Idea.** A way to walk through an object's fields without knowing its type in advance. UI Toolkit binding uses it, and so does the [Behavior package's save format](https://www.youtube.com/watch?v=G4CWxkdxDp4&t=790s).

- **Pros:** useful for custom save systems, inspectors and debug views; can avoid runtime reflection by generating code.
- **Cons:** advanced plumbing. Most projects only meet it through UI Toolkit.

**References:** [Discover the HIDDEN POWER of Unity Property Bags and Visitors](https://www.youtube.com/watch?v=G4CWxkdxDp4)

### Observable collections

**Idea.** A list that announces when something is added, removed or changed, paired with a *view* that turns each entry into something visible.

**In the video.** A data list with a [synchronised view that creates and removes the matching GameObjects](https://www.youtube.com/watch?v=4mcxY6rYosE&t=297s), later improved with [pooling](https://www.youtube.com/watch?v=4mcxY6rYosE&t=546s). It also supports filtering and sorting. The author describes it as a simple way to get a view-model layer.

- **Pros:** inventories, party lists and quest logs stay in step without manual refreshing; fits MVC/MVP well.
- **Cons:** external library; easy to overuse for lists that never change. The hotbar video [builds a tiny version by hand](https://www.youtube.com/watch?v=v2c589RaiwY&t=303s), which may be all you need.

**References:** [5 Unity Tools I’ve Added to Reduce Friction in Development](https://www.youtube.com/watch?v=4mcxY6rYosE); [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY)

---

## 16. Performance

The repeated message is that garbage causes stutter, so avoid creating it during play, and measure before optimising.

| Tool | In plain words | Worth it when | Cost or caution | Reference |
| --- | --- | --- | --- | --- |
| Object pooling | Reuse instead of destroy | Bullets, effects, damage numbers | Must reset state | [Flyweight Factory with Unity Object Pooling](https://www.youtube.com/watch?v=qHn4sschAro) |
| CullingGroup | Unity tells you when things come into view or change distance | [Fading objects or switching their scripts on and off](https://www.youtube.com/watch?v=eYM3Wv3R6uA) as they enter and leave view | Some setup; you manage the list | [Unity Tricks They Don’t Tell You: CullingGroup API for Smarter Objects](https://www.youtube.com/watch?v=eYM3Wv3R6uA) |
| ZLinq | Search and filter lists with near-zero garbage | LINQ-style code that runs often; [searching object hierarchies](https://www.youtube.com/watch?v=gX5nD2LeAvQ&t=356s) | External library; [turning results into an array still creates garbage](https://www.youtube.com/watch?v=gX5nD2LeAvQ&t=244s) | [ZLinq Revolutionizes Unity Game Development With ZERO ALLOCATIONS](https://www.youtube.com/watch?v=gX5nD2LeAvQ) |
| Memory arena | Grab one block of memory, use it, wipe it in one go | [Deep trees such as crafting recipes](https://www.youtube.com/watch?v=qIJxPAJ3R-I) calculated often | Unsafe code. The author says [not every project needs it](https://www.youtube.com/watch?v=qIJxPAJ3R-I&t=794s). Unity's native containers cover flat lists | [Memory Arenas in Unity: Heap Allocation Without the GC](https://www.youtube.com/watch?v=qIJxPAJ3R-I) |
| Marshaling | Passing data between C# and C++ | Using or writing native plugins | [Whoever allocates must free](https://www.youtube.com/watch?v=HXmQKtK7u4g&t=402s). Simplest rule: C# owns the memory and native code fills it | [Marshaling Demystified: C# and C++ Working Together](https://www.youtube.com/watch?v=HXmQKtK7u4g) |

**References:** [Flyweight Factory with Unity Object Pooling](https://www.youtube.com/watch?v=qHn4sschAro); [Unity Tricks They Don’t Tell You: CullingGroup API for Smarter Objects](https://www.youtube.com/watch?v=eYM3Wv3R6uA); [ZLinq Revolutionizes Unity Game Development With ZERO ALLOCATIONS](https://www.youtube.com/watch?v=gX5nD2LeAvQ); [Memory Arenas in Unity: Heap Allocation Without the GC](https://www.youtube.com/watch?v=qIJxPAJ3R-I); [Marshaling Demystified: C# and C++ Working Together](https://www.youtube.com/watch?v=HXmQKtK7u4g); [Is Your C# Code Fast? Benchmarking to Find Hidden Costs](https://www.youtube.com/watch?v=yIRBO7xQ43o); [Object Pooling (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/objectpooling)

---

## 17. Project structure and dependency injection

### Assembly definitions

**Idea.** Split the project into compiled modules with declared dependencies. By default Unity puts almost all game code into [one big unit](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=45s), where everything can use everything else. An assembly definition is a small file that turns a folder into its own module.

**Why it matters.** Faster compiling is the known benefit. The video argues that the [architecture benefit](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=102s) is bigger: a dependency you didn't declare becomes a compile error.

**How to split, according to the video**

- Group code by [responsibility and by how often it changes](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=127s), not by type. "Managers" and "Utilities" are poor modules.
- [Dependencies point towards stable code](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=147s). A starting point is core at the bottom, gameplay and UI above it, and editor tools and tests kept separate.
- [Don't copy the folder tree](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=202s). Folders help people find things, while modules limit who may use what.
- [Avoid dozens of tiny modules](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=216s). If two systems always change together, keep them in one.
- If two modules need each other, the compiler refuses. That is [useful feedback](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=242s) that the split is wrong.
- [Add one module at a time](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=268s) instead of designing the perfect structure up front.

**Surprises to know about**

| Surprise | What to do |
| --- | --- |
| Scripts in an `Editor` folder [join the module of the parent folder](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=401s), so editor code can end up in the game | Give editor folders their own module, marked editor-only |
| A module's dependencies are [not passed on](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=496s). If UI uses core, and core uses a library, UI can't use that library | Declare each dependency you use. This keeps hidden coupling visible |
| A module needs scripts that live [in another folder](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=363s) | Add an assembly definition *reference* there instead of moving files |
| You don't know which module a script is in | [Select the script](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=450s) and read the inspector |
| Renaming a module can break references to it | [Refer to modules by GUID](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=583s), which survives renaming |
| Modules can't use code that is [still in Unity's default unit](https://docs.unity.com/en-us/engine/6000.3/manual/programming-environment/script-compilation/assembly-definition-files/assembly-definitions-referencing) (from Unity's manual, not the video) | When splitting an existing project, start with the code that depends on nothing else |

- **Pros:** the compiler enforces your architecture; small changes [recompile less](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=469s); [test modules](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=609s) stay out of the finished game.
- **Cons:** more files to maintain; too many modules cause friction.
- **Skip it when** the project is a throwaway. A prototype that should grow needs one boundary from day one: game rules on one side, Unity on the other.
- **My note, a stronger option:** the *No Engine References* setting, which the video doesn't mention, stops a module from using Unity at all. I tested it in Unity 6.3: a rules module that called `UnityEngine.Debug` failed to compile, and a plain C# one passed. It also blocks Unity types such as `Vector3`.
- **My note, a correction:** the video says *Override References* lists [every dependency](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=562s). According to [Unity's manual](https://docs.unity.com/en-us/engine/6000.3/manual/programming-environment/script-compilation/assembly-definition-files/class-assembly-definition-importer), it only controls precompiled libraries.
- **My note, a caution:** the video's core module depends on a [tweening library and the input system](https://www.youtube.com/watch?v=OqKEaiQrDHY&t=321s). That suits a shared toolbox. A game rules module should depend on neither.
- **Already in your skills:** `clean-code-csharp` has an assembly layout that keeps game rules free of Unity. It doesn't cover the surprises above.

**References:** [Unity Assembly Definitions Explained (Architecture, Not Just Compile Times)](https://www.youtube.com/watch?v=OqKEaiQrDHY); [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU)

### A DI framework: Reflex

**Idea.** You register systems in one place, mark what each class needs, and the framework connects them.

**In the video.** [Project-wide and per-scene containers](https://www.youtube.com/watch?v=6bJmEnpxVoI&t=182s), with a choice between one shared instance, a new one each time, or [one per scope](https://www.youtube.com/watch?v=6bJmEnpxVoI&t=560s).

- **Pros:** clean classes, easy swapping and testing; light setup.
- **Cons:** wiring becomes less visible, and it is a dependency at the heart of the project.
- **My note:** "hundreds of times faster than Zenject and VContainer" is the [project's own claim](https://www.youtube.com/watch?v=6bJmEnpxVoI), which the video repeats but doesn't test. unitydesignpatterns.com discusses Zenject and VContainer instead, so a skill should teach the idea and not one framework.

**References:** [Finally, a Unity Dependency Injection Framework That Just Works](https://www.youtube.com/watch?v=6bJmEnpxVoI); [D in SOLID - I wish I learned the LAST letter FIRST](https://www.youtube.com/watch?v=JSqE4C7ZZos); [Dependency Injection (unitydesignpatterns.com)](https://www.unitydesignpatterns.com/patterns/dependencyinjection)

---

## 18. Extension methods

**Idea.** Add your own convenient methods to existing types, so common Unity chores take one readable line. Three videos present them as a toolbox:

| Group | Useful examples | Source |
| --- | --- | --- |
| Position | Change only one axis; add to one axis | [48 at 0:00](https://www.youtube.com/watch?v=Nk49EUf7yyU) |
| Objects | Get or add a component; "or null" for destroyed objects; act on all children | [48 at 3:12](https://www.youtube.com/watch?v=Nk49EUf7yyU&t=192s), [48 at 6:48](https://www.youtube.com/watch?v=Nk49EUf7yyU&t=408s) |
| Hierarchy | Find a component in parents only; full path of an object for log messages | [53 at 0:00](https://www.youtube.com/watch?v=Ix_dchQ2XAQ), [53 at 2:41](https://www.youtube.com/watch?v=Ix_dchQ2XAQ&t=161s) |
| Layers | "Is this object in this mask?" | [53 at 1:38](https://www.youtube.com/watch?v=Ix_dchQ2XAQ&t=98s) |
| Position and rotation together | Store and apply both as one *pose*, for spawn points or camera shots | [53 at 3:20](https://www.youtube.com/watch?v=Ix_dchQ2XAQ&t=200s) |
| Numbers | Remap a value from one range to another, such as health percentage to bar width | [43 at 0:00](https://www.youtube.com/watch?v=AQueZlN4CRs) |
| Async | Wait until a condition; wait for a UnityEvent once; wait some frames; run work in the background | [43 at 5:00](https://www.youtube.com/watch?v=AQueZlN4CRs&t=300s), [43 at 9:05](https://www.youtube.com/watch?v=AQueZlN4CRs&t=545s), [53 at 5:05](https://www.youtube.com/watch?v=Ix_dchQ2XAQ&t=305s) |

- **Pros:** cheap, immediately useful, easy to share between projects.
- **Cons (my note):** a large personal toolbox makes code harder for newcomers. Keep the ones used weekly.

**References:** [Easy and Powerful Extension Methods - Unity C#](https://www.youtube.com/watch?v=Nk49EUf7yyU); [Unity Extension Methods You’ll Wish You Knew Sooner](https://www.youtube.com/watch?v=AQueZlN4CRs); [10 More Extension Methods Every Unity Developer Needs](https://www.youtube.com/watch?v=Ix_dchQ2XAQ)

---

## 19. Testing, automation and AI tools

### Testing in Unity

- **[Edit mode tests](https://www.youtube.com/watch?v=68SJ9m1sq0U&t=364s)** don't start the game and are very fast. Use them for logic.
- **[Play mode tests](https://www.youtube.com/watch?v=Wh27sG0DXzU&t=865s)** run in a real scene. Use them for start-up, physics and "is everything in this scene?" checks.
- Moving logic out of MonoBehaviours is what makes the fast kind possible.
- **Already in your skills:** `testing-csharp` and `clean-code-csharp` both cover this split.

**References:** [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU); [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U)

### Unity from the command line, and automatic checks

**In the video.** The new [Unity CLI](https://www.youtube.com/watch?v=4FbE0G8kcxk) can create projects, install editors, run tests and make builds. The second half connects it to [GitHub Actions](https://www.youtube.com/watch?v=4FbE0G8kcxk&t=382s), so tests run on every push in about 90 lines of configuration. The example run took around 8 minutes.

- **Pros:** broken changes are noticed at once; free for many small projects.
- **Cons:** licence handling is the awkward part. The licence has to be [given back at the end](https://www.youtube.com/watch?v=4FbE0G8kcxk&t=609s), or the next run may be blocked.
- **My note:** the tool is new, so check the current documentation before writing exact commands into a skill.

**References:** [DevOps for Game Devs: New Unity CLI + GitHub Actions](https://www.youtube.com/watch?v=4FbE0G8kcxk)

### Custom tools for AI coding agents

**In the video.** Unity's AI package includes a bridge (an [MCP server](https://www.youtube.com/watch?v=VPjo-M6mPkE)) that lets outside coding agents control the editor. You can add your own tools. The example converts materials between render pipelines.

The lessons apply to any agent tooling:

- A [specific tool beats "run any command"](https://www.youtube.com/watch?v=VPjo-M6mPkE&t=183s). The general one worked, but the agent wandered off to change skyboxes.
- [Restrict the choices](https://www.youtube.com/watch?v=VPjo-M6mPkE&t=416s): "all" or "selected", not free text.
- [Return helpful errors](https://www.youtube.com/watch?v=VPjo-M6mPkE&t=490s) that say what failed and hint at what to try next.
- Refuse in unsafe moments, such as during play mode, and ask for confirmation before destructive changes.

- **Pros:** repetitive editor chores become reliable one-line requests.
- **Cons:** the package is in beta, and an agent with editor access can do damage. Commit first (my advice).

**References:** [Build Custom Unity MCP Tools for Coding Agents](https://www.youtube.com/watch?v=VPjo-M6mPkE)

---

## 20. What goes into the skills

This is a suggestion to react to. Nothing has been created.

### What you already have

Your `software-developer-csharp` package is already tuned for games and Unity, so the overlap is larger than the video list suggests.

| Already covered there | Barely or not covered |
| --- | --- |
| Strategy, Factory, Observer, Pool, State, Command, Flyweight, Service Locator, start-up wiring | Abstract Factory, Mediator, Event Bus, Memento, Chain of Responsibility, Null Object, Registry |
| Closures, boxing, records, avoiding garbage | Stats and modifiers, abilities and effects, loot, quests |
| Edit and play mode tests, fakes and mocks | Combinators and processing chains |
| Assembly definitions | Hierarchical state machines (one line) |
| Static data between sessions, destroyed objects and null | UI Toolkit binding, R3, CullingGroup, player loop, serialised interfaces, CI, agent tools |

### Where the videos and your skills disagree

An agent that loads both would get mixed advice. [Where the videos and your C# skills disagree](videos-vs-existing-skills.md) explains each conflict and records the [decisions](videos-vs-existing-skills.md#decisions).

### My suggested cut

This is updated for your requirements: replays, undo and multiplayer; tuning in code and config files; and prototypes that can grow into production.

| Verdict | Topics |
| --- | --- |
| **The spine (mostly not in the videos)** | A simulation separate from Unity: data commands, fixed steps, seeded randomness, snapshots; the [path from prototype to production](videos-vs-existing-skills.md#from-prototype-to-production) |
| **Core, any engine** | Stats and modifiers, abilities and effects, quests, loot ([6](#6-gameplay-systems)); choosing how systems communicate ([4](#4-how-systems-talk-to-each-other)); Memento and nested state machines ([5](#5-state-and-history)); matched sets with Abstract Factory ([2](#2-creating-objects)); combinators and Null Object ([3](#3-swapping-and-combining-behaviour)); Registry ([7](#7-getting-hold-of-shared-systems)); smell-to-pattern table ([8](#8-structuring-code)) |
| **Core, Unity** | Unity as display and input only, which is close to MVP ([8](#8-structuring-code)); loading config and linking IDs to assets; resets between play sessions ([13](#13-the-game-loop-and-object-lifetime)); choosing between coroutine, Awaitable and UniTask, for display and loading only ([14](#14-async-and-reactive-code)); tests on every push ([19](#19-testing-automation-and-ai-tools)) |
| **Optional reference pages** | Visitor; processing chains; UI Toolkit binding; observable collections; R3; CullingGroup; player loop; extension methods; agent tools |
| **Link to the C# package** | Everything in the "already covered" column above |
| **Leave out** | Inspector-heavy topics: ScriptableObject variables, custom drawers, dragging in interfaces, Alchemy and Odin. Also memory arenas, marshaling, expression trees, CRTP, variance and property bag internals |

### Choices for you

You've made these choices. They're recorded in [Your answers](videos-vs-existing-skills.md#your-answers), and the [skills outline](skills-outline.md) shows the resulting list. Where the outline differs from the table above, the outline is newer.

---

## Appendix: every video in one line

### Design patterns

| # | Video | Topics | Chapter |
| --- | --- | --- | --- |
| 1 | [When, Why, and How to use Builder and Fluent Builder Programming Patterns](https://www.youtube.com/watch?v=Wud_ooJKdzU) | Constructor smells, fluent builder, director, step-by-step interfaces | 2 |
| 2 | [When to use Factory and Abstract Factory Programming Patterns](https://www.youtube.com/watch?v=Z1CDJASi4SQ) | Creation methods, factory assets, matching equipment sets | 2 |
| 3 | [Clean Code using the Strategy Pattern](https://www.youtube.com/watch?v=QrxiD2dfdG4) | Spells as swappable assets | 3 |
| 4 | [How to use the Decorator Pattern (Card Game Example)](https://www.youtube.com/watch?v=o5Iwu5wpINQ) | Stackable cards, order, recursion danger | 3 |
| 5 | [How to use the Command Pattern (Skill Combos Example)](https://www.youtube.com/watch?v=GL1w7IZ1OYU) | Skill combos, queues, running actions one at a time | 3 |
| 6 | [Visitor: How I Mastered the Toughest Programming Pattern](https://www.youtube.com/watch?v=Q2gQs6gIzCM) | Power-ups, three visitor variants, Unity null trap | 4, 13 |
| 7 | [Learn to Build an Advanced Event Bus - Unity Architecture](https://www.youtube.com/watch?v=4_DTAnigmaQ) | Typed event channels, automatic start-up and clean-up | 4, 13 |
| 8 | [Memento: Capture Game State Snapshots in Unity](https://www.youtube.com/watch?v=sDNLXnIJP6k) | Drag-and-drop hotbar, saved loadouts, undo | 5 |
| 9 | [How to do MORE with the Observer Pattern](https://www.youtube.com/watch?v=Qa8QUru6hc0) | Events, observable values, connecting events in the editor | 4 |
| 10 | [How I Simplify Unity Development with the Façade Pattern](https://www.youtube.com/watch?v=qXs6FHuFQ28) | Post-processing moods behind simple calls | 4 |
| 11 | [Flyweight Factory with Unity Object Pooling](https://www.youtube.com/watch?v=qHn4sschAro) | Shared projectile settings, pool per type | 2, 16 |
| 12 | [Better Singletons in Unity C#](https://www.youtube.com/watch?v=LFOXge7Ak3E) | Generic, persistent and regulator singletons; null object | 3, 7 |
| 13 | [Mediator Pattern - Reduce Chaotic Dependencies](https://www.youtube.com/watch?v=rRsfikzuobQ) | AI agent messaging, Law of Demeter, god-object warning | 4, 7 |
| 14 | [EASY Stats and Modifiers in Unity - Broker Chain Pattern](https://www.youtube.com/watch?v=gYYfrtq6MrA) | Timed buffs and debuffs, equipment modifiers | 6 |
| 15 | [Clean and Extensible: Chain of Responsibility in Unity Projects](https://www.youtube.com/watch?v=5BxHZOKTxt0) | Quest handlers, debug pipeline | 6 |
| 16 | [Template Method: The Pattern That Saves You from Inheritance Headaches](https://www.youtube.com/watch?v=sHmmK9ufkU4) | Attack sequence, optional steps, honest naming, Liskov principle | 3 |
| 17 | [This Coding Trick Feels Like LEGOs!](https://www.youtube.com/watch?v=pPHdF2r6TmU) | Combining small targeting rules | 3 |
| 18 | [Your Factory Pattern Might Be Wrong and You Don't Even Know It](https://www.youtube.com/watch?v=s1Pa48sxjck) | Generic versus abstract factory, themed sets as data | 2 |
| 19 | [Build a Better Finite State Machine in Unity](https://www.youtube.com/watch?v=NnH6ZK5jt7o) | Locomotion, jump and dash; transition conflicts | 5 |

### MVP / MVC

| # | Video | Topics | Chapter |
| --- | --- | --- | --- |
| 20 | [Improve Your Unity Code with MVC/MVP Architectural Patterns](https://www.youtube.com/watch?v=v2c589RaiwY) | MMO hotbar, separation of concerns, command queue | 8 |
| 21 | [Learn Unit Testing for MVP/MVC Architecture in Unity](https://www.youtube.com/watch?v=Wh27sG0DXzU) | Assertions, mocks and spies, edit and play mode tests | 9, 19 |

### Refactoring and architecture

| # | Video | Topics | Chapter |
| --- | --- | --- | --- |
| 22 | [6 Code Smells REFACTORED to Patterns!](https://www.youtube.com/watch?v=2l3vLLmrX7Q) | Enemy spawner improved with six patterns | 8 |
| 23 | [Code Like a Pro: Refactoring to Patterns!](https://www.youtube.com/watch?v=OnlR4TczIPY) | Hack-and-slash weapons, touch points, removing repetition | 8 |
| 24 | [SIMPLE Tip For Better Unity Game Architecture](https://www.youtube.com/watch?v=mAfpfUYhpAs) | Is-a versus has-a, resource nodes, returning several values, class diagrams | 8 |
| 25 | [Generics vs. Inheritance: When to Use Each in Game Development](https://www.youtube.com/watch?v=HqUTF6lIp-E) | Loot system, when to use generics | 6, 8 |
| 26 | [Is Your C# Code Fast? Benchmarking to Find Hidden Costs](https://www.youtube.com/watch?v=yIRBO7xQ43o) | Measuring speed and hidden memory use | 10 |
| 27 | [D in SOLID - I wish I learned the LAST letter FIRST](https://www.youtube.com/watch?v=JSqE4C7ZZos) | From direct creation to dependency injection | 7 |
| 28 | [5 Small Architecture Wins for New Unity Developers](https://www.youtube.com/watch?v=68SJ9m1sq0U) | Interfaces, separate logic, separate data, events, registry | 7, 8, 9 |

### Unity

| # | Video | Topics | Chapter |
| --- | --- | --- | --- |
| 29 | [Improve your Game Architecture with Scriptable Objects](https://www.youtube.com/watch?v=bO8WOHCxPq8) | Shared values and events as assets | 12 |
| 30 | [Using Data to Drive Gameplay Systems in Unity](https://www.youtube.com/watch?v=6qd22ulEds4) | Abilities as lists of effects, custom drawer | 6, 12 |
| 31 | [Delegates, Events, and Closures in Unity — Finally Explained](https://www.youtube.com/watch?v=za91AjX-V7M) | Commands versus notifications, closures and garbage | 4, 10 |
| 32 | [Unity Assembly Definitions Explained (Architecture, Not Just Compile Times)](https://www.youtube.com/watch?v=OqKEaiQrDHY) | Splitting a project into modules, editor and test code, common surprises | 17 |
| 33 | [Discover the HIDDEN POWER of Unity Property Bags and Visitors](https://www.youtube.com/watch?v=G4CWxkdxDp4) | Walking an object's data without knowing its type | 15 |
| 34 | [Advanced C# Generics for Unity Developers: Variance Demystified](https://www.youtube.com/watch?v=aX4S2Erj6qM) | When a specific type can stand in for a general one | 10 |
| 35 | [The Unity HACK that the PROS know](https://www.youtube.com/watch?v=ilvmOQtl57c) | Player loop, timers, clean-up between sessions | 13 |
| 36 | [R3: Observer Pattern on Steroids](https://www.youtube.com/watch?v=xaP-EPP7n2Q) | Event streams, reactive values, disposal | 14 |
| 37 | [UniTask: How It Replaces Coroutines, Tasks and Awaitable](https://www.youtube.com/watch?v=OlNJ2GkaPTE) | Coroutines, Tasks, UniTask and Awaitable compared | 14 |
| 38 | [ZLinq Revolutionizes Unity Game Development With ZERO ALLOCATIONS](https://www.youtube.com/watch?v=gX5nD2LeAvQ) | Low-garbage queries, searching hierarchies | 16 |
| 39 | [Memory Arenas in Unity: Heap Allocation Without the GC](https://www.youtube.com/watch?v=qIJxPAJ3R-I) | Manual memory block for a crafting tree | 16 |
| 40 | [Unlocking C# 10 in Unity: How to Use Records and Record Structs](https://www.youtube.com/watch?v=hXYRd-lLzIw) | Records, copying with changes, C# 10 setup | 10 |
| 41 | [Build HIERARCHICAL State Machines FAST and EASY in Unity](https://www.youtube.com/watch?v=c-XoTg6Fba4) | Nested states, transition sequencing | 5 |
| 42 | [Unity Tricks They Don’t Tell You: CullingGroup API for Smarter Objects](https://www.youtube.com/watch?v=eYM3Wv3R6uA) | Visibility and distance events | 16 |
| 43 | [Unity Extension Methods You’ll Wish You Knew Sooner](https://www.youtube.com/watch?v=AQueZlN4CRs) | Remap, block copy, async waits | 14, 18 |
| 44 | [Level Up Your Unity Code With Advanced Generics](https://www.youtube.com/watch?v=6sNJ57gnBvg) | Type-safe state machine | 10 |
| 45 | [Level Up Your Unity Skills – Master Type-Safe, Reusable Game Logic Chains](https://www.youtube.com/watch?v=DbOKwASHGVA) | Step-by-step value processing with enforced order | 3, 6 |
| 46 | [Advanced UI Toolkit: Run Time Binding for Character Selection](https://www.youtube.com/watch?v=Fy88eYKGed0) | Boss carousel, one-way and two-way binding | 15 |
| 47 | [Marshaling Demystified: C# and C++ Working Together](https://www.youtube.com/watch?v=HXmQKtK7u4g) | Passing memory between C# and C++ | 16 |
| 48 | [Easy and Powerful Extension Methods - Unity C#](https://www.youtube.com/watch?v=Nk49EUf7yyU) | Vector, GameObject and Transform helpers | 13, 18 |
| 49 | [Finally, a Unity Dependency Injection Framework That Just Works](https://www.youtube.com/watch?v=6bJmEnpxVoI) | Reflex containers, scopes and lifetimes | 17 |
| 50 | [DevOps for Game Devs: New Unity CLI + GitHub Actions](https://www.youtube.com/watch?v=4FbE0G8kcxk) | Command line, automatic tests, licence handling | 19 |
| 51 | [Expression Trees in Unity: The SECRET to Flexible Game Logic](https://www.youtube.com/watch?v=J0yr9bvTj2w) | Building functions at runtime | 10 |
| 52 | [How to Serialize Interfaces in Unity (Drag and Drop Support)](https://www.youtube.com/watch?v=xcGPr04Mgm4) | Dragging interfaces into the inspector | 12 |
| 53 | [10 More Extension Methods Every Unity Developer Needs](https://www.youtube.com/watch?v=Ix_dchQ2XAQ) | Hierarchy, layers, bounds, pose, async helpers | 14, 18 |
| 54 | [5 Unity Tools I’ve Added to Reduce Friction in Development](https://www.youtube.com/watch?v=4mcxY6rYosE) | Observable collections only, as you asked (from 4:57) | 15 |
| 55 | [Using C# Generic Interfaces for Flexible, Long Running Effects](https://www.youtube.com/watch?v=L0cXb-ettK4) | Long-running effects that clean up after themselves | 6 |
| 56 | [Build Custom Unity MCP Tools for Coding Agents](https://www.youtube.com/watch?v=VPjo-M6mPkE) | Custom editor tools for coding agents | 19 |
| 57 | [Unity Devs Are Sleeping on This Free Alternative to Odin](https://www.youtube.com/watch?v=L0nBN6ME7VQ) | Alchemy as a free alternative to Odin | 12 |
| 58 | [Two Ways to Roll Weighted Loot](https://www.youtube.com/watch?v=uZEFhS1VAlE) | Weighted random picks, two methods compared | 6 |
