# Deterministic Simulation for Rollback Netcode: Concepts and Reference Design

> **Audience:** a development team that builds a deterministic, rollback-safe
> game simulation from scratch, for more than one game genre. This document
> explains the concepts and proposes a clean C# design. It does not describe
> any existing code base. All type names in it are proposals.

**Contents**

1. The one idea
2. Why rollback netcode needs determinism
3. The rules of a deterministic simulation
4. Simulation and presentation
5. The reference design: subsystems, state components and composed entities
6. Serialisation, snapshots and history
7. The main loop
8. Input: collect, use, record — local, network and replay
9. Rollback netcode: prediction, delay, triggers, reconciliation
10. Verify determinism
11. Generalise to other genres
12. Checklists
13. Glossary
14. Further reading

---

## 1. The one idea

The game is a function.

```
S(t+1) = Step(S(t), I(t))
```

`S(t)` is the complete world state at the start of tick `t`. `I(t)` is the
input of every player for tick `t`. `Step` is the simulation. It reads nothing
else and it writes nothing else.

When this equation is true, two machines that start from the same state and
receive the same inputs compute the same states, tick for tick, bit for bit.
This property is **determinism**.

Every rule in this document exists to keep that equation true. When a rule
looks strange, ask one question: "Which part of the equation does this rule
protect?"

---

## 2. Why rollback netcode needs determinism

### 2.1 The latency problem

In a networked game, the input of a remote player arrives late. On a typical
connection the delay is 3 to 10 ticks at 60 Hz. The game has two choices.

| Strategy | Behaviour | Cost |
|---|---|---|
| **Delay-based lockstep** | Wait for all inputs, then simulate the tick. | Each tick is late by the network delay. The controls feel slow. |
| **Rollback** | Guess the remote input and simulate now. When the real input arrives and the guess was wrong, go back and simulate again with the real input. | The game must save, restore and re-simulate the world many times each second. |

Rollback gives local controls little or no added latency. Fighting games and
other action games use it for that reason. Lockstep is simpler and suits games
with very large worlds (section 11).

Both strategies send **only input** over the network, never the world state.
Both strategies therefore need determinism: each peer computes the world on its
own, and the results must agree.

### 2.2 What rollback asks of the simulation

A rollback has three steps. Each step puts one demand on the simulation.

```mermaid
flowchart LR
    S["1. SAVE<br/>snapshot of tick t"] --> R["2. RESTORE<br/>put tick t back"]
    R --> X["3. RE-SIMULATE<br/>t .. now, with corrected input"]
```

| Step | Demand | Rule that meets it |
|---|---|---|
| Save | The complete world must be cheap to copy. | All mutable state lives in value-type components (rule 1). |
| Restore | A copy must bring back the *complete* world. Nothing may hide outside it. | No hidden state (rules 1 and 7). |
| Re-simulate | A replayed tick must give the same result as the original tick, when the input is the same. | `Step` is pure and ordered (rules 2, 3 and 4). |

If a re-simulation differs from the original by one bit, the peers
**desynchronise**. The error grows each tick. After a few seconds the players
see two different games. A desync is almost never visible at the moment it
starts. The design must prevent it by construction, not by debugging.

### 2.3 Determinism gives more than netcode

The same property gives these features at little extra cost:

- **Replays.** Store the input stream, not the world. Feed it back to get the session again.
- **Regression tests from play.** A recorded session is a test. Replay it and fail on any difference.
- **Save and load.** A serialised snapshot is a save file.
- **Late join and resynchronisation.** Send one snapshot, then send input.
- **A debug timeline.** Go to any past tick, step one tick, step back.
- **Bug reproduction.** A bug report that contains the recording reproduces the bug every time.

---

## 3. The rules of a deterministic simulation

The C# compiler enforces few of these rules. One mistake in one subsystem breaks
rollback for the whole game. Section 10 lists the tests that catch mistakes.

### Rule 1 — All mutable state is data

All state that changes during play lives in plain value-type structs: the
**state components**. Nothing else in the simulation changes during a tick.

- Subsystem classes (the logic) have **no mutable instance fields**. They hold
  references to immutable configuration and to per-tick scratch buffers only.
- Entity classes are **containers** for components. They hold no other mutable data.
- A component contains values only: numbers, booleans, enums, entity ids and
  ids of static definitions. It contains **no references** (no `string`, no
  array, no `List<T>`, no class instance). A snapshot copies a reference, not
  the object behind it, so a later tick changes the "saved" copy.

**Why:** a snapshot is "serialise every component". A rollback is "deserialise
every component". Anything that is not in a component is not saved and is not
restored.

### Rule 2 — The step is a pure function

Inside a tick, the simulation reads only its state, its input and immutable
configuration.

| Forbidden in a tick | Use instead |
|---|---|
| The engine's clocks (`Time`, `Stopwatch`, `DateTime`) | The fixed tick duration and the tick counter. |
| `System.Random`, the engine's random API, `Guid.NewGuid` | A small seeded generator (for example xorshift) whose seed lives in the state. |
| Engine transforms, animators, rigid bodies, the engine's physics | Components and the simulation's own collision code. |
| Logging in a hot path | Diagnostic events written as data. |
| Singletons, static mutable fields, global lookups | Dependencies injected at construction, read-only during the tick. |
| Threads, `async`, timers, coroutines | Nothing. The step is single-threaded and synchronous. |
| Files, sockets, devices | The input log. It is the only door into the simulation. |

**Why:** each item in the left column is a value that differs between two runs
or two machines.

### Rule 3 — Time is a tick counter

