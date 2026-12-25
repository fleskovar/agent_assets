# Movement and collision without the engine

Most games need three checks: "do these overlap?", "push this out of the wall" and "did this fast thing pass through that?".
Use circles for things that move and boxes for walls. Draw any shape you like on top.

```csharp
public static class Shapes
{
    public static bool Touch(SimVector a, float radiusA, SimVector b, float radiusB)
    {
        float reach = radiusA + radiusB;
        return (a - b).LengthSquared <= reach * reach;      // no square root needed
    }

    /// <summary>Moves a circle out of a box. Call it after the movement, for each wall nearby.</summary>
    public static SimVector PushOut(SimVector p, float radius, SimVector min, SimVector max)
    {
        var nearest = new SimVector(Math.Clamp(p.X, min.X, max.X), Math.Clamp(p.Y, min.Y, max.Y));
        var away = p - nearest;
        float distanceSquared = away.LengthSquared;
        if (distanceSquared >= radius * radius) return p;
        if (distanceSquared > 0) return nearest + away * (radius / MathF.Sqrt(distanceSquared));

        // The centre is inside the box. Leave by the nearest side.
        float left = p.X - min.X, right = max.X - p.X, down = p.Y - min.Y, up = max.Y - p.Y;
        float least = Math.Min(Math.Min(left, right), Math.Min(down, up));
        if (least == left) return new SimVector(min.X - radius, p.Y);
        if (least == right) return new SimVector(max.X + radius, p.Y);
        return least == down ? new SimVector(p.X, min.Y - radius) : new SimVector(p.X, max.Y + radius);
    }

    /// <summary>
    /// Does something that moves by "move" in this tick come within "reach" of the target, and when (0 to 1)?
    /// If the target moves too, subtract its movement from "move".
    /// </summary>
    public static bool Sweep(SimVector from, SimVector move, SimVector target, float reach, out float when)
    {
        when = 0;
        var gap = from - target;
        float c = gap.LengthSquared - reach * reach;
        if (c <= 0) return true;                            // already touching
        float a = move.LengthSquared;
        float b = gap.X * move.X + gap.Y * move.Y;
        if (a == 0 || b >= 0) return false;                 // not moving, or moving away
        float d = b * b - a * c;
        if (d < 0) return false;                            // passes beside it
        when = (-b - MathF.Sqrt(d)) / a;
        return when <= 1;
    }
}
```

## Which check to use

| Situation | Check |
| --- | --- |
| Melee range, explosions, pickups | `Touch` |
| Walls and obstacles | Move, then `PushOut` |
| Bullets, dashes, anything that moves further than its own size in one tick | `Sweep`. `Touch` alone lets it jump over the target |
| "Can A see B?" | `Sweep` from A to B against round obstacles, with a reach equal to their radius |
| Several targets on the path of a bullet | Take the smallest `when`. If equal, take the lowest ID |

## Practical points

- **Movement style:** acceleration, friction and jumps are a few lines with a speed in the state. Write them for the feel that you
  want. Copying the behaviour of a physics engine is more work and gives you less control.
- **A move faster than a wall is thick** passes through it with `PushOut` alone. Split the move into smaller parts.
- **Many units:** comparing each unit with each other unit is fine for some tens of units. For hundreds, put them in a grid
  first and compare only neighbours. Build the grid again each tick, so that it is not part of the state.
- **Levels:** place walls in the engine's editor if you like, then export them as plain boxes and circles. The rules load that data.
- **Height:** many 3D games need only a flat position plus one height value. Add a third axis only if the rules use it.
- **Path finding:** A* on a grid of the rules works well with rollback. Break ties by a fixed order. The navigation of the engine is
  for display-only characters.
- **The display may use physics** for debris, ragdolls and cloth: anything that can't change the outcome.
