# Save files

## Separate the file from the state

The state changes every week. The file format must not. Write a small class only for the file, and copy between the two in one place.
Then renaming a field in the rules can't break old saves without notice.

| In the file | Why |
| --- | --- |
| `Version`: a whole number for the format | Tells which upgrade steps to run |
| Game version and config version | For error reports |
| The state: tick, seed, next ID, units | All of it. A missing seed or next ID gives errors much later |
| Content by name ("sword_iron"), not by position in a list | Someone will add an item in the middle of the list |
| Enum values by name, or with fixed numbers | Same reason |

Not in the file: anything that can be calculated again, engine objects, and display data such as camera position. Put settings, such as
volume, in another file.

## Upgrade in small steps

Write one step from each version to the next, and never change an old step. A save of version 1 runs through 1→2 and 2→3.

```csharp
public static class SaveUpgrade
{
    public const int Current = 3;

    // Each step changes the raw data of one version into the next one.
    private static readonly Action<Dictionary<string, object>>[] Steps =
    {
        data => data["Difficulty"] = "normal",                           // 1 -> 2: difficulty was added
        data => { data["Gold"] = data["Money"]; data.Remove("Money"); },  // 2 -> 3: a new name
    };

    public static void ToCurrent(Dictionary<string, object> data, int version)
    {
        if (version < 1) throw new InvalidOperationException("This is not a save file.");
        if (version > Current) throw new InvalidOperationException("This save is from a newer version of the game.");
        for (int v = version; v < Current; v++) Steps[v - 1](data);
    }
}
```

Work on the raw data (the parsed JSON), because the old classes no longer exist.

## Write safely

1. Write to a new file next to the old one, such as `slot1.tmp`.
2. Close it. Read it back if the save is valuable.
3. Rename the old file to `slot1.bak`, then the new one to `slot1.save`.
4. When loading, try the save, then the backup. Tell the player which one was opened.

A crash or full disk in the middle then costs one save, and not all of them. Save the copy of a state and write it in the background, so
that the game doesn't pause.

## Treat the file as untrusted

Players edit and share saves. Check ranges, list lengths and IDs after loading, as for commands. Don't use a format that can create any
type by name, such as `BinaryFormatter` or the `TypeNameHandling` option of Newtonsoft.Json: a prepared file could run code. A
checksum finds damaged files. It doesn't stop cheaters.

## JSON or binary?

Start with JSON: you can read it, compare it and repair it. Change to a binary format when size or loading time is a measured problem.
Recordings reach that point earlier than saves.