The simulation runs at a fixed rate, for example 60 Hz. Time in the simulation
is an integer tick count. Durations are tick counts ("invulnerable for 30
ticks"). The display frame rate has no effect on the simulation. The host
engine calls the step from a fixed-rate callback, as many times as necessary to
catch up with real time.

**Why:** a variable time step gives different results for different frame
rates, and two machines never have the same frame rate.

### Rule 4 — Order is explicit

- Subsystems run in a fixed, documented order.
- Inside a subsystem, entities are processed in ascending entity-id order.
- Pairs (attacker, target) are processed in a fixed order of the two ids.
- Never iterate over a `Dictionary` or a `HashSet` to produce simulation
  results. Their order is an implementation detail and can change.
- Never use an unstable sort on simulation data. Break every tie with the entity id.

**Why:** "A hits B, then B hits A" and "B hits A, then A hits B" are two
different games. The order must be the same on every machine and in every replay.

### Rule 5 — Side effects are data, and the presentation only reads

The simulation does not play sounds, start animations or create engine
objects. It writes requests into data: an animation id plus a tick playhead in
a component, a spawn request in a per-tick queue, a "hit happened" event for
the presentation. The presentation reads the state and draws it. **It never
writes back into the simulation.**

### Rule 6 — Input is the only door, and it is recorded

The simulation reads input only from the input log, by tick number. The log
holds one compact value per player per tick. Recordings, network packets and
save files carry that log. Section 8 describes it in full.

### Rule 7 — No memory between ticks outside the state

A cache that survives from one tick to the next is hidden state. A rollback
restores the components but not the cache, so the cache now describes a future
that did not happen.

A cache that lives **inside** one tick is permitted, if the tick clears it at
its start. Examples: a spatial grid rebuilt each tick, a per-tick event queue.

### Rule 8 — What changes over time on screen comes from the simulation

A dust puff, a hit flash or a status icon that animates over time must derive
its progress from simulation state (for example "spawned at tick 1200, now tick
1212"). If it ran on the engine's clock, a rollback could not reach it: the
effect from the wrong timeline stays on screen. Short-lived cosmetic effects
can be small simulation entities for this reason.

### Rule 9 — All peers run the same configuration and the same code

Static data (move tables, item catalogues, level geometry) is part of `Step`.
Two peers with different data compute different games. Exchange a hash of the
configuration and of the build version in the session handshake, and refuse a
session on a mismatch.

---

## 4. Simulation and presentation

The game has two worlds. Data goes in one direction only.

```mermaid
flowchart TB
    subgraph SIM["SIMULATION · fixed rate · deterministic"]
        IN[("Input log")] --> SYS["Subsystems<br/>(stateless logic)"]
        SYS <--> COMP["State components<br/>(composed into entities)"]
        CFG["Immutable configuration"] --> SYS
        COMP --> HIST[("Snapshot history")]
    end
    subgraph VIEW["PRESENTATION · display rate · not deterministic"]
        R["Renderers, animation"]
        A["Audio, VFX"]
        U["UI, camera"]
    end
    COMP -->|"read only"| R
    COMP -->|"read only"| U
    SYS -->|"presentation events"| A
    VIEW -.->|"never"| SIM
```

| Property | Simulation | Presentation |
|---|---|---|
| Rate | Fixed (for example 60 Hz) | Display rate |
| Deterministic | Yes | No |
| Rolled back | Yes | No. It shows whatever the simulation holds now. |
| Owns | Components, input log, history | Engine objects, meshes, sounds, UI |
| Reads the other side | No | Yes, read only |

Two consequences:

- **Headless test:** delete the whole presentation. The game must still run
  correctly, for example in a test runner or on a server. If it does not, some
  game logic is in the wrong world.
- **Interpolation and smoothing belong to the presentation.** The renderer can
  interpolate between the last two snapshots, and it can smooth the visual jump
  after a rollback. The simulation never sees those values.

---

## 5. The reference design: subsystems, state components and composed entities

### 5.1 The idea

Split the game into **subsystems** by domain: movement, combat, health, stats
and buffs, economy, and so on. Each subsystem has three parts:

| Part | Kind | Content | Mutable? |
|---|---|---|---|
| **State component** | `struct` | The data that the subsystem needs for one entity. Example: `LocomotionState`. | Yes. This is the simulation state. |
| **Capability interface** | `interface` | The contract "this entity takes part in subsystem X". Example: `ILocomotive`. | No. |
| **Subsystem** | `sealed class` | The logic. It processes every entity that has the capability. Example: `LocomotionSystem`. | No mutable fields. |

An **entity** is an id plus a set of components. Its class declares which
capability interfaces it implements, and so which subsystems it takes part in.

```mermaid
flowchart LR
    subgraph Entities
        P["MovingPlatform<br/>Transform + Locomotion"]
        F["Fighter<br/>Transform + Locomotion + Health<br/>+ Stats + Combat"]
        C["Crate<br/>Transform + Health"]
    end
    subgraph Subsystems
        LS["LocomotionSystem<br/>ILocomotive"]
        HS["HealthSystem<br/>IDamageable"]
        CS["CombatSystem<br/>ICombatant"]
    end
    P --> LS
    F --> LS
    F --> HS
    F --> CS
    C --> HS
```

This is composition over inheritance. A moving platform takes part in movement
only. A fighter takes part in movement, health, stats and combat. A destructible
crate takes part in health only. No class hierarchy of "moving things" and
"fighting things" is necessary.

### 5.2 Separate "where" from "how it moves"

Many subsystems need a position, but not all of them move the entity. Put
location in its own small component, and let other capabilities extend it:

| Component | Content | Used by |
|---|---|---|
| `TransformState` | Position, facing | Everything that exists in space |
| `LocomotionState` | Velocity, movement mode, mode timer, movement profile id | Things that move |
| `HealthState` | Current and maximum health, invulnerability timer | Things that can be damaged |
| `StatsState` | Base stats, derived stats of this tick | Things with stats and buffs |
| `CombatState` | Current move id, move frame, hit-stop timer, combo counter | Things that attack |
| `WalletState` | Currency (integer), purchase cooldown | Things that trade |

A static crate has a transform and health, but no locomotion. A moving platform
has a transform and locomotion, but no health.

### 5.3 State components

```csharp
public readonly struct EntityId : IEquatable<EntityId>, IComparable<EntityId>
{
    public readonly int Value;
    public EntityId(int value) { Value = value; }
    public static readonly EntityId None = default;

    public bool Equals(EntityId other) => Value == other.Value;
    public int CompareTo(EntityId other) => Value.CompareTo(other.Value);
    public override bool Equals(object obj) => obj is EntityId o && Equals(o);
    public override int GetHashCode() => Value;
}

public struct LocomotionState : IStateComponent
{
    public FixVec2 Velocity;
    public byte    Mode;          // Grounded, Airborne, ... (an enum stored as a byte)
    public ushort  ModeTicks;     // ticks since Mode changed
    public ushort  ProfileId;     // id of an immutable MovementProfile

    public void Serialize(IStateSerializer s)
    {
        s.Value(ref Velocity);
        s.Value(ref Mode);
        s.Value(ref ModeTicks);
        s.Value(ref ProfileId);
    }
}

public struct HealthState : IStateComponent
{
    public int    Current;
    public int    Max;
    public ushort InvulnerableTicks;

    public void Serialize(IStateSerializer s)
    {
        s.Value(ref Current);
        s.Value(ref Max);
        s.Value(ref InvulnerableTicks);
    }
}
```

Rules for a component:

- Value fields only. Refer to another entity by `EntityId` (target, owner,
  platform under the feet). Refer to static data by id (`ProfileId`, `MoveId`).
- Fixed size. A variable-size collection needs one of two designs:
  - **Fixed capacity inline:** for example eight item slots as eight fields, or
    an inline array. Simple and fast.
  - **Child entities:** one entity per item, with an `Owner` id. Section 5.10
    uses this for buffs.
- Every field appears in `Serialize`. Section 6 explains the method and section
  10 gives the test that proves it.
- Use integers or fixed-point numbers for money, scores and counters. Use
  fixed-point for positions if peers can run on different CPU families
  (section 11.4). `FixVec2` above is such a fixed-point type.

### 5.4 Capability interfaces and "multiple inheritance"

C# allows one base class but many interfaces, and an interface can extend
several other interfaces. Use that to express **requirements between
subsystems**:

```csharp
public interface IEntity      { EntityId Id { get; } }

public interface ISpatial     : IEntity   { ref TransformState  Transform  { get; } }
public interface ILocomotive  : ISpatial  { ref LocomotionState Locomotion { get; } }
public interface IDamageable  : ISpatial  { ref HealthState     Health     { get; } }
public interface IStatHolder  : IEntity   { ref StatsState      Stats      { get; } }

// "Knockback needs something that moves and something that takes damage."
public interface IKnockable   : ILocomotive, IDamageable { }

// "To fight, an entity must move, take damage and have stats."
public interface ICombatant   : IKnockable, IStatHolder  { ref CombatState Combat { get; } }

public interface ITrader      : IEntity   { ref WalletState     Wallet     { get; } }
public interface IInputDriven : IEntity   { int PlayerSlot { get; } }
```

```mermaid
classDiagram
    IEntity <|-- ISpatial
    IEntity <|-- IStatHolder
    ISpatial <|-- ILocomotive
    ISpatial <|-- IDamageable
    ILocomotive <|-- IKnockable
    IDamageable <|-- IKnockable
    IKnockable <|-- ICombatant
    IStatHolder <|-- ICombatant
```

What this gives:

- **The compiler enforces the requirements.** A class that declares
  `ICombatant` does not compile until it supplies `Transform`, `Locomotion`,
  `Health`, `Stats` and `Combat`.
- **A subsystem can use the whole contract.** `CombatSystem` processes
  `ICombatant`s, so it reads `Transform` and `Locomotion` and writes `Health`
  with no casts.
- **The diamond is harmless.** `ISpatial` is reached through both `ILocomotive`
  and `IDamageable`. Interfaces carry no data, so the class implements
  `Transform` once.
- **`ref` returns give direct access to the struct.** `ref LocomotionState
  Locomotion { get; }` lets a subsystem change the component in place, with no
  copy and no boxing.

Three rules keep the interfaces clean:

1. **Interfaces expose state, not behaviour.** No logic in interfaces, and no
   default interface methods with logic. Logic belongs to subsystems. Then a
   rule exists in one place only.
2. **C# interfaces are nominal.** A class that implements `ILocomotive` and
   `IDamageable` does **not** implement `IKnockable` automatically. If a
   requirement combination matters to a subsystem, give it a named interface,
   and make the larger capabilities extend it (as `ICombatant : IKnockable`).
3. **For a one-off combination, use a generic constraint** instead of a new
   interface. The constraint is structural:

   ```csharp
   static void PushApart<T>(T a, T b) where T : ILocomotive, IDamageable { ... }
   ```

### 5.5 Entities: containers that compose components

The entity base class keeps an ordered list of its component slots. That list
is the **Composite**: one call serialises every component of the entity, so a
component cannot be left out of a snapshot.

```csharp
public interface IStateComponent
{
    void Serialize(IStateSerializer s);
}

public interface IComponentSlot
{
    void Serialize(IStateSerializer s);
}

public sealed class Slot<T> : IComponentSlot where T : struct, IStateComponent
{
    public T Value;
    // Constrained call on a struct field: no boxing, and the change stays in the field.
    public void Serialize(IStateSerializer s) => Value.Serialize(s);
}

public abstract class Entity : IEntity
{
    private readonly List<IComponentSlot> _slots = new List<IComponentSlot>();

    protected Entity(EntityId id) { Id = id; }

    public EntityId Id { get; }
    public abstract ArchetypeId Archetype { get; }

    // Call only from the constructor. The order of the calls is the order in the snapshot.
    protected Slot<T> Add<T>() where T : struct, IStateComponent
    {
        var slot = new Slot<T>();
        _slots.Add(slot);
        return slot;
    }

    public void Serialize(IStateSerializer s)
    {
        for (int i = 0; i < _slots.Count; i++)
            _slots[i].Serialize(s);
    }
}
```

Concrete entities ("archetypes") declare their capabilities and their slots:

```csharp
public sealed class MovingPlatform : Entity, ILocomotive
{
    private readonly Slot<TransformState>  _transform;
    private readonly Slot<LocomotionState> _locomotion;

    public MovingPlatform(EntityId id) : base(id)
    {
        _transform  = Add<TransformState>();
        _locomotion = Add<LocomotionState>();
    }

    public override ArchetypeId Archetype => Archetypes.MovingPlatform;
    public ref TransformState  Transform  => ref _transform.Value;
    public ref LocomotionState Locomotion => ref _locomotion.Value;
}

public sealed class Fighter : Entity, ICombatant, ITrader, IInputDriven
{
    private readonly Slot<TransformState>  _transform;
    private readonly Slot<LocomotionState> _locomotion;
    private readonly Slot<HealthState>     _health;
    private readonly Slot<StatsState>      _stats;
    private readonly Slot<CombatState>     _combat;
    private readonly Slot<WalletState>     _wallet;

    public Fighter(EntityId id, int playerSlot) : base(id)
    {
        PlayerSlot  = playerSlot;
        _transform  = Add<TransformState>();
        _locomotion = Add<LocomotionState>();
        _health     = Add<HealthState>();
        _stats      = Add<StatsState>();
        _combat     = Add<CombatState>();
        _wallet     = Add<WalletState>();
    }

    public override ArchetypeId Archetype => Archetypes.Fighter;
    public int PlayerSlot { get; }   // set once at construction: configuration, not state

    public ref TransformState  Transform  => ref _transform.Value;
    public ref LocomotionState Locomotion => ref _locomotion.Value;
    public ref HealthState     Health     => ref _health.Value;
    public ref StatsState      Stats      => ref _stats.Value;
    public ref CombatState     Combat     => ref _combat.Value;
    public ref WalletState     Wallet     => ref _wallet.Value;
}
```

The only fields on an entity class are `readonly` slot references and
immutable configuration that is fixed at construction. A reflection test can
enforce this (section 10).

**Static composition, on purpose.** An archetype has a fixed set of components.
The type system then knows which subsystems an entity takes part in. Do not add
or remove components at runtime. When a feature comes and goes (a status
effect, a carried item), make it a separate entity that refers to its owner by
id. Dynamic components would need presence flags in the snapshot and a runtime
check in every subsystem.

### 5.6 Subsystems: stateless logic in a Template Method

Each subsystem processes all entities with one capability, in id order. The
base class fixes the loop once (**Template Method**). Concrete subsystems
supply the per-entity step.

```csharp
public interface ISimSystem
{
    void TryRegister(IEntity entity);
    void Unregister(EntityId id);
    void Tick(in TickContext ctx);
}

public abstract class SimSystem<TParticipant> : ISimSystem
    where TParticipant : class, IEntity
{
    // Sorted by id. Derived from the set of live entities, so it is not gameplay state.
    private readonly List<TParticipant> _participants = new List<TParticipant>();
    protected IReadOnlyList<TParticipant> Participants => _participants;

    public void TryRegister(IEntity entity)
    {
        if (!(entity is TParticipant p)) return;
        int i = _participants.Count;
        while (i > 0 && _participants[i - 1].Id.CompareTo(p.Id) > 0) i--;
        _participants.Insert(i, p);
    }

    public void Unregister(EntityId id)
    {
        int i = _participants.FindIndex(p => p.Id.Equals(id));
        if (i >= 0) _participants.RemoveAt(i);
    }

    public void Tick(in TickContext ctx)
    {
        BeginTick(ctx);
        for (int i = 0; i < _participants.Count; i++)
        {
            var p = _participants[i];
            if (ctx.World.IsActive(p.Id))
                Step(p, ctx);
        }
        EndTick(ctx);
    }

    protected virtual void BeginTick(in TickContext ctx) { }
    protected abstract void Step(TParticipant participant, in TickContext ctx);
    protected virtual void EndTick(in TickContext ctx) { }
}

public readonly struct TickContext
{
    public readonly int        Tick;
    public readonly Fix        Dt;        // the fixed tick duration
    public readonly World      World;
    public readonly InputView  Input;     // reads the input log by (player slot, tick)
    public readonly TickEvents Events;    // per-tick queues, empty at every tick boundary

    public TickContext(int tick, Fix dt, World world, InputView input, TickEvents events)
    { Tick = tick; Dt = dt; World = world; Input = input; Events = events; }
}
```

Keep the rules themselves as **pure static functions**. The subsystem only
orchestrates: it fetches the components, calls the rule, and writes the result.
A pure rule is trivial to unit test.

```csharp
public static class LocomotionRules
{
    public static LocomotionState Step(in LocomotionState s, in InputFrame input,
                                       MovementProfile profile, Fix dt) { /* ... */ }
}

public sealed class LocomotionSystem : SimSystem<ILocomotive>
{
    private readonly MovementProfileTable _profiles;   // immutable configuration
    private readonly ICollisionQuery      _collision;  // static geometry, read only

    public LocomotionSystem(MovementProfileTable profiles, ICollisionQuery collision)
    { _profiles = profiles; _collision = collision; }

    protected override void Step(ILocomotive e, in TickContext ctx)
    {
        var input = e is IInputDriven d ? ctx.Input.Read(d.PlayerSlot, ctx.Tick) : InputFrame.None;
        ref var loco = ref e.Locomotion;
        ref var xf   = ref e.Transform;

        loco = LocomotionRules.Step(loco, input, _profiles[loco.ProfileId], ctx.Dt);
        xf   = _collision.MoveAndCollide(xf, loco.Velocity * ctx.Dt);
    }
}
```

### 5.7 Communication between subsystems: per-tick events

A subsystem may **read** the components of its own capability contract. To
change state that belongs to another subsystem, prefer an event:

```csharp
public readonly struct HitEvent
{
    public readonly EntityId Attacker;
    public readonly EntityId Target;
    public readonly int      Damage;
    public readonly FixVec2  Knockback;
    public HitEvent(EntityId a, EntityId t, int damage, FixVec2 kb)
    { Attacker = a; Target = t; Damage = damage; Knockback = kb; }
}

public sealed class CombatSystem : SimSystem<ICombatant>
{
    private readonly MoveCatalog _moves;   // immutable configuration (Flyweight)

    public CombatSystem(MoveCatalog moves) { _moves = moves; }

    protected override void Step(ICombatant c, in TickContext ctx)
    {
        ref var combat = ref c.Combat;
        combat = CombatRules.Advance(combat, ctx.Input.Read(c), _moves);

        var move = _moves[combat.MoveId];
        if (!move.IsActiveOn(combat.MoveFrame)) return;

        var hitbox = move.HitboxAt(combat.MoveFrame, c.Transform);
        var targets = ctx.World.All<IDamageable>();          // sorted by id
        for (int i = 0; i < targets.Count; i++)
        {
            var t = targets[i];
            if (!t.Id.Equals(c.Id) && hitbox.Overlaps(t.Transform))
                ctx.Events.Hits.Add(new HitEvent(c.Id, t.Id, move.Damage, move.KnockbackFor(c.Transform)));
        }
    }
}

public sealed class HealthSystem : SimSystem<IDamageable>
{
    protected override void BeginTick(in TickContext ctx)
    {
        var hits = ctx.Events.Hits;   // already in a fixed order: attacker id, then target id
        for (int i = 0; i < hits.Count; i++)
        {
            var target = ctx.World.Get<IDamageable>(hits[i].Target);
            ref var hp = ref target.Health;
            hp = HealthRules.ApplyHit(hp, hits[i]);
            if (target is IKnockable k)
                k.Locomotion.Velocity = hits[i].Knockback;
        }
    }

    protected override void Step(IDamageable e, in TickContext ctx)
    {
        ref var hp = ref e.Health;
        hp = HealthRules.Tick(hp);   // invulnerability timer, death check, ...
    }
}
```

Rules for events:

- An event is produced and consumed **in the same tick**. The queues are
  cleared at the start of each tick, so they are empty at every tick boundary
  and need no place in the snapshot.
- If an effect must last, the consumer writes it into a component.
- Producers append in the deterministic order of rule 4. Consumers read in list
  order. Never deliver events by subscription order or through C# `event`
  delegates: subscription order is an accident of setup.
- The subsystem order (section 5.8) must put every producer before its consumers.

### 5.8 The pipeline: subsystem order

The composition root builds the pipeline once, as an explicit list:

| Order | Subsystem | Reason for the position |
|---|---|---|
| 1 | `LifetimeSystem` | Expire timed entities before anything reads them. |
| 2 | `StatsSystem` | Fold active buffs into derived stats, which every later subsystem reads. |
| 3 | `PlatformSystem` | Platforms move first, so riders can move with them. |
| 4 | `LocomotionSystem` | Final positions for this tick. |
| 5 | `CombatSystem` | Hit detection on final positions. Produces `HitEvent`s. |
| 6 | `HealthSystem` | Consumes `HitEvent`s. Produces death events. |
| 7 | `EconomySystem` | Rewards for kills, purchases from input commands. |
| 8 | `SpawnSystem` | Applies spawn and despawn requests of this tick. |

Write the reason next to each position. A change of order is a change of game
rules, and a future developer needs to know what depends on it.

The interface hierarchy and the pipeline order must agree. `ICombatant` extends
`ILocomotive`, so `CombatSystem` reads locomotion results; it must run after
`LocomotionSystem`. A start-up assertion can check the declared dependencies
against the list.

### 5.9 Behaviour variation without hidden state

Different entities in one subsystem need different behaviour: a walking enemy
and a flying enemy both have locomotion. Two patterns cover this without
breaking rule 1:

- **Strategy, selected by an id in the state.** `LocomotionState.ProfileId`
  selects an immutable `MovementProfile` from a table. The profile can hold a
  stateless strategy object (`IMovementModel`) that the system calls. Because
  the id is in the state, a rollback restores the choice of strategy too.
- **State machine as data.** Store the current state as an enum plus a tick
  counter in the component. Dispatch to a table of stateless handlers
  (`switch` on the enum, or an array of handler objects indexed by it). This is
  the State pattern with **flyweight** states. Never store "the current state
  object" as a reference in the entity: that reference is hidden state.

### 5.10 Example subsystems for other domains

**Stats and buffs.** A buff is a child entity with one component:
`StatusEffectState { EntityId Owner; ushort EffectId; ushort RemainingTicks; byte Stacks; }`. `StatsSystem` scans the
active buffs every tick and folds them into the owner's derived stats. It keeps
no index from one tick to the next (rule 7). A buff has identity, a source and
a lifetime, and it rolls back exactly like any other entity.

**Economy.** Money is an integer in `WalletState`. A purchase is a **command**
in the player's input ("buy item 12 from shop 3"), validated by `EconomySystem`
against an immutable price table. Global economy state, such as market prices
that change over time, is a component on a single **world entity**. It is
still in the snapshot. "Global" never means "static field".

**Spawning.** A subsystem never creates an entity directly. It adds a
`SpawnRequest { ArchetypeId; EntityId Requester; SpawnParams }` to the per-tick
queue. `SpawnSystem` applies the requests in order at the end of the tick. The
id allocator is a counter in the world state, so every peer gives the new
entity the same id.

### 5.11 Design patterns in this design

| Pattern | Where | What it protects |
|---|---|---|
| **Composite** | An entity is an ordered list of component slots. | No component is left out of a snapshot. |
| **Memento** | A snapshot is an opaque byte buffer of the whole world. | Restore needs no knowledge of the entity types. |
| **Template Method** | `SimSystem<T>.Tick` fixes the loop and the order. | Every subsystem iterates in id order, skips inactive entities. |
| **Strategy** | Movement models, AI behaviours, selected by an id in the state. | Variation without hidden state. |
| **State (flyweight states)** | Enum plus tick counter in a component, stateless handlers. | The current state rolls back with the rest. |
| **Flyweight / Type Object** | Immutable definitions: moves, items, buffs, profiles. Components store their ids. | Small snapshots. One definition, many users. |
| **Command** | Player input, purchases, spawn and despawn requests. | Effects are data that can be recorded, sent and replayed. |
| **Factory + Object Pool** | Create an entity from an archetype id; reuse instances. | Restore can recreate any entity; no allocation in a rollback. |
| **Observer** (one way) | The presentation observes components and events. | The presentation cannot write into the simulation. |
| **Mediator** (per-tick event queues) | Subsystems communicate through ordered queues. | Subsystems stay decoupled, with a deterministic order. |
| **Dependency Injection** | The composition root passes configuration and queues to constructors. | No singletons, no global lookups. |
| **Symmetric serializer** (a Visitor) | One `Serialize` method per component serves write, read, hash and diff. | Write and read cannot disagree. |

### 5.12 When the entity count is large

The design above stores components inside entity objects. It is simple and fits
games with up to a few hundred active entities. For thousands, store each
component type in one dense array owned by the world (a "component store"),
indexed by entity. An entity object then becomes a thin view that returns
`ref store[index]`. The capability interfaces, subsystems and rules do not
change, and a snapshot becomes one block copy per store. Start with the simple
design. The interfaces make the later change local.

---

## 6. Serialisation, snapshots and history

### 6.1 One method for write, read, hash and diff

Each component has one `Serialize` method that visits every field by `ref`.
The serializer object decides what happens to the field:

```csharp
public interface IStateSerializer
{
    void Value(ref int v);
    void Value(ref uint v);
    void Value(ref ushort v);
    void Value(ref byte v);
    void Value(ref bool v);
    void Value(ref EntityId v);
    void Value(ref Fix v);
    void Value(ref FixVec2 v);
}

public sealed class StateWriter : IStateSerializer
{
    private readonly byte[] _buffer; private int _pos;
    public StateWriter(byte[] buffer) { _buffer = buffer; }
    public int Length => _pos;
    public void Value(ref int v) { BinaryPrimitives.WriteInt32LittleEndian(_buffer.AsSpan(_pos), v); _pos += 4; }
    // ... one method per type, always little-endian
}

public sealed class StateReader : IStateSerializer
{
    private readonly byte[] _buffer; private int _pos;
    public StateReader(byte[] buffer) { _buffer = buffer; }
    public void Value(ref int v) { v = BinaryPrimitives.ReadInt32LittleEndian(_buffer.AsSpan(_pos)); _pos += 4; }
    // ...
}

public sealed class StateHasher : IStateSerializer   // FNV-1a, for desync checks
{
    private ulong _h = 14695981039346656037UL;
    public ulong Hash => _h;
    public void Value(ref int v) { Mix((uint)v); }
    private void Mix(uint x)
    {
        for (int i = 0; i < 4; i++) { _h ^= (byte)(x >> (8 * i)); _h *= 1099511628211UL; }
    }
    // ...
}
```

A fourth implementation, a **diff serializer**, reads two snapshots side by
side and reports the first field that differs. An optional field name argument
(`s.Value(ref Current, "Current")`) makes its report readable. It is the main
tool for desync investigation.

Because the same method drives every serializer, a field cannot be written but
not read, and fields cannot be read in a different order.

Do not copy struct memory as raw bytes for snapshots or hashes. Padding bytes
between fields can hold garbage, and the layout can differ between platforms.
Explicit field-by-field serialisation is exact everywhere.

### 6.2 The world snapshot

The world holds the entities plus a small amount of world-level state. A
snapshot holds all of it:

```
[tick][next entity id][RNG stream states...][entity count]
for each entity, in id order:
    [id][archetype id][active flag][component 1][component 2] ...
```

```csharp
public void Capture(StateWriter w)
{
    w.Value(ref _tick);
    w.Value(ref _nextId);
    for (int i = 0; i < _rng.Length; i++) w.Value(ref _rng[i]);

    int count = _entities.Count;               // _entities is sorted by id
    w.Value(ref count);
    for (int i = 0; i < count; i++)
    {
        var e = _entities[i];
        var id = e.Id; int arch = e.Archetype.Value; bool active = IsActive(id);
        w.Value(ref id); w.Value(ref arch); w.Value(ref active);
        e.Serialize(w);
    }
}

public void Restore(StateReader r)
{
    r.Value(ref _tick);
    r.Value(ref _nextId);
    for (int i = 0; i < _rng.Length; i++) r.Value(ref _rng[i]);

    int count = 0;
    r.Value(ref count);
    _restored.Clear();
    for (int i = 0; i < count; i++)
    {
        EntityId id = default; int arch = 0; bool active = false;
        r.Value(ref id); r.Value(ref arch); r.Value(ref active);
        var e = GetOrCreate(id, new ArchetypeId(arch));   // factory + pool
        SetActive(id, active);
        e.Serialize(r);
        _restored.Add(id);
    }
    RemoveAllExcept(_restored);   // entities that did not exist at that tick go back to the pool
}
```

Points to get right:

- **The id allocator is state.** After a rollback, the re-simulation must give
  the same ids again.
- **`GetOrCreate` checks the archetype, not only the id.** A re-simulation with
  corrected input can spawn a different archetype under an id that a mispredicted
  timeline used.
- **Use one RNG stream per subsystem**, for example combat, loot, AI. Then a new
  random call in combat does not shift every loot roll after it, and an old
  replay stays valid for longer.
- **Registration follows restore.** When an entity enters or leaves the world,
  the world calls `TryRegister` / `Unregister` on every subsystem. The
  participant lists are then always derived from the restored state.

### 6.3 The history

The loop saves `S(t)` before each tick `t`. Keep two layers:

| Layer | Content | Purpose |
|---|---|---|
| Dense ring | Every tick of the last few seconds | Rollback for network corrections. |
| Sparse keyframes | Ticks at growing intervals (0, W, 2W, 4W …) | Reach an old tick for the debug timeline: restore the keyframe, then re-simulate. |

Allocate the ring buffers once. A snapshot that allocates every tick produces
garbage-collector pauses, which feel like network stutter.

The size of the dense ring sets the longest possible rollback. Section 9.7
connects it to the network timeouts.

### 6.4 What a snapshot does not contain

| Item | Why not |
|---|---|
| Static configuration and level geometry | It does not change during play. Its hash is checked at session start (rule 9). |
| Per-tick event queues and scratch buffers | They are empty at every tick boundary. |
| Subsystem participant lists | They are derived from the restored entities. |
| Presentation state | It is not part of the simulation. |
| The input log | It is saved beside the snapshots, not inside them (section 8.6). |
| Profile data, settings, menus | Outside the simulation. Not rolled back. |

The rule for any new data: **it is in a component, or it is cleared at the
start of every tick, or it never changes during play.** There is no fourth option.

---

## 7. The main loop

### 7.1 One tick

```
OnFixedStep():                                 // called at the fixed rate by the host engine
    foreach input source: source.Pump(tick)    // local, network and replay input enter the log
    earliest = inputLog.TakeEarliestMismatch() // a remote input that contradicts a used prediction
    if earliest < tick:
        Rollback(earliest)                     // section 9
    if MustWaitForRemoteInput(tick):           // the prediction window is full (section 9.5)
        return                                 // skip this step; try again next step
    history.Save(tick, world)                  // S(tick)
    Simulate(tick)
    tick = tick + 1

Simulate(t):
    events.Clear()
    ctx = new TickContext(t, Dt, world, inputView, events)
    foreach system in pipeline: system.Tick(ctx)
```

`Simulate` is the only code that changes the world. The live loop, a rollback,
a replay, a test and a server all call the **same** `Simulate`. Do not write a
second tick body for any of them. Two tick bodies drift apart, and the drift is
a desync.

```mermaid
sequenceDiagram
    participant SRC as Input sources
    participant LOG as Input log
    participant LOOP as Loop
    participant H as History
    participant SYS as Subsystems
    SRC->>LOG: Pump(tick)
    LOOP->>LOG: earliest mismatch?
    alt mismatch at tick k < now
        LOOP->>H: Load S(k)
        loop k .. now-1
            LOOP->>SYS: Simulate (same body)
            LOOP->>H: Save
        end
    end
    LOOP->>H: Save S(now)
    LOOP->>SYS: Simulate(now)
```

### 7.2 Integration with a host engine

The simulation is a plain C# library with no reference to the engine. A small
adapter class in the engine does three things:

1. It calls `OnFixedStep` from the engine's fixed-rate callback.
2. It forwards device events to the local input source.
3. It hands the latest state to the presentation after each step.

The adapter is the only engine-aware code on the simulation side. Keep the
simulation in its own assembly that cannot reference the engine, so the
compiler enforces rule 2 for you.

---

## 8. Input: collect, use, record — local, network and replay

Input is the only value that enters the simulation from outside. The input
system has three jobs:

1. **Collect** device events at any moment, and reduce them to one value per tick.
2. **Serve** that value to the simulation by tick number, so that a re-simulated
   tick reads exactly what the original tick read.
3. **Record** it in a form that is small, exact and easy to transport.

### 8.1 The input frame

One compact struct holds the input of one player for one tick:

```csharp
public struct InputFrame : IEquatable<InputFrame>
{
    public uint  Held;      // one bit per button: down at the end of the tick window
    public uint  Pressed;   // one bit per button: pressed at least once inside the window
    public sbyte AxisX;     // quantised analog value, -127..127
    public sbyte AxisY;
    public ushort Command;  // optional: a discrete command id (buy, select, emote ...)
    public ushort CommandArg;

    public bool Equals(InputFrame o) =>
        Held == o.Held && Pressed == o.Pressed && AxisX == o.AxisX && AxisY == o.AxisY
        && Command == o.Command && CommandArg == o.CommandArg;

    public static readonly InputFrame None = default;
}
```

- `Held` says what is down. "Released this tick" is `previous.Held & ~Held`.
- `Pressed` keeps a tap that starts and ends inside one tick. Without it, a very
  fast tap is lost.
- **Quantise analog values in the source**, before they enter the frame. A raw
  `float` from a device makes the log large, and two values that differ in the
  last bit are a misprediction.
- A pointer-driven or strategy game uses **commands** ("move unit 12 to cell
  40,17") instead of, or beside, buttons. Commands are discrete values. The same
  log, delay and correction model applies.
- Hold durations ("charged for 40 ticks") are either a counter in a component or
  a scan of earlier frames in the log. Never a hidden counter in the input code.

### 8.2 Collection

```mermaid
flowchart LR
    DEV["Device events<br/>(any moment)"] --> WIN["Open window<br/>Held = device state<br/>Pressed |= edges"]
    WIN -->|"Pump(tick): close window"| F["InputFrame"]
    F -->|"write at tick + D"| LOG[("Input log<br/>per player")]
```

1. Device events arrive between ticks, at any moment. The local source keeps an
   open **window**: it ORs every press into `Pressed` and tracks `Held`.
2. At the start of each tick, `Pump` closes the window, turns it into an
   `InputFrame`, writes the frame into the log at tick `tick + D`, and opens a
   new window with `Pressed = 0`.
3. `D` is the **input delay** (section 8.4).

Nothing in the simulation reads a device. Nothing in the input code reads the
simulation.

### 8.3 Use in the simulation

The simulation reads input through a read-only view:

```csharp
public sealed class InputView
{
    private readonly InputLog _log;
    public InputView(InputLog log) { _log = log; }

    public InputFrame Read(int playerSlot, int tick) => _log.Read(playerSlot, tick);
    public InputFrame Read(IEntity e) => e is IInputDriven d ? _log.Read(d.PlayerSlot, Tick) : InputFrame.None;
    public int Tick { get; internal set; }
}
```

Rules for logic that reads input:

- **Read by tick number.** Never keep a frame from one tick to the next in a
  field. A rollback then reads the corrected frames automatically.
- **Read only the current tick and earlier ticks.** Reading a future tick is
  reading a value that does not exist yet on the other peers.
- **An entity names its player slot; it does not own a device.** The entity
  says "I am driven by slot 1". It does not know what feeds slot 1.
- **AI that all peers share runs in the simulation.** A deterministic bot is a
  subsystem that reads state and writes components or an `InputFrame`-like
  intent. It does not need to travel over the network.

### 8.4 Input delay

Local input committed during tick `t` is written at tick `t + D`. So the game
reacts to a press `D` ticks later.

```
tick:            t     t+1    t+2    t+3    t+4
local press  ->  ●
read by sim  ->                             ● (D = 4)
network      ->  ===== D ticks to reach the other peers =====
```

The delay costs some responsiveness. In exchange, every input has `D` ticks to
reach the other peers **before any peer simulates it**. When the network is
faster than `D`, no peer ever predicts that input, and no rollback happens.
Section 9.3 describes the trade.

All peers must use the same `D` for a given player, or the tick at which an
input applies differs between peers. Agree on `D` in the session handshake.

### 8.5 One input system for every source

The **input log** is the single meeting point. Different **input sources**
write into it. The simulation reads only the log and does not know where a
frame came from. Each source is a **Strategy**:

```csharp
public interface IInputSource
{
    // Called once per tick, before the simulation. Writes frames into the log.
    void Pump(int tick, InputLog log);
}
```

| Source | What `Pump` writes | Confirmed? |
|---|---|---|
| `LocalInputSource` | The closed device window, at `tick + D`. Also queues it for sending. | Yes, at once. This peer is the authority for its own player. |
| `NetworkInputSource` | Every frame that arrived from the network since the last call, at its own tick. | Yes, when it arrives. Ticks with no arrival stay unconfirmed. |
| `ReplayInputSource` | Nothing per tick: it loads the whole recorded log once. | Yes, all of them. |
| `ExternalBotSource` | A frame computed by an AI that only this peer runs, at `tick + D`. Sent like local input. | Yes, on this peer. |

The log returns a **prediction** for a tick that has no confirmed frame:

```csharp
public sealed class InputLog
{
    // Per player: ring buffers of frames, confirmed flags and the value the simulation used.
    public InputFrame Read(int slot, int tick)
    {
        var used = IsConfirmed(slot, tick) ? Frame(slot, tick) : Predict(slot, tick);
        RecordUsed(slot, tick, used);           // kept to compare with the confirmed frame later
        return used;
    }

    // Carry-forward: the player still holds what they held, and pressed nothing new.
    private InputFrame Predict(int slot, int tick)
    {
        var last = LatestKnownBefore(slot, tick);
        return new InputFrame { Held = last.Held, AxisX = last.AxisX, AxisY = last.AxisY };
    }

    public void Confirm(int slot, int tick, InputFrame frame)
    {
        SetFrame(slot, tick, frame, confirmed: true);
        if (WasUsed(slot, tick) && !Used(slot, tick).Equals(frame))
            _earliestMismatch = Math.Min(_earliestMismatch, tick);
    }
}
```

The **same scene and the same entities** then run in every mode. Only the
mapping from player slot to source changes:

| Mode | Slot 0 | Slot 1 |
|---|---|---|
| Single player | Local | — |
| Local multiplayer | Local (device A) | Local (device B) |
| Online, on peer A | Local | Network |
| Online, on peer B | Network | Local |
| Replay or regression test | Replay | Replay |
| Spectator | Network | Network |

The network code moves input frames between machines and calls
`InputLog.Confirm`. It has no reference to the simulation. A different
transport replaces the network code and leaves the simulation unchanged.

### 8.6 Recording

A recording is:

1. The initial state: a full snapshot, or a level id plus the seed values if
   the initial state is a pure function of them.
2. The confirmed input log of every player.
3. Optionally, a state hash every N ticks, so a replay can report the first
   tick that differs.
4. The configuration hash and the build version.

Replay = restore the initial state, attach a `ReplayInputSource` to every slot,
and run the loop. Input is small: a frame is about 12 bytes, and a delta or
run-length encoding makes most ticks nearly free, because most frames equal the
frame before them.

Never record a predicted frame. Record only confirmed frames. A recording that
contains predicted values is the recording of a timeline that did not happen.

---

## 9. Rollback netcode: prediction, delay, triggers, reconciliation

### 9.1 The model

Each peer runs the full simulation. Peers exchange **only input**. Each peer
simulates every tick at once with the inputs it has:

- Its own input is known.
- Remote input for recent ticks is not known yet. The log predicts it.

When a real remote frame arrives, the log compares it with the value that the
simulation used. If they differ, the peer rolls back to that tick and simulates
again to the present, all inside one fixed step.

```mermaid
sequenceDiagram
    participant A as Peer A
    participant B as Peer B
    Note over A,B: tick 100: A presses Jump (D = 3)
    A->>A: write Jump at tick 103
    A->>B: frame for tick 103 (repeated in later packets)
    alt arrives at tick 102 (faster than D)
        Note over B: tick 103 not simulated yet: confirm only, no rollback
    else arrives at tick 106 (slower than D)
        Note over B: ticks 103..105 used "no Jump": roll back to 103, re-simulate 103..105
    end
```

### 9.2 Session topologies

| Topology | Who decides a player's input | A missing input means | Notes |
|---|---|---|---|
| **Peer to peer** | Each peer, for its own player | The other peers predict, then wait when the prediction window is full | Standard for 1v1 fighting games. |
| **Relay server** | Each peer, for its own player | Same as peer to peer | The server forwards packets and hides addresses. It does not simulate. |
| **Input authority (host or server)** | One authority, for every player | The authority can decide a value (normally the prediction) after a timeout | No peer can stall the others for long. The late player's real input can be overridden. |

In every topology, the confirmed input of each player and each tick must be
**one value**, the same on every peer. That is the condition for convergence.

### 9.3 Delay and prediction work together

| Network latency to a peer | What happens |
|---|---|
| Less than `D` ticks | The input arrives before any peer simulates it. **No rollback.** |
| More than `D` ticks | Some ticks used a prediction. If it was wrong, **rollback** of about `latency − D` ticks. |
| More than `D` + the prediction window | The peer **waits** (section 9.5), or the authority decides the value (section 9.6). |

`D` is a tuning value with a clear trade:

- A larger `D` gives fewer and shorter rollbacks, but slower controls.
- A smaller `D` gives faster controls, but more re-simulation each frame and
  more visible corrections.

Fighting games commonly use 1 to 3 ticks of delay at 60 Hz. Some games choose
`D` per session from the measured round-trip time.

Carry-forward prediction is correct most of the time, because a player changes
buttons on few ticks. A held direction stays held, an unpressed button stays
unpressed.

### 9.4 What triggers a rollback

A rollback has exactly one trigger: **a confirmed input differs from the value
that the simulation used for that tick.** The earliest such tick across all
players is the rollback target.

```mermaid
flowchart TB
    A["Confirmed frame for player P, tick k"] --> B{"Was tick k<br/>already simulated?"}
    B -->|no| OK1["Store it. Done."]
    B -->|yes| C{"Confirmed = used?"}
    C -->|yes| OK2["Prediction was right. Done."]
    C -->|no| D{"Optional filter:<br/>could the difference<br/>change the outcome?"}
    D -->|"no (proven)"| OK3["Store it. No rollback."]
    D -->|"yes or unknown"| RB["Rollback target = min(target, k)"]
```

Details:

- Collect all confirmations that arrived since the last step, then roll back
  **once**, to the earliest mismatch. Do not roll back once per packet.
- A corrected frame at tick `k` also changes the **predictions** of every later
  unconfirmed tick, because they carry forward from it. The rollback re-reads
  them all. That is automatic if the log predicts at read time, as in 8.5.
- Ignore a frame for a tick older than the history ring. It cannot be applied.
  It is a protocol error, or the peer is too far behind (section 9.6).

**The optional filter** saves rollbacks, but it must never be wrong. Two safe forms:

1. **Read masks.** While it simulates, the input view records which buttons and
   axes each player's entities actually read on each tick. If the bits that
   differ were not read on tick `k` **or on any later tick whose prediction
   changes**, no rollback is necessary. Example: a stunned character reads no
   buttons, so every correction during the stun is harmless.
2. **Dry run.** Re-simulate the affected entities for one tick, on a copy, and
   compare the resulting state. Only worth it when a full rollback is expensive.

Without a filter the system is still correct, only more expensive. Build the
filter last, and only if the profile asks for it.

### 9.5 The prediction window and waiting

A peer must not run too far ahead of the latest confirmed input of another
peer. Choose a maximum prediction window `W` (for example 8 ticks):

```
if tick - latestConfirmedTick(anyRemotePlayer) > W:
    skip this step (wait)
```

`W` bounds the worst rollback, so it bounds the worst-case cost of one step
(section 11.3). The history ring must hold at least `W + 1` snapshots.

A short wait is invisible. A long wait is a freeze, and the game must show a
"waiting for player" message after a threshold.

### 9.6 Reconciliation with an input authority

With an authority (host or server), the authority decides the confirmed input of
every player for every tick:

| Situation | Decision |
|---|---|
| The player's frame for tick `k` arrived | It becomes the confirmed frame. |
| It is missing, but a later packet proves it was lost (redundancy, section 9.8) | Decide the **prediction** as the confirmed frame. |
| It is missing, and tick `k` is older than a timeout | Decide the **prediction** as the confirmed frame. |
| It is missing, and still inside the timeout | Wait. |

The authority decides the prediction, not "no input", because every peer
already simulated the prediction. A decided prediction then causes no rollback
on any peer.

**The one hard case:** the authority decides a prediction for player P, but P
really pressed a button on that tick. P's own simulation used the real press.
Every other peer uses the decided value. P has diverged. P detects it by
comparing the authority's confirmed frames for its own slot with its own log.
Recovery: P requests a full snapshot from the authority, restores it, and
continues. A fully serialisable world makes this a short hitch instead of a
disconnection.

The timeout must stay well inside the history ring. A confirmation older than
the ring cannot be applied.

### 9.7 Keep the peers on the same tick

Rollback works only when the peers run at nearly the same tick number. Clocks
drift, and one peer can start late. Each peer measures its **tick advantage**:
how far its tick is ahead of the remote peer's tick, from the tick numbers in
the packets.

| Advantage | Action |
|---|---|
| More than a few ticks ahead | Run slightly slower: skip one fixed step now and then, or scale the step rate by about 1 %. |
| More than a few ticks behind | Run slightly faster. |
| Inside the dead band | No action. |

Changing **how often** the step runs is safe. Changing the **duration** of a
tick (`Dt`) is not: it changes the results.

### 9.8 Transport

- Send input over an **unreliable** channel. A retransmission arrives too late to help.
- Put the last N frames (for example 8) in every packet. A lost packet then
  costs nothing: the next packet carries the same frames. Each peer acknowledges
  the latest frame it holds, so the sender can drop older frames.
- Put the sender's current tick and its latest confirmed remote tick in every
  packet. The tick synchronisation (9.7) uses them.
- Send state hashes for desync detection (section 10.2) on the same channel.

### 9.9 The rollback itself

```
Rollback(k):
    world.Restore(history.Load(k))     // S(k): the state at the start of tick k
    for t = k .. tick - 1:
        history.Save(t, world)          // overwrite the old timeline
        Simulate(t)                     // the same body as the live loop
```

The presentation sees only the result. On the next frame it draws the corrected
present. Guidance for the presentation:

- **Visual jumps.** A large correction moves a character at once. The renderer
  can blend the drawn position towards the corrected position over a few
  frames. That smoothing exists only in the presentation.
- **Sounds and effects.** A re-simulated tick emits its events again. Give each
  presentation event a key (tick, entity id, event kind). The presentation plays
  an event once per key, and can fade out an effect whose key disappears in the
  corrected timeline.
- **Animation.** Sample animation from the animation id and tick playhead in the
  state, never from an engine clock. A rollback then corrects the pose too.

---

## 10. Verify determinism

Determinism that nobody tests is an assumption.

### 10.1 Tests to build from day one

| Test | What it proves |
|---|---|
| **Round trip per component** | Fill every field with distinct values, write, read into a new struct, compare. Catches a field missing from `Serialize`. |
| **Shape of entity classes** (reflection) | Entity classes have only `readonly` slot fields and immutable configuration. Subsystem classes have no mutable instance fields. |
| **Run twice** | From one snapshot and one input log, run N ticks twice. The hashes are equal on every tick. |
| **Rollback equals straight run** | Run to tick T. Roll back to T − k and re-simulate. The hash equals the hash of the straight run. Repeat with random k. |
| **Restore into a fresh world** | Serialise at tick T, restore into a new world process, continue. The hashes match the original run. |
| **Recorded sessions** | Replay recorded play sessions and compare with their recorded hashes. Any difference fails. |
| **Unit tests of pure rules** | Each rule function: given state and input, expected state. |
| **Cross-platform hash** (when needed) | Run the same session on each target platform in CI. Compare the hash list. |

### 10.2 Desync detection in a live session

1. Every N ticks, each peer hashes `S(t)` for a tick `t` at which **all**
   players' inputs are confirmed. A hash of a predicted tick means nothing.
2. Peers exchange the hashes.
3. On a mismatch, each peer saves its snapshot and input log for that tick.
   The diff serializer (section 6.1) names the first field that differs.

A desync report with two snapshots and an input log is reproducible on a
developer machine. Without them, a desync is close to impossible to debug.

---

## 11. Generalise to other genres

### 11.1 What every genre shares

The loop, the history, the serializer, the input log, the input sources, the
prediction and rollback logic and the tick synchronisation do not depend on the
genre. A genre supplies its own components, capability interfaces, subsystems,
pipeline order and configuration.

### 11.2 Genre notes

| Genre | Fit for rollback | Points to decide |
|---|---|---|
| Fighting game, platform fighter | Excellent | Few entities, short ticks. Smallest possible `D`. |
| Co-op action, brawler, platformer | Very good | More entities. Measure snapshot and re-simulation cost early. |
| Action shooter with projectiles | Good | Projectiles are entities. Hit-scan is a ray query inside the tick. |
| Racing, sports, physics-driven games | Possible | The engine's physics is not deterministic and holds hidden state. Write or adopt a deterministic physics step with its state in components. |
| RTS, very large unit counts | Poor for rollback | Re-simulating thousands of units many times per frame is too expensive. Use delay-based lockstep: it keeps rules 1 to 9 but does not roll back. |
| Turn-based, puzzle, card games | Trivial | Rollback is rarely necessary. Determinism still gives replays, tests and save files. |
| Large persistent worlds | No | Use a server-authoritative state model. |

### 11.3 The cost model

Rollback has a budget. Calculate it before you design content.

- **Re-simulation cost.** In the worst step the loop runs `W` rollback ticks
  plus the live tick. At 60 Hz a frame is 16.7 ms. With `W = 7`, one tick must
  cost about 2 ms or less, before rendering.
- **Snapshot size.** entities × bytes per entity. 300 entities × 200 bytes is
  60 KB per tick. A 5-second ring at 60 Hz is about 18 MB. Keep components small.
- **Snapshot time.** One snapshot per tick, plus one per re-simulated tick.
  Serialisation must not allocate.

### 11.4 Floating point

Floating-point results are identical on the same build, the same CPU family and
the same compiler settings. They are **not guaranteed** to be identical across
x86 and ARM, across different compilers or runtimes, or with different
optimisation settings.

- Peers on one platform type can use `float`, with care: avoid functions whose
  results differ between library versions (`Math.Sin`, `Math.Pow`), or use your
  own implementations.
- A game with cross-platform play must use **fixed-point** maths in the
  simulation. That choice touches every component and every rule, so make it
  before you write content. A fixed-point type such as `Fix` / `FixVec2` in this
  document hides the arithmetic behind normal operators.

---

## 12. Checklists

### 12.1 Add a state component

1. Write a `struct` that implements `IStateComponent`.
2. Use value fields only: numbers, booleans, enums, `EntityId`, definition ids.
3. Visit every field in `Serialize`.
4. Add its round-trip test.
5. Seed every field that has an invalid default value (for example a rotation
   quaternion) in the factory.

### 12.2 Add a subsystem

1. Name its component and its capability interface. Decide which capabilities
   the interface must extend.
2. Write the rules as pure static functions, with unit tests.
3. Write the subsystem as a `SimSystem<TCapability>` with no mutable fields.
4. Choose its place in the pipeline. Write the reason next to it.
5. Decide how it talks to other subsystems: read through its contract, or
   produce and consume per-tick events.
6. Check: does it keep any data from one tick to the next outside a component?
   If yes, move the data into a component.
7. Check: does a rollback to any past tick put it back exactly? Add it to the
   "rollback equals straight run" test.

### 12.3 Add an entity archetype

1. Write a `sealed class` that derives from `Entity` and implements the
   capability interfaces.
2. Add one slot per component, in the constructor.
3. Register it with the factory under a new `ArchetypeId`.
4. If it spawns at runtime, warm its pool.
5. Give it a presentation that reads its components and never writes them.

### 12.4 Common traps

| Trap | Symptom | Fix |
|---|---|---|
| A mutable field on a subsystem or entity class | Desync after the first rollback | Move it into a component. |
| A reference type in a component | The saved snapshot changes later | Value fields, fixed capacity, or child entities. |
| Iteration over a `Dictionary` or `HashSet` | Different order on different runs | Iterate over a list sorted by id. |
| A cache kept across ticks | Stale data after a rollback | Recompute each tick, or clear at tick start. |
| Engine physics, animator or particle clock in game logic | State survives a rollback | Simulation components and tick playheads. |
| A variable `Dt` | Results depend on frame rate | The fixed tick duration only. |
| One shared RNG for all subsystems | A small change shifts every later roll | One RNG stream per subsystem, in the state. |
| An id allocator outside the state | Spawned entities get different ids after a rollback | Put the counter in the world state. |
| A second tick body for replay or prediction | Slow drift between live and replay | One `Simulate` for everything. |
| Delivery of events through C# `event` delegates | Order depends on subscription order | Ordered per-tick queues. |
| A predicted frame in a recording | Replay of a timeline that did not happen | Record confirmed frames only. |
| A hash of a predicted tick | False desync alarms | Hash only fully confirmed ticks. |
| A raw `float` from a device in the input | Constant mispredictions | Quantise in the input source. |

---

## 13. Glossary

| Term | Meaning |
|---|---|
| **Tick** | One step of the simulation. 1/60 s at 60 Hz. |
| **State component** | A value-type struct that holds the data of one subsystem for one entity. |
| **Capability interface** | An interface that says "this entity takes part in subsystem X", and exposes the component by `ref`. |
| **Subsystem** | A stateless class that runs the rules of one domain over all entities with one capability. |
| **Entity** | An id plus a fixed set of components. Its class is a container. |
| **Archetype** | A concrete entity class: one fixed combination of components and capabilities. |
| **Pipeline** | The fixed, ordered list of subsystems that one tick runs. |
| **Snapshot** | The serialised state of the whole world at the start of one tick. |
| **Rollback** | Restore a past snapshot, then re-simulate to the present. |
| **Input frame** | The compact input of one player for one tick. |
| **Input log** | All input frames of all players, by tick, with confirmed flags. |
| **Input source** | A strategy that writes frames into the log: local, network, replay or bot. |
| **Input delay (`D`)** | Local input from tick `t` applies at tick `t + D`. |
| **Prediction** | A guess of an unconfirmed remote frame (carry-forward of held buttons). |
| **Confirmed frame** | The final input of one player for one tick, the same on every peer. |
| **Prediction window (`W`)** | How many ticks a peer may run ahead of the latest confirmed remote input. |
| **Tick advantage** | How far this peer's tick is ahead of a remote peer's tick. |
| **Desync** | Two peers compute different states for the same tick. |

---

## 14. Further reading

| Topic | Source |
|---|---|
| The original rollback library and its concepts | GGPO, by Tony Cannon (ggpo.net; open source since 2019) |
| Rollback in a large production fighting game | Michael Stallone, "8 Frames in 16ms: Rollback Networking in Mortal Kombat and Injustice 2", GDC 2018 |
| Deterministic, component-based gameplay with prediction | Timothy Ford, "Overwatch Gameplay Architecture and Netcode", GDC 2017 |
| Lockstep for large unit counts | Paul Bettner and Mark Terrano, "1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond", GDC 2001 |
| Fixed time steps | Glenn Fiedler, "Fix Your Timestep!", gafferongames.com |
| Deterministic lockstep and floating point | Glenn Fiedler, "Deterministic Lockstep" and "Floating Point Determinism", gafferongames.com |
