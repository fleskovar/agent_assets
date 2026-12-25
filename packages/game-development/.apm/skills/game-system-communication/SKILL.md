---
name: game-system-communication
description: >-
  Decides how the systems of a game talk to each other: direct call, event, event bus, mediator, facade, registry or
  visitor. Includes a table from code smell to the pattern that fixes it.
  Use when classes know too much about each other, when one change needs edits in many files, when choosing between events and
  direct calls, or before adding an event bus, a manager or a singleton to a game.
---

# How systems talk to each other

First ask: **must this happen, or may somebody be interested?**

- "Take 10 damage" **must happen**. Call it directly.
- "Health changed" **may interest somebody**. Report it as an event. It is correct even if nobody listens.

## Inside the rules, use direct calls

The rules are one function that runs in a fixed order, so call the next step directly. Listeners inside the rules would make the order depend on who
subscribed first, and that breaks replays and multiplayer.

What happened leaves the rules as a plain list of events. Everything below is about the world outside: display, sound, UI, menus, services.

## Choose

| Situation | Use | Watch out for |
| --- | --- | --- |
| I know who must do it | **Direct call** | |
| Others may react, and I don't care who | **Event** (Observer) | Unsubscribe when the listener goes away |
| Many senders and listeners in different scenes, that never meet | **Event bus** | "Who reacts to this?" is hard to answer |
| Several equal parts must agree, such as windows of a UI | **Mediator** | It grows into an object that knows everything. Split it by topic |
| A complicated part needs a simple front, such as "set mood: horror" | **Facade** | Don't use it to hide bad code |
| "Which ones exist right now?" | **Registry** | Entries that never sign out |
| Different parts treat the same visitor in their own way | **Visitor** | Hard to read. Try an interface such as "can be damaged" first |

Take the first row that fits. Most games need the first two, and one of the others in one or two places.

## If you use an event bus

- Create it in the start-up script and give it to those who need it. A static bus keeps listeners from the last session and hides who uses it.
- One type for each message, with plain data and past-tense names: `UnitDied`, not `PlayDeathSound`.
- Never send a wish through it ("do this"). A wish needs exactly one receiver.
- Listeners must not depend on their order.
- Keep it for game-wide news. Inside one window or object, use normal events.

## If you use a registry

- The one who creates a thing signs it in, and the one who removes it signs it out.
- The registry owns the list, and the caller brings the question: "the nearest", "the weakest".
- For units, the game state already *is* the registry. Don't build a second list beside it. A registry is for display objects, such as "the view of unit 7".

## From smell to fix

Use this to find the smallest change that removes the pain. If there is no pain, change nothing.

| You notice | Try |
| --- | --- |
| The player class calls sound, UI, camera and achievements | One event, and each one listens |
| `a.B.C.Stats.Health` | Ask `a` for what you need, or pass the value in |
| Five objects all know each other | Mediator, or one owner that passes data down |
| Adding one weapon means edits in many files | List the places. Bring them together in one config entry and one `switch` |
| An `if` chain over the name of an action | An enum and one `switch`, or commands as data |
| The same numbers on each enemy | One shared config entry |
| Two nearly equal classes | Remove the repetition first. The pattern becomes visible after that, or is not needed |
| A constructor with ten parameters | A settings object, or the class does too much |
| Logging or measuring mixed with the logic | A wrapper with the same interface (Decorator) |
| A "Manager" that does five things | Name the five things. Split where they change for different reasons |
| A singleton is used in many places | Create it in the start-up script and pass it in |

**The method:** name the smell in one sentence, count the places you must edit for a typical change, fix the smallest part, count again. If the number did not go down,
undo the change.

## Pros and cons of loose connections

- **Pro:** parts can be removed, replaced and tested alone. Sound can be missing, and the game still works.
- **Con:** each step away from a direct call makes it harder to follow the code. With an event you search for listeners. With a bus you search the entire project.

So use the most direct form that you can accept, and not the most flexible one.

The C# code for events, commands and wrappers is in `design-patterns-csharp`. Where that skill offers event channels as Unity assets, prefer events or a bus that is
connected in code: you can then find all connections in the code.

**Further reading:** [Observer](https://refactoring.guru/design-patterns/observer), [Mediator](https://refactoring.guru/design-patterns/mediator),
[Facade](https://refactoring.guru/design-patterns/facade), [code smells](https://refactoring.guru/refactoring/smells),
videos on [events](https://www.youtube.com/watch?v=za91AjX-V7M), [event bus](https://www.youtube.com/watch?v=4_DTAnigmaQ),
[mediator](https://www.youtube.com/watch?v=rRsfikzuobQ) and [refactoring to patterns](https://www.youtube.com/watch?v=2l3vLLmrX7Q)
