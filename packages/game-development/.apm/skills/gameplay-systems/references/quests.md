# Quests

**Idea.** A quest is data: a list of goals and a reward. The state holds only the progress.

| Part | Where | Contents |
| --- | --- | --- |
| Quest definition | Config | ID, goals (kind, what, how many), reward, which quests must be finished before |
| Quest progress | State | Quest ID, player, step (offered, active, done, failed), one counter for each goal |
| Goal check | Rules | One function for each goal kind: killed, collected, reached, talked to |

```csharp
public enum GoalKind : byte { Kill, Collect, Reach }
public enum QuestStep : byte { Offered, Active, Done, Failed }

/// <summary>Part of the config.</summary>
public sealed class QuestDef { public string Id = ""; public GoalKind Goal; public int What, HowMany; }

/// <summary>Part of the state.</summary>
public struct QuestProgress { public int Quest, Player; public QuestStep Step; public int Count; }

public static class Quests
{
    /// <summary>Call it from the rule itself: the code that makes a unit die also reports the kill here.</summary>
    public static void Report(GoalKind kind, int what, int player, QuestDef[] defs, QuestProgress[] progress, int count)
    {
        for (int i = 0; i < count; i++)
        {
            ref QuestProgress p = ref progress[i];
            QuestDef def = defs[p.Quest];
            if (p.Player != player || p.Step != QuestStep.Active || def.Goal != kind || def.What != what) continue;
            if (++p.Count >= def.HowMany) p.Step = QuestStep.Done;
        }
    }
}
```

`Quest` is a position in the list of definitions, which is fine during a match. In save files, write the ID text.

## Decisions

- **Count in the rules, not in the display.** If the quest log counts events that it receives, a rollback counts them twice, and undo doesn't
  take them back. The quest log on the screen reads the progress from the state.
- **Reward once.** Give it at the change to `Done`, in the same tick.
- **What if the goal is already reached** when the quest starts? Decide for each goal kind: "collect" normally counts what the player has.
- **Several goals:** use an array of counters. "In this order" is one goal after the other.
- **Achievements** are quests that are always active. If they belong to the account and not to the match, let the *server* or the display count
  confirmed events, and never predicted ones.

## A line of handlers

When one message can be handled in several ways (an answer in a dialogue, a click on the map), use an ordered list of functions, and stop at the first that says
"handled". This is *Chain of Responsibility*.

- Write the list in one place, so that the order is visible.
- Decide what happens when nobody handles it. An error in the log is better than silence.
- With two or three cases, an `if` is easier to read.

**Seen in:** [Chain of Responsibility in Unity Projects](https://www.youtube.com/watch?v=5BxHZOKTxt0).
**More:** [Chain of Responsibility](https://refactoring.guru/design-patterns/chain-of-responsibility)
