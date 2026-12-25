# Display and editor tools

Versions and prices were checked on 25 December 2026.

## PrimeTween

**What:** animates values with easing, almost without garbage. **Docs:** [README](https://github.com/KyryloKuzyk/PrimeTween). Free to use in games, with its own licence: you may not pass on the
source, so a library of your own must refer to it as a package.

- **Use it when** you have many animations for UI and effects, or sequences of them.
- **Not** for anything that changes the outcome of a match. Movement in the rules is calculated in ticks. **Not** for one single fade.

**Install** from the [Asset Store](https://assetstore.unity.com/packages/slug/252960), or as a package as described in the README.

```csharp
// Sketch: needs PrimeTween
using PrimeTween;

Tween.PositionY(transform, endValue: 10, duration: 1, ease: Ease.InOutSine);

Sequence.Create()
    .Chain(Tween.Scale(transform, 1.2f, 0.1f))
    .Chain(Tween.Scale(transform, 1f, 0.1f));
```

**Traps:** a second tween on the same value fights the first one, so stop the first. Give the object to `OnComplete` as a parameter (`OnComplete(this, t => t.Close())`) to avoid garbage. After an undo or a jump in
a replay, stop all tweens of the match. If it warns about its capacity, use `PrimeTweenConfig.SetTweensCapacity`.

**Seen in:** [video 1](https://www.youtube.com/watch?v=za91AjX-V7M), [video 2](https://www.youtube.com/watch?v=OqKEaiQrDHY)

## DOTween

**What:** the older, very common tween library. **Docs:** [documentation](https://dotween.demigiant.com/documentation.php), [source](https://github.com/Demigiant/dotween),
[Asset Store](https://assetstore.unity.com/packages/tools/animation/dotween-hotween-v2-27676).

- **Use it when** the project already has it. It has many examples, and works well.
- For a new project, prefer PrimeTween, which according to its author makes less garbage. The project page of PrimeTween has a guide for the change.

**Traps:** stop tweens when their object is destroyed (`SetLink(gameObject)`). A tween that is used again needs `SetAutoKill(false)`.

**Seen in:** [video](https://www.youtube.com/watch?v=QrxiD2dfdG4)

## Animancer

**What:** plays animation clips from code, without an Animator graph. **Docs:** [manual](https://kybernetik.com.au/animancer/docs/). A free Lite version for trying out, and a paid Pro version for released games.

- **Use it when** the mode of a unit (an enum in the state) should decide the animation, and the Animator graph repeats the same logic.
- **Not when** animators work in the graph, or when a few states are enough.

**Fits well here:** the view reads the mode from the state and plays the clip. There is then no second state machine that can disagree with the rules.
**Traps:** with the Lite version, the Pro features work in the editor but not in a build. The manual lists them. Animation events must not trigger rules.

## Alchemy

**What:** attributes for a better inspector: groups, buttons, checks, interfaces. **Docs:** [site](https://annulusgames.github.io/Alchemy/), [source](https://github.com/annulusgames/Alchemy). MIT, 2.1.1. This version
contains repairs for Unity 6.5, so the warning in the video about that version is out of date.

- **Use it when** people adjust scenes and prefabs in the inspector each day.
- **Not** for balance values. They belong in [config files](../../unity-config-files/SKILL.md).

**Install** from Git: `https://github.com/annulusgames/Alchemy.git?path=/Alchemy/Assets/Alchemy#v2.1.1`.
**Traps:** data that is saved with its special serialization can't be read without the library. Use only the display attributes, and you can remove it later.

**Seen in:** [video](https://www.youtube.com/watch?v=L0nBN6ME7VQ)

## Odin Inspector

**What:** the large paid toolbox for inspectors and editor windows. **Docs:** [documentation](https://odininspector.com/documentation), [tutorials](https://odininspector.com/tutorials),
[prices](https://odininspector.com/pricing). The checks for a project are a separate product, [Odin Validator](https://odininspector.com/odin-validator).

- **Use it when** designers need their own editor windows, and the time saved is worth the price.
- **Not** for this way of working, where numbers are in files and the inspector has few fields.

**Traps:** each developer needs a licence. Its serializer ties your data to the product.

## Hot Reload

**What:** changes code while the game runs. Paid. **Docs:** [documentation](https://hotreload.net/documentation), [prices](https://hotreload.net/pricing).

- **Try first:** *Enter Play Mode Options* without domain reload, smaller modules, and `dotnet test` for the rules. This is free and often enough.
- **Use it when** you polish feel and effects for hours, and the wait for the compiler still disturbs you.

**Traps:** some changes need a normal compile. After changes in the rules, a running recording is no longer valid, so start a new match.

## Init(args)

**What:** hands objects their dependencies through the inspector. Paid. **Docs:** [manual](https://docs.sisus.co/init-args/).
**Use it** only if the team wants to connect services in the inspector. The start-up script in code does the same job and is visible in Git.
