---
name: unity-config-files
description: >-
  Keeps the balance values of a Unity game in code and JSON files instead of the inspector: loading, checks with
  clear error messages, reloading while the game runs, and a version stamp for replays and multiplayer.
  Use when adding or changing balance values, moving numbers out of ScriptableObjects or prefabs, loading JSON in Unity, or
  when a wrong value in a config file is hard to find.
---

# Config files

Numbers that you tune live in text files. You can read them, compare them in Git, change them without opening Unity, and let an agent edit them. The rules
get them as one plain object, and don't know that a file exists.

## Where does a value belong?

| Value | Place |
| --- | --- |
| Damage, speed, costs, drop weights, waves | Config file |
| A value that never changes without code, such as ticks per second | Constant in code |
| Prefab, sound, icon for an ID | `AssetCatalog` of [unity-game-shell](../unity-game-shell/SKILL.md) |
| Position of a light, colour of a button | Scene, prefab or style sheet. It is display, and the inspector is the right tool |
| Volume, language, key bindings | Settings of the player, in another file |

**Start in code.** One class with default values is a config too. Add files when you tune every day, or when somebody else does.

## Load it

1. Install the package `com.unity.nuget.newtonsoft-json`. Unity's own `JsonUtility` accepts wrong names without a word, and that is the mistake you make most often.
2. Copy [ConfigReader.cs](assets/ConfigReader.cs) and [Game.Config.asmdef](assets/Game.Config.asmdef) into `Assets/Config`,
   and [ConfigReaderTests.cs](assets/ConfigReaderTests.cs) and [Game.Config.Tests.asmdef](assets/Game.Config.Tests.asmdef) into `Assets/ConfigTests`. Add `Game.Config` to the references of `Game.Unity`.
3. Put the file into `Assets/Resources/Config/balance.json`, and load it in the start-up script:

```csharp
using Game.Config;

public static class Balance
{
    public static GameConfig Load()
    {
        var file = Resources.Load<TextAsset>("Config/balance");
        if (file == null) throw new ConfigException("Assets/Resources/Config/balance.json is missing.");
        var config = ConfigReader.Read<GameConfig>("balance.json", file.text, Problems);
        config.Version = ConfigReader.Version(file.text);
        return config;
    }

    /// <summary>One line for each value that can't be right. Say what is wrong and what is allowed.</summary>
    public static IEnumerable<string> Problems(GameConfig c)
    {
        if (c.StartHealth <= 0) yield return $"StartHealth is {c.StartHealth}, but must be above 0";
        if (c.DamageMin > c.DamageMax) yield return $"DamageMin {c.DamageMin} is above DamageMax {c.DamageMax}";
        if (c.AttackRange <= 0) yield return $"AttackRange is {c.AttackRange}, but must be above 0";
        if (c.BurnEveryTicks <= 0) yield return $"BurnEveryTicks is {c.BurnEveryTicks}, but must be above 0";
    }
}
```

```json
{ "StartHealth": 100, "DamageMin": 8, "DamageMax": 12, "AttackCooldownTicks": 30 }
```

A value that is not in the file keeps the default of the class. `Resources` works on every platform. Files in `StreamingAssets` can be changed after the build, but on Android and in
the browser they must be read with a web request.

## Rules

1. **Stop at a bad file, and report all problems at once.** A game that starts with a wrong value costs more time than one that doesn't start.
2. **Check relations too:** minimum below maximum, each ID exists, each loot table has a weight above 0.
3. **Refer by text ID** ("iron_sword"). Turn it into a number once, when loading.
4. **Never change the config during a match.** An active bonus belongs in the state.
5. **People think in seconds, and the rules use ticks.** If the file has seconds, name the field `CooldownSeconds`, and convert it once when loading.
6. **Whole numbers** where the rules use whole numbers: `"BonusPercent": 50`, not `1.5`.
7. **No formulas in the file.** A formula is code. The file gives its numbers.
8. **Split by topic** when one file is too long, such as units, abilities and loot. Not one file for each unit.

## Change values while the game runs

In the editor and in development builds, look at the time stamp of the file once per second. If it changed, read it again. If it is bad, write the error to the log and keep
the old values.

A recorded match can't continue with new numbers, because its replay would show another game. So start a new recording from the current state:
`new Timeline(newConfig, match.State)`. Online, only the server may do this, and all players need the same file. Switch it off in public builds.

## Version stamp

`ConfigReader.Version` turns the content into a short text. Store it in each replay, and compare it before an online match. If it differs, say so. The alternative is an
error that looks like a network problem. Pass all files, always in the same order.

## Builds with IL2CPP

Unity removes code that seems unused. JSON libraries find fields by reflection, so Unity doesn't see that they are used. If values are missing only in the build, mark
the config classes with `[Preserve]`, or list their module in a [link.xml](https://docs.unity3d.com/6000.3/Documentation/Manual/managed-code-stripping-preserving.html) file. For the rules module,
use `link.xml`, because `[Preserve]` of Unity is not available there. Test one real build early.

## Pros and cons

| | Config files | ScriptableObjects |
| --- | --- | --- |
| Changes in Git | Easy to read | Hard to read |
| Edit without Unity, or by an agent | Yes | No |
| Wrong names and values | Found by your checks | Partly prevented by the inspector |
| Link to a prefab or sound | Through an ID and the catalog | Direct |
| Sliders and previews | No | Yes |

ScriptableObjects are a good choice if designers work in the inspector all day. The rules must then still get a plain copy.

## Check

- The tests of the reader pass: wrong name, wrong type, empty file, several problems at once.
- One test loads the **real** file of the game and expects no problems. It finds a bad edit before anybody starts the game.
- A build, and not only the editor, shows a changed value.

**More:** [Newtonsoft.Json in Unity](https://docs.unity3d.com/Packages/com.unity.nuget.newtonsoft-json@3.2/manual/index.html)
