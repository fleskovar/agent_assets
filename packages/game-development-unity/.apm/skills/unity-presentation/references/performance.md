# Performance of the display

**Measure first**, in a build and on the weakest device that you support. Use the Profiler for time and for garbage ("GC Alloc"). Change one thing, then measure again.

| You see | Try, in this order |
| --- | --- |
| Garbage in each frame | Text built again without a change, LINQ in `Update`, functions that capture variables, new lists. Then pooling |
| A pause when many effects start | A pool that is filled during loading |
| Much time in `Update` of distant objects | `CullingGroup`: switch them off |
| Much time in the rules, not in the display | Fewer or cheaper ticks. See `game-simulation-core` |
| Much time in rendering | Fewer materials and draw calls. Not a topic of this skill |

## Pooling

```csharp
using UnityEngine.Pool;

public sealed class EffectPool
{
    private readonly ObjectPool<ParticleSystem> _pool;

    public EffectPool(ParticleSystem prefab, Transform parent)
    {
        _pool = new ObjectPool<ParticleSystem>(
            createFunc: () => UnityEngine.Object.Instantiate(prefab, parent),
            actionOnGet: e => e.gameObject.SetActive(true),
            actionOnRelease: e => { e.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear); e.gameObject.SetActive(false); },
            actionOnDestroy: e => { if (e != null) UnityEngine.Object.Destroy(e.gameObject); },
            defaultCapacity: 16, maxSize: 128);
    }

    public ParticleSystem Play(Vector3 position)
    {
        var effect = _pool.Get();
        effect.transform.position = position;
        effect.Play(true);
        return effect;
    }

    public void Release(ParticleSystem effect) => _pool.Release(effect);
}
```

- **Reset everything** that the last user changed: colour, size, parent, listeners, running tweens. Most pooling bugs are leftovers.
- **Release exactly once.** The pool can report a second release in the editor.
- **`maxSize` is not a limit for active objects.** It says how many unused ones are kept.
- Pool objects of the display. Units in the rules are entries in an array and need no pool.

## CullingGroup

Unity tells you when a sphere becomes visible, or when its distance passes a limit. You don't have to ask in each frame. Use it to switch off animation, effects or scripts of
things that nobody sees. Never use it to stop *rules*, because each player has another camera.

Create it, give it the camera and an array of spheres, react to `onStateChanged`, move the spheres when the objects move, and call `Dispose` at the end.
See the [manual page](https://docs.unity3d.com/6000.3/Documentation/Manual/CullingGroupAPI.html).

## Only after measuring

| Tool | For |
| --- | --- |
| [ZLinq](https://github.com/Cysharp/ZLinq) | LINQ-like queries in hot code with very little garbage. A plain loop does the same without a library |
| [Burst](https://docs.unity3d.com/Packages/com.unity.burst@1.8/manual/index.html) and jobs | Thousands of equal calculations in the display. In the rules, results can differ between machines, so test it |
| Manual memory blocks | Very deep trees that are calculated often. Rarely needed, and mistakes crash the program |

**Seen in:** [pooling](https://www.youtube.com/watch?v=qHn4sschAro), [CullingGroup](https://www.youtube.com/watch?v=eYM3Wv3R6uA),
[ZLinq](https://www.youtube.com/watch?v=gX5nD2LeAvQ), [memory arenas](https://www.youtube.com/watch?v=qIJxPAJ3R-I), [benchmarks](https://www.youtube.com/watch?v=yIRBO7xQ43o)
