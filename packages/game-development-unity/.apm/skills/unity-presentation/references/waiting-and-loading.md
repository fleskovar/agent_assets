# Waiting and loading

**Only for the display and for loading.** The rules never wait. They have a tick number for "ready at".

| | Coroutine | `Awaitable` | UniTask |
| --- | --- | --- | --- |
| Needs an installation | No | No, part of Unity 6 | Yes, free |
| Can return a result and catch errors | No | Yes | Yes |
| Stops with its object | By itself | Only if you pass a token | Only if you pass a token |
| Wait for all, wait for the first one, time limit | By hand | By hand | Included |
| Window that shows forgotten waits | No | No | Yes |

**Default: `Awaitable`.** Use a coroutine for a short sequence in one object, if the project already does. Add UniTask when you need "wait for all", "first of" or its tracking window.
Its author recommends it over `Awaitable` for games in general. In a small project, avoid the extra dependency.

```csharp
public sealed class Fader : MonoBehaviour
{
    [SerializeField] private CanvasGroup _group;

    public async Awaitable FadeTo(float target, float seconds, CancellationToken token)
    {
        float from = _group.alpha;
        for (float t = 0; t < seconds; t += Time.unscaledDeltaTime)
        {
            _group.alpha = Mathf.Lerp(from, target, t / seconds);
            await Awaitable.NextFrameAsync(token);     // throws OperationCanceledException when it is cancelled
        }
        _group.alpha = target;
    }

    private async void Start()                         // async void only at the outermost level, with a catch
    {
        try { await FadeTo(0, 0.5f, destroyCancellationToken); }
        catch (OperationCanceledException) { }         // the object is gone, so there is nothing to do
        catch (Exception e) { Debug.LogException(e, this); }
    }
}
```

## Rules

1. **Always pass a token**, through all levels. `destroyCancellationToken` of a MonoBehaviour is cancelled when the object is destroyed.
   Without it, the code continues and touches a destroyed object.
2. **Cancelling is a request.** Code that doesn't look at the token runs on.
3. **Never await the same `Awaitable` or `UniTask` twice.** They are reused.
4. **"The first one wins" doesn't stop the others.** Cancel them yourself.
5. **`async void` only at the outermost level**, and with a `catch`. Otherwise use a return type, so that the caller sees errors.
6. **Unity objects only on the main thread.** Do heavy work after `await Awaitable.BackgroundThreadAsync()`, and return with `await Awaitable.MainThreadAsync()`.
7. **A new fade replaces the old one.** Cancel the old one first, or both change the same value.

## Loading screen

1. Show the screen and wait one frame, so that it is visible.
2. Load the config first. If it is bad, stop here with the message.
3. Load the scene and assets. Show the real progress if you have it.
4. Create the match and the views, wait one frame, then hide the screen.
5. Start the runner last. Otherwise the match runs behind the loading screen.

Online, tell the server that you are ready, and start at an agreed tick.

**More:** [Awaitable](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/Awaitable.html), [UniTask](https://github.com/Cysharp/UniTask)
