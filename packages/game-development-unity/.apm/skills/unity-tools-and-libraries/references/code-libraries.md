# Code libraries

Versions were checked on 25 December 2026. Look at the release page before you install.

## Reflex

**What:** dependency injection. You register the services in one place, and Reflex hands them to the classes that ask for them.
**Docs:** [README](https://github.com/gustavopsantos/Reflex). MIT, 14.5.0, Unity 2021 or newer.

- **Use it when** the start-up script is hard to change even after you split it into functions, or when many scenes need different sets of services.
- **Not when** you have one scene and ten services. A start-up script shows all connections on one page, and errors appear at compile time.
- **Never for the rules.** They get everything as arguments of `Step`.

**Install** from Git: `https://github.com/gustavopsantos/reflex.git?path=/Assets/Reflex/#14.5.0`, or `openupm install com.gustavopsantos.reflex`.

```csharp
// Sketch: needs Reflex
public sealed class GameInstaller : MonoBehaviour, IInstaller
{
    public void InstallBindings(ContainerBuilder builder)
    {
        builder.RegisterValue(new SaveStore(Application.persistentDataPath));
    }
}

public sealed class SaveButton : MonoBehaviour
{
    [Inject] private readonly SaveStore _saves;
}
```

**Set up:** services for the entire game go into a `RootScope` prefab, which `ReflexSettings` in `Assets/Resources` names. Services for one scene go into a `ContainerScope` in that scene.

**Traps**

- A scene without `ContainerScope` gets nothing injected, and the fields stay empty.
- Don't rely on injected services in `OnDestroy`. The container may already be gone.
- For IL2CPP, read *Scripting Restrictions* in the README.
- Pass services to plain classes through the constructor. Use `[Inject]` only in MonoBehaviours.
- Don't ask the container for services in the middle of the code. That hides what a class needs.
- The speed comparisons in the README are the project's own measurements. For a start-up step they hardly matter.

**Alternative:** [VContainer](https://vcontainer.hadashikick.jp/), MIT, 1.20.0. It does the same job, has more documentation, and can run plain C# classes in the game loop. Choose the one that
your team knows. Reflex is smaller.

**Seen in:** [video](https://www.youtube.com/watch?v=6bJmEnpxVoI)

## UniTask

**What:** `async`/`await` for Unity with almost no garbage. **Docs:** [README](https://github.com/Cysharp/UniTask). MIT, 2.5.12.

- **Use it when** you need to wait for several things, take the first one, set a time limit, or find waits that never end.
- **Not when** `Awaitable` is enough: next frame, some seconds, a scene. See [waiting and loading](../../unity-presentation/references/waiting-and-loading.md).

**Install** from Git: `https://github.com/Cysharp/UniTask.git?path=src/UniTask/Assets/Plugins/UniTask#2.5.12`.

```csharp
// Sketch: needs UniTask
using Cysharp.Threading.Tasks;

public async UniTask LoadMatch(CancellationToken token)
{
    await UniTask.WhenAll(LoadScene(token), LoadSounds(token));
}

private void Start() => LoadMatch(destroyCancellationToken).Forget();   // Forget: errors are still logged
```

**Traps:** never await the same UniTask twice. Pass the token through all levels. `WhenAny` doesn't stop the others. Look for forgotten waits in *Window > UniTask Tracker*, and switch
the tracking off afterwards, because it is slow.

**Seen in:** [video](https://www.youtube.com/watch?v=OlNJ2GkaPTE)

## R3

**What:** reactive programming. Events and values become streams that you filter, combine and time. **Docs:** [README](https://github.com/Cysharp/R3). MIT, 1.3.1.

- **Use it when** the UI depends on combinations and time: "active if A and B", "double click", "search 300 ms after the last key".
- **Not when** plain events do the job. Without its operators, it is only a larger event. Somebody must also learn its vocabulary.

**Install:** the package `R3` with [NuGetForUnity](#nugetforunity), then the Unity part from Git: `https://github.com/Cysharp/R3.git?path=src/R3.Unity/Assets/R3.Unity#1.3.1`.

```csharp
// Sketch: needs R3
using R3;

public sealed class BuyButton : MonoBehaviour
{
    [SerializeField] private UnityEngine.UI.Button _button;

    public void Bind(ReactiveProperty<int> gold, ReactiveProperty<int> price)
    {
        gold.CombineLatest(price, (g, p) => g >= p)
            .Subscribe(enough => _button.interactable = enough)
            .AddTo(this);                                          // ends together with this object
    }
}
```

**Traps:** a subscription without an end is a leak, so always use `AddTo`. The `ObservableTracker` window shows open ones. If Unity reports conflicts between library versions, switch off
*Assembly Version Validation* in the player settings, as the README says. Unity 7 needs an extra step from the README.

**Seen in:** [video](https://www.youtube.com/watch?v=xaP-EPP7n2Q)

## ObservableCollections

**What:** lists that report each change, and a *view* that makes one screen object for each entry. **Docs:** [README](https://github.com/Cysharp/ObservableCollections). MIT, 3.3.4.

- **Use it when** the display has long lists that change often, with filter or sorting: inventory, chat, friends.
- **Not** for the game state, because the list holds listeners and can't be copied as a snapshot. **Not** for short lists that you can build again.

**Install** with NuGetForUnity: `ObservableCollections`, and `ObservableCollections.R3` if you use R3.
**First use:** make an `ObservableList<T>`, call `CreateView` with a function that makes the object for an entry, and react to changes of the view.
**Traps:** dispose the view. Remove the screen object yourself when an entry goes away, or give it back to a pool.

**Seen in:** [video, from 4:57](https://www.youtube.com/watch?v=4mcxY6rYosE&t=297s)

## ZLinq

**What:** LINQ with very little garbage. **Docs:** [README](https://github.com/Cysharp/ZLinq). MIT, 1.6.1.

- **Use it when** the profiler shows LINQ in code that runs often, and a loop would be much harder to read.
- **Not when** a loop of five lines does it. `clean-code-csharp` prefers the loop in hot code.

**Install:** `ZLinq` with NuGetForUnity, then the Unity part from Git: `https://github.com/Cysharp/ZLinq.git?path=src/ZLinq.Unity/Assets/ZLinq.Unity#1.6.1`.
**First use:** put `.AsValueEnumerable()` before the query: `enemies.AsValueEnumerable().Where(e => e.IsVisible).Count()`.
**Traps:** `ToArray()` still creates an array. The result can't be passed on as `IEnumerable<T>`. For long chains and very small lists it can be slower than LINQ, so measure.

**Seen in:** [video](https://www.youtube.com/watch?v=gX5nD2LeAvQ)

## NuGetForUnity

**What:** installs C# libraries from NuGet into a Unity project. **Docs:** [README](https://github.com/GlitchEnzo/NuGetForUnity). MIT, 4.5.0.

- **Use it when** a library that you need exists only on NuGet, such as R3 or ZLinq.
- **Not** for a library that is also a Unity package.

**Install** from Git: `https://github.com/GlitchEnzo/NuGetForUnity.git?path=/src/NuGetForUnity#v4.5.0`. Then use the menu *NuGet > Manage NuGet Packages*.
**Traps:** put `packages.config` into Git. A fresh copy of the project and CI must restore the packages with the command-line tool of NuGetForUnity **before** Unity opens. Many NuGet libraries don't work
in Unity: look for .NET Standard 2.1 or 2.0, and test with IL2CPP.

## NSubstitute

**What:** makes stand-ins for interfaces in tests. **Docs:** [getting started](https://nsubstitute.github.io/help/getting-started/). BSD, 6.2.0.

- **Use it when** an interface has many members, or when you must check that a call happened.
- **Not when** a hand-written class of five lines does it. The compiler checks that class, and `testing-csharp` prefers it. The game rules need neither: they have only data.

**Install** with NuGetForUnity, and refer to it only in test modules. This way is not tested in Unity here. The Unity package that the
[video](https://www.youtube.com/watch?v=Wh27sG0DXzU) uses is archived since 2023.
**First use:** `var store = Substitute.For<ISaveStore>(); store.Exists("slot1").Returns(true);`
**Traps:** it creates code at run time, so use it in the editor only and not in tests on a device.
