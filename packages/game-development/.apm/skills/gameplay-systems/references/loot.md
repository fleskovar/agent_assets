# Loot

**Use weights, not percentages.** Each item says how common it is compared with the others: 60, 30, 9, 1. The sum can be anything, so a new item
needs no change to the others.

```csharp
public static class Loot
{
    /// <summary>Returns the index of one entry. A weight of 0 never drops. The seed is the one in the game state.</summary>
    public static int Pick(int[] weights, ref uint random)
    {
        int total = 0;
        foreach (int w in weights) total += w;
        if (total <= 0) throw new ArgumentException("At least one weight must be above 0.");
        int throwAt = Simulation.Roll(ref random, 0, total - 1);
        for (int i = 0; i < weights.Length; i++)
        {
            if (throwAt < weights[i]) return i;
            throwAt -= weights[i];
        }
        throw new InvalidOperationException("A weight is negative.");
    }
}
```

This goes through the list once, and that is fast enough for normal tables. For thousands of items or rolls, store the running totals and search
them by halves. The *alias* method is faster still for large tables that never change, but it was
[slower in a small test](https://www.youtube.com/watch?v=uZEFhS1VAlE&t=669s). Measure first.

## Separate three questions

| Question | Belongs to | Example |
| --- | --- | --- |
| *What* can drop? | Loot table in the config | Iron sword 60, gold sword 9 |
| *Whether* it drops | Rule in the code, with numbers from the config | 30 % chance, or only if the chest was locked |
| *Who* drops it, and where | The event in the rules | The death of a unit, at its position |

If one class answers all three, each new situation becomes a new method.

## Decisions

- **Repeats:** rolling with a memory feels fairer. Either count the failures in the state and give the item after a limit (a *pity counter*), or
  put all items in a bag, mix it, and draw until it is empty.
- **Undo and reload:** the same action gives the same drop, because the seed is restored. Players can't reload for better luck.
- **Separate seed for loot:** use a second seed in the state if other actions, such as one more attack, should not change the next drop.
- **Online:** only the server knows the real seed. Show the item when its state arrives.
- **Show the real chances.** Some countries and stores require this for paid random items. Calculate them from the table, so that text and
  behaviour can't differ.

**Test:** roll 100,000 times with a fixed seed and compare the shares with the weights. Also test a weight of 0 and a table with one item.

**Seen in:** [Two Ways to Roll Weighted Loot](https://www.youtube.com/watch?v=uZEFhS1VAlE),
[Generics vs. Inheritance](https://www.youtube.com/watch?v=HqUTF6lIp-E) (the three parts)
