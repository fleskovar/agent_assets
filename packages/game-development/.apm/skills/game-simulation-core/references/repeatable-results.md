# Repeatable results

## How exact must it be?

| The game has | Needs |
| --- | --- |
| Replays and undo on the same machine and version | The same result on that machine. Ordinary `float` works |
| Replays shared with others | Ordinary `float`, plus a full state in the recording now and then, which corrects small differences |
| A server that decides | Ordinary `float`. The server corrects small differences |
| Multiplayer without a server | The same result on every machine. Use fixed-point numbers for everything, and compare hashes during the match |

`float` can give slightly different results on another processor, compiler or engine version. Add, subtract, multiply, divide and
square root are the safer operations. Functions such as sine, cosine and power differ more often, so for exact play replace
them with a table or a fixed-point version.

**The move to fixed-point** starts in `SimVector` and the values that go into it. It still means a retest and new tuning,
so decide it early if you plan to play without a server.

## Usual causes when two runs differ

| Cause | Fix |
| --- | --- |
| A field is missing in `CopyFrom` | Add it, and add it to `Hash` |
| Loop over a `Dictionary` or `HashSet` | Loop over an array or list, or sort by ID first |
| `Array.Sort` or `List.Sort` with equal keys | These sorts can swap equal items. Compare by ID when the keys are equal |
| `DateTime`, frame time or an engine clock | Use the tick |
| `System.Random` or the engine's random | Use the seed in the state |
| Display and rules share one random generator | Give the display its own. The rules' generator is only for the rules |
| `string.GetHashCode()` | It differs in each run of the program in modern .NET. Use your own hash or a number |
| Static fields or caches that remember the last match | Move them into the state, or make them pure results of the config |
| Threads that finish in a different order | Collect the results, then apply them in a fixed order |
| Commands arrive in a different order | Sort by player, then by the order in which the player gave them |
| A number read from text with the local language settings | Use `CultureInfo.InvariantCulture` |
| Config or game version differs | Store both versions with the recording, and compare them first |

## Find the first difference

1. Log `Hash()` after each tick in both runs.
2. Find the **first** tick that differs. Later differences are only consequences.
3. Restore the state of the tick before it, run that one tick in both versions, and compare the states field by field.
4. The field that differs names the system. Look for the causes above in it.
5. Keep the commands of that match as a test.

If the hashes are equal but the games look different, a field is missing in `Hash`, or the display is wrong.
