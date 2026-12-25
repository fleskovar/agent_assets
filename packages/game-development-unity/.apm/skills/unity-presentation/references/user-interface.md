# User interface

## Three ways to keep a screen up to date

| Way | Use it for | Cost |
| --- | --- | --- |
| **Read and compare** in each frame, and write only after a change | HUD: health, ammunition, timer | A few lines for each value. Works with undo and rollback without extra work |
| **Data binding** of UI Toolkit | Forms, settings, details of a selected item | Setup, and by default it checks in each frame |
| **Reactive values** (R3) | Conditions that depend on several inputs and on time | A library and its own vocabulary |

Start with the first one. It is boring, short and always right.

## Data binding in UI Toolkit

Connect the fields in the UI Builder, and set only the data source in code. When another item is selected, change the data source, not each label.

- By default, a binding looks at its source in each frame, and simple numbers create garbage. If the profiler shows it, let the source report real changes with
  `INotifyBindablePropertyChanged`, and give a version with `IDataSourceViewHashProvider`.
- Bind to a small class made for the window, not to the game state. The window then doesn't break when the state changes.
- Don't bind an input field directly to the state. An input becomes a command.

## Lists: inventory, party, quest log

A short list can be built again whenever it changes. A long or frequently changed list should add and remove only the entries that differ.

1. Compare the IDs that are shown with those in the state.
2. Remove views without an ID, add views for new IDs, update the rest.

This is about 20 lines and works after an undo. [ObservableCollections](https://github.com/Cysharp/ObservableCollections) does the same for you: a list that reports its changes, and a *view* that turns
each entry into an object on the screen. It is good for data of the display, such as chat or a friends list. Don't put such a list into the game state, because it holds listeners and can't be
copied as a snapshot.

## Split a window when it gets complicated

| Part | Knows | Test |
| --- | --- | --- |
| **View**: MonoBehaviour or UXML | Labels, buttons, animation | By looking at it |
| **Presenter**: plain C# | What to show, when a button is active, which command a click sends | In the editor, without a scene |
| **Data** | Game state | Tests of the rules |

For a window with two labels, one class is enough. Split when you want to test a decision such as "the button is active only if…".

**More:** [UI Toolkit](https://docs.unity3d.com/6000.3/Documentation/Manual/UIElements.html), [R3](https://github.com/Cysharp/R3), and
[unity-tools-and-libraries](../../unity-tools-and-libraries/SKILL.md) for installation.
**Seen in:** [binding](https://www.youtube.com/watch?v=Fy88eYKGed0), [MVC and MVP](https://www.youtube.com/watch?v=v2c589RaiwY),
[observable collections](https://www.youtube.com/watch?v=4mcxY6rYosE&t=297s), [R3](https://www.youtube.com/watch?v=xaP-EPP7n2Q)
