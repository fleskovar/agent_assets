# Matching sets and stacked bonuses

## Things that must match

**Problem.** A flexible factory happily makes a sword that shoots a laser with a plasma explosion. Each part is valid, and the combination is nonsense.

**Idea.** Write down what belongs together, in one entry. Nobody chooses the parts separately.

```json
[ { "Theme": "undead", "Enemy": "skeleton", "Projectile": "bone",   "Impact": "dust" },
  { "Theme": "robot",  "Enemy": "drone",    "Projectile": "plasma", "Impact": "sparks" } ]
```

The code asks for the theme and gets the complete set. When you load the file, check that no part is missing and that each ID exists. A new theme is
a new entry, without code.

This is the *Abstract Factory* pattern as data. Write it with classes only if creating the parts needs different code for each theme.

**Skip it** when players should mix freely. In a loot game, the odd combination is the fun.

## Set bonuses ("3 of 5 pieces")

Count the worn pieces of each set after each change of equipment. Then remove the old modifiers of that set and add the ones for the new count, with the set as `Source`.
See [stats and buffs](stats-and-buffs.md). Don't add and subtract single steps: one missed step stays forever.

## Bonuses that are stacked in order

In some card games, the order in which bonuses are played *is* the game: "double, then +3" is not "+3, then double".

```csharp
public enum BonusKind : byte { Add, Multiply }
public struct Bonus { public BonusKind Kind; public int Amount; }

public static class Stack
{
    /// <summary>Here, the order of the list is a rule of the game: first played, first applied.</summary>
    public static int Value(int cardValue, Bonus[] played, int count)
    {
        for (int i = 0; i < count; i++)
            cardValue = played[i].Kind == BonusKind.Add ? cardValue + played[i].Amount : cardValue * played[i].Amount;
        return cardValue;
    }
}
```

The *Decorator* pattern does the same with objects that wrap each other. A list is better in the rules: it can be copied and saved, one entry can be
removed from the middle, and a card can't wrap itself by mistake. Use Decorator outside the rules, for example to add logging to a service without editing it.

| Bonuses | Use |
| --- | --- |
| Order is part of the game | The list above |
| Order must not matter, and bonuses end by themselves | [Stats and buffs](stats-and-buffs.md) |

**Seen in:** [Your Factory Pattern Might Be Wrong](https://www.youtube.com/watch?v=s1Pa48sxjck),
[Decorator with a card game](https://www.youtube.com/watch?v=o5Iwu5wpINQ).
**More:** [Abstract Factory](https://refactoring.guru/design-patterns/abstract-factory), [Decorator](https://refactoring.guru/design-patterns/decorator)
