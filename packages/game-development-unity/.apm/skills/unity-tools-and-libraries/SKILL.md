---
name: unity-tools-and-libraries
description: >-
  Says when and how to use the common external tools and libraries for Unity, and links their documentation: Reflex, VContainer,
  UniTask, R3, ObservableCollections, ZLinq, NuGetForUnity, PrimeTween, DOTween, NSubstitute, Newtonsoft.Json, Alchemy,
  Odin Inspector, Animancer, Hot Reload, SOAP, the Unity CLI and official Unity packages.
  Use before adding, choosing, installing, updating or removing a Unity package or library, or when one of these is mentioned.
---

# Tools and libraries for Unity

**Default: add nothing.** Unity 6 and a few lines of code cover most needs. Add a library when you see its sign, and not because a video shows it.

## Choose by need

| Need | First use | Add this when… | Library | Details |
| --- | --- | --- | --- | --- |
| Connect the parts of the game | One start-up script | …that script is hard to change, although it is split into functions | **Reflex** or VContainer | [Code](references/code-libraries.md#reflex) |
| Wait, load, do things in sequence | `Awaitable` | …you need "wait for all", "first of", or a window that shows forgotten waits | **UniTask** | [Code](references/code-libraries.md#unitask) |
| React to changing values in the UI | Events, or read and compare | …conditions combine several inputs and time | **R3** | [Code](references/code-libraries.md#r3) |
| Keep a list on the screen up to date | Compare IDs, about 20 lines | …you have several long lists with filter or sorting | **ObservableCollections** | [Code](references/code-libraries.md#observablecollections) |
| Queries without garbage | A loop | …the profiler shows LINQ, and a loop would be hard to read | **ZLinq** | [Code](references/code-libraries.md#zlinq) |
| Read JSON | **Newtonsoft.Json** from Unity | It is the default of [unity-config-files](../unity-config-files/SKILL.md) | | [Unity](references/official-unity.md#newtonsoftjson) |
| Move, fade and scale with easing | A few lines | …you have many animations or sequences | **PrimeTween** | [Display](references/display-and-editor.md#primetween) |
| Control character animation from code | Unity's Animator | …the Animator graph has become a web | **Animancer** | [Display](references/display-and-editor.md#animancer) |
| Replace a part in a test | A small hand-written class | …an interface is large, or you check calls | **NSubstitute** | [Code](references/code-libraries.md#nsubstitute) |
| Nicer inspector | Unity's own attributes | …people really work in the inspector each day | **Alchemy**, or Odin (paid) | [Display](references/display-and-editor.md#alchemy) |
| See code changes without a restart | Play mode without domain reload | …waiting for the compiler still costs much time each day | **Hot Reload** (paid) | [Display](references/display-and-editor.md#hot-reload) |
| Tests, builds, agents | [unity-testing-and-ci](../unity-testing-and-ci/SKILL.md) | | **Unity CLI** | [Unity](references/official-unity.md#unity-cli) |

Other packages from the videos, with their status and what to use instead: [from the videos](references/from-the-videos.md).

## Rules

1. **None of them in the game rules.** `Game.Rules` uses plain C# only. Libraries live in the display, the start-up and the tests. Tweens, async waits and
   observable values keep data in their own objects, so a snapshot would miss it.
2. **If the project already uses one, stay with it.** Two tween libraries or two DI frameworks are worse than the second-best one.
3. **Ask before you add one.** Name the sign that you saw, the simpler way, the licence and the price. The user decides.
4. **Write down an exact version.** For a Git address, add the tag: `…git?path=…#14.5.0`. Without it, each computer can get another version. Look up the
   current release first, because the versions here were checked on 25 December 2026.
5. **Read the licence.** "Free" does not always mean "may be passed on". No licence file means that you may not use the code in your game.
6. **Read the linked documentation for the installed version** before you write code. Don't rely on memory: several of these libraries changed their API in the last years.
7. **Test in a real build with IL2CPP** soon after adding something that uses reflection, such as DI, JSON or fakes.
8. **Hide it behind a small class of your own** if many files would use it and it could be replaced one day. Not for UniTask or R3, because their types are everywhere by design.

## Install

| Source | How |
| --- | --- |
| Unity package | Package Manager, *Install package by name*, or a line in `Packages/manifest.json` |
| Git address | Package Manager, *Install package from git URL*. Git must be installed. CI needs access to it, too |
| [OpenUPM](https://openupm.com/) | `openupm install <name>` |
| NuGet | [NuGetForUnity](references/code-libraries.md#nugetforunity). Libraries for plain C# live there |
| Asset Store | Package Manager, *My Assets*. The files are copied into the project |

After the installation: add the module to the `.asmdef` of the code that uses it, compile, run the tests, make a commit that contains only this change.

## Remove one

Search for its `using` line. If it is used in a few places only, replace it with a few lines of code, and delete the package. Fewer dependencies make each Unity update easier.
