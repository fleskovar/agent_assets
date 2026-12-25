# Deterministic Game Engine — Master Specification

| | |
|---|---|
| Version | 1.0, 2026-12-21 |
| Scope | A genre-agnostic, deterministic, rollback-safe simulation engine, with Unity 3D as its view. |
| Source | The GameEngineCore project, its deep-dive documents, the reference specification in `prompts/`, and the design decisions of 2026-12 (proposals 01, 02 and 03). |
| Use | The single entry point to start a new project on this engine. Each rule links to the document that holds the detail. |

---

## 0. How to read this document

### 0.1 Status tags

Each rule and each building block has one status tag.

| Tag | Meaning |
|---|---|
| **[Built]** | GameEngineCore has it today, and a test suite covers it. |
| **[Approved]** | A senior developer approved the design on 2026-12-21. The code does not have it yet. |
| **[Open]** | Nobody decided it yet. Section 22 lists each open decision. |

A new project copies the **[Built]** parts. It builds the **[Approved]** parts in the order of
section 23. It decides each **[Open]** part before it writes content that depends on it.

### 0.2 Rule ids

Each rule has an id: a prefix for its section and a number, for example `DET-3`. Each rule
gives its reason. A rule with no reason is a habit, and a habit does not survive a deadline.

| Prefix | Section | Prefix | Section |
|---|---|---|---|
| `DET` | 2 Determinism contract | `EVT` | 11 Events |
| `MOD` | 3 Modules and layers | `PHY` | 12 Physics |
| `ENT` | 4 Entities | `CMB` | 13 Health and damage |
| `STA` | 5 State and history | `BUF` | 14 Stats and effects |
| `FSM` | 6 State machines | `MNU` | 15 Menus and dialogue |
| `INP` | 7 Input | `PER` | 16 Persistence |
| `LOOP` | 8 Tick loop and clock | `DI` | 17 Dependency injection |
| `NET` | 9 Rollback and netcode | `TST` | 19 Verification |
| `MVC` | 10 Model, view and Unity | | |

### 0.3 Engine and content

The engine rules name no genre. A box with the title **Example (reference game)** shows how the
reference game, a 2D platform fighter, uses a rule. Copy the rule. Do not copy the example.

| Kind | Meaning | Example |
|---|---|---|
| **Engine** | The same in every project. A project copies it and does not change it. | The tick loop, the history, the FSM table, the damage gates. |
| **Content** | Different in each project. A project writes it as data or as small classes. | State ids, transitions, the stat schema, the effect catalogue, the menu graphs. |

The rule for the two: **different content never gets a different engine component**
(`docs/subsystems/14-character-composition.md`). Two characters get two state sets. They do not
get two tick pipelines.

### 0.4 Precedence

This document is the index of the rules. For a **[Built]** fact, the code wins: correct this
document when they disagree. For an **[Approved]** design, the decision records win. The
deep-dive documents give the detail, the code and the history. The decision records are in
`docs/architecture/cdec-refactor-plan.md` and in the walkthroughs `docs/architecture/review-*.yaml`.

---

## 1. Purpose and the one idea

The engine computes the game as a pure function:

```
S(t + 1) = Step(S(t), I(t), C)

S(t)  the state of the whole world at the start of tick t
I(t)  the input of every player for tick t
C     the configuration: content data, level data, the build
```

Each feature of the engine follows from this one function:

| Feature | Why the function gives it |
|---|---|
| **Replay** | Keep `S(0)` and the input log. Run `Step` again, and the game is the same. |
| **Rollback netcode** | Keep the recent states. When a late input arrives, restore the state of its tick and run `Step` again to the present. |
| **Tests** | A test gives a state and an input, and compares the state that comes out. A recorded session is a test of the whole game. |
| **Save and load** | A save is a state. |
| **Decoupled view** | The view reads states. It runs at any frame rate, and the simulation runs at its fixed rate. |

### 1.1 What the engine gives a new project

- A fixed-rate tick loop with a state history and a rewind.
- An entity model: value-type state, a stateless logic object, pooling, deferred spawns.
- One finite state machine (FSM) for all entities: characters, enemies, menus.
- An input system with raw device edges, input delay, prediction and per-entity routing.
- A rollback verifier that skips the corrections that cannot change the game.
- A model–view split: the view reads frames, projects them into view states, and draws them.
- Health, stats, damage and status effects as generic, data-driven blocks.
- Menus and dialogue as simulation entities, driven by the same input as gameplay.
- Game variables as entities, and a save store outside the simulation.
- Reflex dependency injection, with one composition root for the simulation and one for the view.
- Test gates: unit suites, recorded-session replay, and a scene smoke test.

### 1.2 What the engine does not do

| Not in scope | Use instead |
|---|---|
| Thousands of units that roll back | Delay-based lockstep. It keeps the rules of section 2 and does not roll back. |
| A large persistent world | A server-authoritative model. |
| Bit-exact play between x86 and ARM | Fixed-point numbers. Section 2.2 gives the upgrade path. |
| Unity physics, Animator state machines, particle clocks in gameplay | The engine's own collision, the tick playhead, and effect entities. |

### 1.3 Terms

| Term | Meaning |
|---|---|
| **Tick** | One step of the simulation. 1/60 s at the default rate. |
| **Entity** | One thing in the simulation: an id, a state struct and a logic object. |
| **State struct** | A value-type struct that holds all mutable data of one entity. It implements `IEntityState`. |
| **Core** | A small struct inside a state struct, shared by many entity types: `FsmCore`, `AnimCore`. |
| **Archetype** | One kind of entity: one state struct, one state-id set, one set of tables. |
| **Command source** | The input log of one player slot: raw device edges and the commands derived from them. |
| **Input delay** | Input committed at tick `t` is read at tick `t + D`. |
| **Prediction** | A guess of a remote input that did not arrive. The engine carries held buttons forward. |
| **Rollback** | Restore a past state, then run `Step` again to the present. |
| **Frame** | The state of every entity after one tick, plus the events of that tick. |
| **Projection** | A pure function from a state struct to a view state. |
| **View state** | The data that a Unity object needs to draw one entity: position, rotation, scale, animation, colour. |
| **TickOrder** | An integer on each entity. Lower values tick first. |

---

## 2. The determinism contract

The compiler enforces few of these rules. One break in one entity breaks rollback for the
whole game. Section 19 lists the tests that catch a break.

### 2.1 The rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `DET-1` | The simulation runs at a fixed rate. Time is the tick counter. A duration is a tick count. Code reads the step duration from the `fixedDeltaTime` parameter, never from `Time`. | A variable step gives a different game at each frame rate. | [Built] |
| `DET-2` | All mutable data lives in value-type state structs. Nothing else changes during a tick. | A snapshot copies the structs. A rollback restores the structs. Data outside them is not restored. | [Built] |
| `DET-3` | A logic class holds no mutable data. A static handler has no instance fields. A state class has `readonly` configuration that its constructor sets from authored data. | A rollback restores structs, not objects. A field on a logic object keeps the value of a future that did not happen. | [Built] for static handlers, [Approved] for state classes (GA-115) |
| `DET-4` | A tick reads only its state, its input and immutable configuration. It does not read `Time`, `UnityEngine.Random`, `System.Random`, `Guid`, a `Transform`, an `Animator`, Unity physics, a file, a socket or a singleton. It does not call `Debug.Log`, start a thread or `await`. | Each of these gives a different value on another run or another machine. | [Built], by convention and by cdec rules |
| `DET-5` | Input enters the simulation only through a command source, by tick number. | The input log is what a replay, a save and a network packet carry. A second door is a value that no replay has. | [Built] |
| `DET-6` | The order of work is explicit. Entities tick in ascending `TickOrder`, with a stable sort. Code that produces a result never iterates a `Dictionary` or a `HashSet`. | "A hits B, then B hits A" is a different game from the reverse. The order must be the same on each machine and in each replay. | [Built]. A tie keeps the registration order, which comes from a scene scan in `InstanceID` order. [Open]: break ties by `EntityId` (section 22). |
| `DET-7` | Write each read of a peer entity so that it is still correct with data one tick old. `TickOrder` makes a read fresher. It never makes a read correct. | A peer that ticks later shows data from the tick before. Logic that depends on the order breaks when somebody adds an entity. | [Built] |
| `DET-8` | No cache survives from one tick to the next outside a state struct. A cache inside one tick is permitted if the tick clears it at its start. | A rollback restores the structs but not the cache. The cache then describes a future that did not happen. | [Built] (`BuffIndex` is a plain scan for this reason) |
| `DET-9` | A tick writes its side effects as data: an animation id in the state, a spawn command, an event, an effect grant. Something outside the tick acts on the data. | Data rolls back. A sound that already played does not. | [Built] |
| `DET-10` | Random numbers come from a generator whose seed lives in the state: `Xorshift32` with a `uint` in `FsmCore.RngState`. Use one stream for each purpose. | A shared stream lets one new roll shift every later roll. A seed outside the state does not roll back. | [Built] |
| `DET-11` | Each thing that changes on screen over time takes its progress from the simulation: an animation playhead, an effect entity, a tick stamp. | An engine clock does not rewind. After a rollback, an effect from the wrong timeline stays on screen. | [Built] |
| `DET-12` | Each peer runs the same build and the same content. Exchange a hash of both in the session handshake. Refuse a session on a mismatch. | Content is part of `Step`. Two peers with different content compute two different games. | [Open]: the handshake check is not built |
| `DET-13` | A deferred effect applies exactly once. A spawn, a grant or a variable write goes into a per-tick buffer that one owner drains. | A second apply gives a second buff, a second spawn, a second write. | [Built] for spawns and grants, [Approved] for variable writes |
| `DET-14` | A state struct holds values only: numbers, booleans, enums, `EntityId`, definition ids, `Vector3`, `Quaternion`. It never holds a mutable reference: no array, no `List<T>`, no class instance. An immutable `string` is permitted (section 2.2). | A snapshot copies a reference, not the object behind it. A later tick then changes the "saved" copy. | [Built], by convention. A scan of the 20 state structs (2026-12-21) found no array or collection field. No test enforces it. |
| `DET-15` | Seed each field that has an invalid default value. `default(Quaternion)` is not a rotation: seed `Quaternion.identity`. | A struct starts with zeros. A zero quaternion turns a model into nothing, and the bug shows only after a reset. | [Built] |

### 2.2 Where this engine departs from the pure reference design

The reference specification (`prompts/Deterministic rollback game engine — specification.md`) and
`docs/Deterministic_Simulation_Philosophy.md` describe a pure design. This engine takes six
different decisions. Each decision has a reason, a limit and an upgrade path.

| Topic | Reference design | This engine | Reason | Limit | Upgrade path |
|---|---|---|---|---|---|
| Numbers | Fixed-point (`Fix`, `FixVec2`). | `float`, `Vector3`, `Quaternion`, `Mathf`. | Unity authoring, Unity maths, and content written in metres. | Bit-exact only on the same build and the same CPU family. Cross-architecture netplay is not guaranteed. | Put a fixed-point type in the cores. Decide it before content exists: it touches every rule. |
| Peer reads | Read the old world, write only your own data. | Same-tick reads, in `TickOrder`. | A peer read sees fresh data, and an entity reads a peer directly. | Order-dependent bugs are possible. `DET-7` keeps them out. | Read-old/write-own is a later choice if `DET-7` fails too often. |
| World layout | Typed tables in one world object. | One entity object for each entity. Each object holds one state struct. | Pooling, authoring in scenes, and one class for each archetype. | A snapshot visits many objects. | GA-169/170: entities become plain C# objects built from baked level data. |
| Snapshot | Serialised bytes, field by field, with a hash and a diff. | `Dictionary<EntityId, IEntityState>` of boxed struct copies, plus `SimulationEquals` per core. | Fast to build. Equality comes from the structs. | It allocates. A text render of each public field exists (`SimTrace.RenderState`, exact floats), and the replay tests compare it. It uses reflection, so it is too slow for a live hash on each tick. | Add a `Serialize` visitor to each core. Build the live hash and the diff serializer on it. `SimTrace` is the reference to test it against. |
| Prediction filter | Optional read masks or a dry run. | A tiered verifier: exact match, static skip, read-log skip, dry run. | Most corrections touch buttons that no entity read. | A wrong filter is a desync. `LateInputVerifierTests` covers gaps G1 and G2 (section 9.3). | Test G3 and the dry-run view. |
| Strings in state | Forbidden. | An immutable `string` is permitted in a state struct. Today: `NpcState.TrackingGroup`, `CameraSelectionState.BaseViewId`. [Approved]: `VariableState.Key`. | A C# `string` cannot change, so a copied reference is a correct copy. Variables and groups are keyed by names that authors write. | A byte snapshot must serialise the text. A string comparison costs more than an id comparison. | [Open] Intern the names into ids at bake time (section 22). |

---

## 3. Modules and layers

### 3.1 The modules

Each module is a Unity assembly definition (`.asmdef`). The compiler enforces the references.
A module folder carries a `README.md` (contract, dependencies, extension points, how to port)
and a `Documentation~/` folder that Unity does not import.

| Module | Folder | References | Holds | Status |
|---|---|---|---|---|
| `GameEngine.SimContracts` | `SimContracts/` | — | `ISimWorld`, `ISimWorldFactory`. | [Built] |
| `GameEngine.Inputs` | `Inputs/` | Unity Input System, Newtonsoft.Json | Command sources, the two logs, `Integrate`, routes, the read log. | [Built] |
| `GameEngine.SimCore` | `SimCore/` | SimContracts, Inputs, Reflex | The tick loop, entity contracts, cores, history, verifier, trigger bus. [Approved]: `IFsmState`, `FsmStateTable`, `SimFrames`. | [Built] |
| `GameEngine.Presentation` | `Presentation/` | SimCore, Reflex ([Approved]) | `RenderBridge<TState>`, animation sets, `DeterministicClipPlayer`. | [Built] |
| `GameEngine.Persistence` | `Persistence/` | Newtonsoft.Json | `SaveSystem`, its stores, `SaveCondition`. | [Built] |
| `GameEngine.Menus` | `Menus/` | SimCore, Inputs | The menu FSM, `MenuGraph`, `MenuInput`, `MenuFocus`. | [Approved] |
| `GameEngine.Physics` | `Sim/Physics/` | SimContracts | The edge-based 2D collision world. | [Built], optional |
| `GameEngine.Combat` | `Sim/Combat/` | Newtonsoft.Json | Stats, damage maths, hit boxes, effect maths. | [Built], optional |
| `GameEngine.Dialogue` | `Dialogue/` | SimCore, Inputs, Combat, Persistence, Reflex, uGUI | The dialogue assets, `DialogueBaker` ([Approved]), the dialogue view. | [Built], to change |
| `GameEngine.Netcode` | `Net/` | Inputs, GameNetProtocol, LiteNetLib, Reflex | Transport, lobby, session. It carries opaque input edges. | [Built], optional |
| `GameEngine.LevelGen` | `LevelGen/` | Physics, Newtonsoft.Json | Procedural layout search and compilation to geometry. | [Built], optional |

Game code lives in `Assembly-CSharp`, under `Sim/`. It references every module.

### 3.2 Which modules a project needs

| Every project | A project picks |
|---|---|
| SimContracts, Inputs, SimCore, Presentation, Persistence, Menus | Physics (2D edge collision, for platformers and brawlers). Combat (health, stats, effects). Netcode (online play). LevelGen (generated levels). Dialogue (a view of menus for spoken text). |

A turn-based card game needs no Physics. A single-player puzzle game needs no Netcode. A
shooter replaces Physics with its own collision world behind `ISimWorld`.

### 3.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `MOD-1` | An engine module never references `Assembly-CSharp`. | The engine is copied into new projects. A reference to game code does not compile there. | [Built], compiler-enforced |
| `MOD-2` | SimCore does not reference Physics. They meet only through `ISimWorld`. An entity downcasts the world to the type it knows. | A game without 2D edges supplies another world. The loop does not change. | [Built] |
| `MOD-3` | Netcode does not reference SimCore. It carries opaque input edges. | The transport is not part of the simulation. It never sees a state. | [Built] |
| `MOD-4` | A reference points down, to the more stable module. No cycle exists between modules or between layers. | A cycle makes two modules into one module that cannot be ported alone. | [Built], cdec rule `no-cyclic-package-dependencies` |
| `MOD-5` | The model (the simulation) holds no Unity object: no `MonoBehaviour`, `GameObject`, `Transform`, `Time` or `Debug`. It keeps the Unity value types `Vector3`, `Quaternion` and `Mathf`. | The model must run with no scene: in a test, in a server, in a dry run. | [Approved]: the view side now (proposal 02), the entities later (GA-169/170) |
| `MOD-6` | C# namespaces do not follow the module split. `GameEngineCore.Sim.*` spans modules. | A namespace change breaks serialised references in scenes and assets. | [Built] |

cdec (`.cdec/rules.yaml`) holds these rules as gates. `cdec check` runs them. Do not weaken a
rule to pass the gate.

---
## 4. Entities

Deep dives: `SimCore/Documentation~/01-simulation-engine.md`, `docs/subsystems/14-character-composition.md`.

### 4.1 What an entity is

An entity is three things:

| Part | What it is | Example |
|---|---|---|
| An id | `EntityId`, a `uint`. It does not change for the life of the session. | `EntityId(104)` |
| A state struct | A value type that implements `IEntityState`. It holds all mutable data of the entity. | `NpcState`, `BuffState`, `MenuState` |
| A logic object | It reads the state and the input, and returns the next state. It holds no mutable data (`DET-3`). | `NpcFsmStep`, `MenuFsmStep` |

The loop sees an entity through `ISimEntity`:

```csharp
public interface ISimEntity
{
    EntityId Id { get; }
    IEntityState GetState();
    void SetState(IEntityState state);          // the rollback path
    void Tick(float fixedDeltaTime, ISimWorld world);
    void OnRegistered(SceneManager manager);
    int  TickOrder => 0;
    bool IsActive  => true;
    IReadOnlyList<SpawnCommand>   PendingSpawns   { get; }
    IReadOnlyList<DespawnCommand> PendingDespawns { get; }
    IReadOnlyList<SimEvent>       PendingEvents   { get; }
}
```

`Tick` has no input parameter. An entity that reads input owns its command source (section 7).

### 4.2 Everything that changes over time is an entity

| Thing | Why it is an entity | Status |
|---|---|---|
| Characters, enemies, projectiles, hazards, platforms, triggers | They change over time. | [Built] |
| Status effects (buffs) | An effect has its own life: an id, a source, a duration, stacks. A slot in its target cannot hold a source or an order. | [Built] |
| Cosmetic effects (VFX) | An effect animates over time. Only an entity rolls back (`DET-11`). | [Built] |
| Game variables | A variable that a menu or a trigger writes changes the game. It must roll back. | [Approved] |
| Menus and dialogue | A menu reads input and changes the game. It must roll back and replay like any other reader of input. | [Approved] |

### 4.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `ENT-1` | Each entity has a stable id. A scene entity gets an authored id. A pooled entity gets its id when its pool warms, once, in a fixed order. | A rollback and a replay find each entity by id. An id that depends on spawn order changes in a corrected timeline. | [Built] |
| `ENT-2` | Pool each entity type that spawns during play. Warm each pool to its worst case before tick 0. | A spawn takes a free object from its pool and needs no allocation. Pool growth is a fallback: the new objects and their ids do not roll back. | [Built] |
| `ENT-3` | A spawn and a despawn are data: `SpawnCommand` (with an opaque `int` pool key) and `DespawnCommand`. The loop applies them after all entities ticked. | No entity sees a half-made peer. A spawn in a re-simulated tick spawns again with the same data. | [Built] |
| `ENT-4` | A pooled entity implements `IPooledEntity`: `Activate(in SpawnParams)` writes its whole state, and `Deactivate()` hides it. | A reused object must not carry data from its last life. | [Built] |
| `ENT-5` | Build a state struct from cores. A core is a small struct that many entity types share: `FsmCore`, `AnimCore`, and the bounds, combat and motion cores. Each core has its own `SimulationEquals`, except `AnimCore`. | Shared machinery reads a core and does not care which entity holds it. `AnimCore` is view data: two states that differ only in animation are the same game. | [Built] |
| `ENT-6` | An entity initialises its state from its own authored fields and its root transform, never from a child model. | The avatar is a view asset. A change to a model must not change the game. | [Built], `CharacterDecouplingTests` |
| `ENT-7` | Before you add an entity type, a state or a handler, answer three questions. Does a shared behaviour already do it with other options? Does a table row do it? Does an existing entity do it with other content? Add new code only if all three answers are no. | Different content must not get a different engine component. | [Built], by review |
| `ENT-8` | Entities are plain C# objects that the engine builds from baked level data. A `MonoBehaviour` is only an authoring component or a view. | The model must run with no scene (`MOD-5`). | [Approved], GA-169/170 |

### 4.4 Interfaces of an entity

An entity implements only the interfaces that it needs.

| Interface | Module | An entity implements it when | Status |
|---|---|---|---|
| `ISimEntity` | SimCore | Always. | [Built] |
| `IEntityState` | SimCore | Its state struct, always. | [Built] |
| `IEntityIdAssignable` | SimCore | A factory or a baker gives it its id. | [Built] |
| `IPooledEntity` | SimCore | It spawns during play. | [Built] |
| `ICommandConsumer` | SimCore | It reads input from a player slot. | [Built] |
| `IInputDependent` | SimCore | It reads input, and the verifier can skip a correction to a button that the entity does not read. | [Built] |
| `IPredictableEntity` | SimCore | The verifier can run one dry tick of it on a copy. | [Built] |
| `ITriggerListener` | SimCore | A trigger volume tells it about an enter, a stay or an exit, inside the tick. | [Built] |
| `ICombatTarget` | Combat | It has a hurt box and takes damage. | [Built] |
| `FreezesWorld` / `TicksWhileFrozen` on `ISimEntity` | SimCore | It stops the world while it is open (a menu), or it ticks while the world is stopped. | [Approved] |

---

## 5. State and history

Deep dives: `SimCore/Documentation~/01-simulation-engine.md`, `SimCore/Documentation~/06-rollback-and-netcode.md`.

### 5.1 The snapshot

After each tick, the loop copies the state of each entity into a `StateSnapshot`:

```
StateSnapshot
  States      Dictionary<EntityId, IEntityState>   a copy of each state struct
  InputReads  the buttons that each entity read in this tick (for the verifier)
  Events      the events of this tick, with their source entity   [Approved]
```

`LayeredStateHistory` keeps the snapshots in two layers:

| Layer | Holds | Why |
|---|---|---|
| A dense ring | Each tick of the last ~5 s. | A rollback goes to a recent tick. |
| Keyframes | Ticks 0, W, 2W, 4W, 8W ... for ever. | A replay or a debug tool can reach any tick: it restores the nearest keyframe and simulates forward. |

### 5.2 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `STA-1` | The snapshot is the state at the end of a tick. A restore of the snapshot of tick `t` gives the start of tick `t + 1`. Use one meaning for each tick number in all code. | An off-by-one between the writer and the reader re-runs a tick, or skips one. | [Built] |
| `STA-2` | `SimulationEquals` compares the fields that change the game. It leaves out view data (`AnimCore`). | The verifier and the tests use it to decide if two timelines are the same game. | [Built] |
| `STA-3` | `SceneManager.RewindTo(tick)` is the rewind for a caller **between** two ticks. It restores the states and moves each command source back to the matching tick. A correction inside `FixedUpdate` uses `RewindInsideTick`, which does not move the sources. | A mix of the two reads each later input one tick early. | [Built] |
| `STA-4` | A rewind truncates the history after the target tick. A re-simulation writes new snapshots for each tick again. | The ticks after the target belong to the old timeline. | [Built] |
| `STA-5` | `SceneManager.PublishFrame(tick)` writes the current states as the frame of `tick`, and truncates the newer frames. A tool that sets states from outside the loop calls it. | The view reads frames (section 10). A state set from outside is invisible until it is a frame. | [Approved] |
| `STA-6` | The snapshot holds the events of its tick. An entity clears its own events at the start of its tick. | The view reads events from frames, so a rollback replaces them with the corrected events. | [Approved] |

Budget the snapshot early. Size = entities × bytes per state. Time = one copy per tick plus one
per re-simulated tick. Keep the state structs small, and keep strings rare (section 2.2).

---

## 6. Finite state machines

Deep dives: `docs/subsystems/14-character-composition.md`, the NPC pilot walkthrough
`docs/architecture/review-npc-pilot.yaml`.

One FSM design serves every entity that has modes: characters, enemies, turrets, menus. The
states and the transitions are content. The machinery is engine.

### 6.1 The parts

| Part | What it does | Status |
|---|---|---|
| `FsmCore` | The FSM data in the state struct: `StateId`, `PreviousStateId`, `ElapsedFrames`, `RngState`. | [Built] |
| A state-id enum for each archetype | The names of the states, for example `NpcFsmState`, `MenuFsmState`. | [Built] |
| The transition table (a static routing map) | `FindTransition(state, input, context)` returns the next state id, or none. It is pure. It never reads a state object. | [Built] (`Evaluate`), [Approved] rename to `FindTransition` (GA-157) |
| The state change | `Apply(old, new)` runs the exit of the old state and the entry of the new one. It resets `ElapsedFrames` and stores the previous state. | [Built] |
| `IFsmState<TState, TContext>` | One sealed class for each state, with `Tick(ref state, in context)`. It holds only `readonly` configuration. | [Approved] (proposal 01) |
| `FsmStateTable<TStateId, TState, TContext>` | Maps a state id to its state object. The key is the enum, converted with `UnsafeUtility.EnumToInt`. | [Approved] (proposal 01) |
| The emissions table | For a state and its `ElapsedFrames`, returns the spawn commands of this tick. | [Built] (`PlayerStateEmissions`) |
| The animation selection | For a state, returns the animation id. The tick advances `AnimCore.AnimFrame`. | [Built] |

### 6.2 One tick of an FSM entity

```
1. Pre-steps          buffers that the transitions read (an input buffer, a contact refresh)
2. FindTransition     pure predicates → the next state id, or none
3. Apply              OnExit(old) → OnEnter(new), ElapsedFrames = 0, PreviousStateId = old
4. Dispatch           table[StateId].Tick(ref state, in context)
5. Emissions          spawn commands for (StateId, ElapsedFrames)
6. Animation          AnimId from the state; AnimCore.Advance
```

The order is engine. The content of each step is per archetype. The tick context of an
archetype (for example `NpcTickContext {Sense, Collision, FixedDeltaTime}`) holds what the
states read, built once for each tick.

### 6.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `FSM-1` | The state id lives in `FsmCore.StateId`. Nothing else decides which state runs. | One field rolls back, and the right state runs after a restore. | [Built] |
| `FSM-2` | State ids have regions. 0–15 are core states that every archetype shares (`None`, `Hit`, `Frozen`, `Dead`). Each archetype has its own region: player 16–63, NPC 64–95, turret 96–127, next free 128. | A shared system (damage, freeze) sets a core state on any entity. Two archetypes never read each other's ids by mistake. | [Built] |
| `FSM-3` | State `None = 0` is unreachable. A struct that starts with zeros is not a valid state. | A missing initialisation shows at once and does not hide in a real state. | [Built] |
| `FSM-4` | A transition is a pure predicate on state, input and context. It does not change data. Data changes go in `OnEnter`, `OnExit` and the state tick. | A dry run and the verifier call predicates on copies. A predicate with a side effect changes the copy and the live state differently. | [Built] |
| `FSM-5` | The routing map never reads a state object. A state object never chooses the next state. | One place decides "where next", and one place decides "what now". Each is testable alone. | [Approved] |
| `FSM-6` | A state class is sealed and configured once, in its constructor, from authored data. Its fields are `readonly`. | A rollback restores structs, not objects (`DET-3`). cdec tags it `stateless(mode=init, deep)`. | [Approved] |
| `FSM-7` | A state chooses what it spawns, on which of its own frames. The animation does not decide. A state may read the animation playhead as one input. | A frame of a skill is a gameplay fact. A re-timed clip must not move it. | [Built] |
| `FSM-8` | A cross-fade between two animations comes from `AnimCore.OutgoingAnimId` and `OutgoingAnimFrame`. The view derives the blend. Nothing remembers it outside the state. | A rollback then corrects the pose and the blend. | [Built] |
| `FSM-9` | A state id does not go into a save file. A save holds variables and facts, not FSM positions. | A new state shifts the ids. An old save must still load. | [Built] |
| `FSM-10` | Each entity type uses this one FSM design, including menus (proposal 03). | One machine to learn, to test and to debug. | [Approved], GA-158 |

> **Example (reference game).** The player FSM evaluates a jump buffer before the transitions,
> so a buffered press is visible on the same tick (step 1). The attack moves are rows in
> `MoveTable`, and one `MoveHandler` runs any row: fifteen attacks are fifteen rows, not fifteen
> handlers. `Helpless` is a state, not a flag, so each gate that reads the state already blocks
> it. Detail: `CLAUDE.md`, section "The moveset".

---
## 7. Input

Deep dives: `Inputs/Documentation~/02-input-system.md`, `Inputs/README.md`.

### 7.1 The two logs

Each `CommandSource` keeps two logs with the same index:

| Log | Holds | Who writes it |
|---|---|---|
| `rawHistory` | The device edges of each tick: presses and releases only. | The device, a network packet or a recording. |
| `commandsHistory` | The commands that gameplay reads: held buttons carried forward, `hold_frames` counted. | Only `CommandSource.Integrate(previous, raw)`. |

One function builds the second log from the first, live and in each rebuild. A live log and a
rebuilt log are thus the same, bit for bit. A recording, a quick save and a network correction
carry the **raw** log.

### 7.2 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `INP-1` | The raw log is the truth. The command log is derived from it by `Integrate`, and by nothing else. | Two ways to build the command log give two games. | [Built] |
| `INP-2` | A command source pads both logs with `frame_delays` empty ticks (default 5, set per `InputRoute`). Input committed at tick `t` is read at tick `t + frame_delays`. | Delay hides network latency. Most remote inputs arrive before a peer reads them, so most predictions never need a correction. | [Built] |
| `INP-3` | An entity reads the current tick through `CommandSnapshot`, which wraps `ReadCommand(-1)`. That index resolves to `current_frame - 1` for any delay. | One read path for every source and every delay. | [Built] |
| `INP-4` | An entity owns its source. It implements `ICommandConsumer` with a `PlayerSlot`. The loop resolves the source by slot at start. The loop has no input parameter. | The same scene runs as single player, local co-op or network play. Only the routes change, never the entities. | [Built] |
| `INP-5` | `InputRoute` decides the source of a slot: `Local`, `Recorded` or `Network`. `CommandSourceFactory.Build` makes it. | A replay, a bot and a remote player are the same interface to an entity. | [Built] |
| `INP-6` | A prediction carries the held buttons forward and adds no new press. | A player changes buttons on few ticks. A held direction stays held. | [Built] |
| `INP-7` | A press is consumed once. A buffer that consumes a press stores the tick of the press (for example `JumpBufferConsumedFrame`). A later tick ignores that press. | A buffered press must not fire two actions on two ticks. | [Built] |
| `INP-8` | Device values are quantised in the source. The simulation never reads a raw `float` from a device. | A float from a stick differs on each poll. Each difference is a misprediction. | [Built] |
| `INP-9` | Menus read the same committed input as gameplay, through `MenuInput.Read(source)`. A menu accepts the delay of its route. | A menu changes the game (section 15). Input that bypasses the log cannot replay. | [Approved] |
| `INP-10` | `MenuFocus` decides which entity owns the input of a slot while a menu is open. `MenuFocus.FenceTick` stops a press that opened the menu from acting on it too. | One press must not confirm a dialogue and attack in the same tick. | [Approved] |

> **Example (reference game).** The jump buffer scans the source history directly. It sees one
> tick ahead of `CommandSnapshot.Current`, for any `frame_delays`. That lead is how a dash-jump
> fires on the tick the dash ends. Code that scans the history directly must know this lead.

---

## 8. The tick loop and the clock

Deep dives: `SimCore/Documentation~/03-gameplay-loop.md`.

### 8.1 One tick

`SceneManager` runs the loop inside Unity's `FixedUpdate` at a fixed `simulationRate` (default 60 Hz).
It does not route input, and it does not know the concrete world: it holds an `ISimWorld` that
the injected `ISimWorldFactory` builds at start.

```
FixedUpdate
 1. UpdateCommandSources       each active source advances current_frame
 2. ApplyNetworkCorrections    LateInputVerifier; a real misprediction → RewindInsideTick
 3. TickAllEntities            world.BeginTick(); each entity in TickOrder: Tick(dt, world)
                               then the delivery phase: trigger signals to their listeners (section 11)
                               then the pending spawns and despawns
 4. WriteSnapshot              copy each state into LayeredStateHistory
 5. CommitCommandSources       each source commits the input of this tick
 6. AdvanceTick
```

### 8.2 Tick order

| `TickOrder` | Entities (reference game) | Why first |
|---|---|---|
| -100 | Moving platforms | A rider reads the platform delta of this tick. |
| -90 | Encounter gates | A gate opens or closes before a body touches it. |
| -70 | Effect (buff) entities | An effect ticks before its target folds it. A new grant never ticks in its grant tick. |
| -50 | Hazards | A hazard zone is in place before a body tests it. |
| 0 | Characters, enemies, projectiles, menus | The default. |
| 50 | Trigger volumes | A volume sees where each body ended the tick. |

The sort is stable: equal orders keep their registration order. Only two real order
dependences exist: per-tick shared data (platform deltas) and lifecycles (effects). Each other
read must follow `DET-7`.

### 8.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `LOOP-1` | The loop runs in `FixedUpdate`. The view runs in `Update` and `LateUpdate`, at any frame rate. | Unity calls `FixedUpdate` as many times as it needs to catch up. The simulation rate stays fixed when the frame rate changes. | [Built] |
| `LOOP-2` | `SceneManager` has `[DefaultExecutionOrder(-1000)]`. | The loop runs before each view component in a frame. A view never reads a frame from the tick before. | [Approved] |
| `LOOP-3` | One tick body serves the live loop, the rollback, the replay and the dry run. | A second body drifts from the first. A replay of a drifted body proves nothing. | [Built] |
| `LOOP-4` | A pause or a freeze is state. A menu with `FreezesWorld` stops the other entities. An entity with `TicksWhileFrozen` still ticks. The tick counter still advances. | A pause outside the state (for example `Time.timeScale`) does not roll back, and a replay does not see it. | [Approved]. `ISimPause` on `SceneManager` stays, but menus do not use it. |
| `LOOP-5` | To keep two peers on the same tick, change how often the step runs (skip or add a step). Never change the step duration. | A different `fixedDeltaTime` changes the results. | [Built] (`TickDriftTests`) |

---

## 9. Rollback and netcode

Deep dives: `SimCore/Documentation~/06-rollback-and-netcode.md`, `Net/README.md`,
`docs/Deterministic_Simulation_Philosophy.md` section 9.

### 9.1 What starts a rollback

A rollback has one trigger: a confirmed input differs from the input that a tick used. The
engine collects all corrections of a frame, then rolls back once, to the earliest tick that
must change.

### 9.2 Skip the rollbacks that cannot change the game

Most corrections cannot change the game. A stunned character reads no buttons. A character
in the air does not read the crouch button. A menu reads no attack button. `LateInputVerifier`
finds these corrections and accepts them with no rollback. It writes the corrected input into
the log, so the next re-simulation for another reason uses it.

The verifier knows which inputs matter from two sources:

| Source | What it says | Who writes it | Status |
|---|---|---|---|
| **Declared** — `IInputDependent.SubscribedCommands(state)` | The commands that an entity *can* read in a given state. A stunned state declares none. | The entity, as a pure function of its state. | [Built] |
| **Observed** — `InputReadLog` | The commands that an entity *did* read in a tick. Each read through the command source sets a bit. The snapshot of the tick stores the bits in `StateSnapshot.InputReads`. | The command source, during the live tick. The dry run switches it off. | [Built] |

The declared set is an upper bound, and it is cheap: no tick runs. The observed set is exact
for the tick that ran, so it skips more. Both must be correct for every state: a missing
command in a declared set, or a read that does not pass through the command source, is a
desync.

A correction names an input frame `F`, not a tick. With an input delay of `d` frames,
`CommandSnapshot.Current` reads frame `F` in tick `F + d − 1` (`INP-2`, `INP-3`). The history
scans (`PlayerTransitions.UpdateJumpBuffer`) read one frame further, so they see frame `F` in
tick `F + d − 2`. `PeekCommand` clamps each read to the frames committed so far. The first tick
that can see frame `F` is therefore `k = F + max(d, 2) − 2`. Below, `k` is that tick, never the
frame number.
`LateInputVerifier.Verify` tests each correction from cheap to expensive:

| Tier | Test | If it passes | Outcome counter |
|---|---|---|---|
| — not seen yet | No tick saw frame `F` yet: `k` is the current tick or later. The input delay absorbs the correction. | No rollback. | `StaticSkips` |
| 0 — equal | The corrected input of tick `k` equals the input in the log. | No rollback. | `StaticSkips` |
| 1 — declared | No entity on the corrected slot declares a changed command in its state. | No rollback. | `StaticSkips` |
| 2 — observed | No entity on the corrected slot read a changed command in tick `k`. | No rollback. | `ReadLogSkips` |
| 3 — dry run | `IPredictableEntity.DryTick` runs tick `k` again on a copy with the corrected input. `StatesSimulationEqual` calls the result equal to the stored state. | No rollback. | `DryRunSkips` |
| — | No tier passes. | `RewindTo` the earliest tick and re-simulate. | `Rollbacks` |

### 9.3 The gaps in the filter today

A read of the code (2026-12-22) showed five gaps. `LateInputVerifierTests` reproduced G1, G2
and G4 as failing tests, and the fixes of the same day closed them. G3 has no test yet. G5 is
open.

| # | Gap | Example | Fix |
|---|---|---|---|
| G1 | **A skip at tick `k` hides the later ticks.** A skip calls `CommandSource.UpdateInputAt(k)`, which re-integrates each later tick. The corrections for `k + 1` and later then compare with the re-integrated log, not with the input that the simulation used. Tier 0 calls them equal. | A remote player is stunned at tick `k`. The player presses Right at `k` and holds it. Tier 1 skips `k`. The stun ends at `k + 3`. The local simulation ran `k + 3` with no Right. The real game had Right. The peer is out of sync, and nothing reports it. | Before the re-integration, keep the input that each tick from `k` to the present used. After it, find the changed commands of each of those ticks. Skip only if no entity declared or read a changed command on **any** of those ticks. Each snapshot already holds `InputReads`. |
| G2 | **Tier 1 reads the wrong state.** It calls `SubscribedCommands` on the snapshot of tick `k`, which is the state at the **end** of `k` (`STA-1`). The entity read its input from the state at the **start** of `k`, the snapshot of `k − 1`. Tier 3 already uses `k − 1`. | An entity is idle at the start of `k` and reads Right. A hit during `k` puts it in `Hit`, which declares nothing. Tier 1 skips, but Right moved the entity in tick `k`. | Read the declared set from the snapshot of `k − 1`. |
| G3 | **Tier 3 tests one tick of one slot.** It compares only the entities of the corrected slot, for tick `k` only. | An equal state at the end of `k` does not prove the later ticks equal when the input of the later ticks also changed (G1). | Apply the G1 rule to tier 3: a dry run can only prove tick `k`. The later ticks still need tier 1 or tier 2 to pass. |
| G4 | **A frame number is used as a tick number.** A correction names an input frame `F`. The first tick that sees it is `F + max(d, 2) − 2` (section 9.2). The verifier tested ticks `F` and later, and dry-ran tick `F`. | Frame 8 arrives at tick 9 with `d = 3`. No tick saw it yet: the jump buffer of tick 9 sees it first. The verifier tested ticks 8 and 9, found Right declared, and rolled back. The input delay exists to absorb exactly this correction. | Test only the frames that a tick saw. Test each one at the first tick that saw it. A frame that no tick saw yet needs no rollback. The first fix used `F + d − 1` and missed the jump buffer, which sees the frame one tick earlier. `Test_JumpBufferSeesFrameOneTickEarly_RollsBack` caught it. |
| G5 | **A declared set omits commands that the tick reads.** `SubscribedCommands` is a function of the FSM state at the start of the tick. But one tick can change state and run the new state's handler, and `UpdateJumpBuffer` and the coyote timer run in every state. `InputDeclarationConformanceTests` sweeps every `PlayerFsmState` and every `CommandType` (45,900 cases). It finds 28 pairs in 13 states, for example: `Hit` and `Frozen` read the axes on the tick they end, the jabs read the axes on their last frame, `Dashing` reads Attack and Skill (dash attack), the air states read AxisUp, and 7 states read Jump through the buffer. The same sweep finds no read that `InputReadLog` misses. | A remote player holds Right through hitstun. Tier 1 skips the tick on which `Hit` ends, but the player moved on that tick. | Open, decision needed: remove tier 1 and rely on tier 2, which the sweep proves sound, or correct the table and keep the sweep as its guard. |

The fix: `Verify` keeps the input of each frame from `F` to the newest frame that a tick saw,
applies the correction, and proves each changed frame at the first tick that saw it,
`t = frame + max(d, 2) − 2`, with tier 1 (the snapshot of `t − 1`) or tier 2 (the snapshot of
`t`). The dry run proves only the first frame, on the corrected log. It needs `d ≥ 2`: below
that, the live tick clamps the scans and the view does not. `DryRunCommandSourceView` was
checked and is correct: it works in tick numbers, and the live log index of a tick equals its
tick number. The defect was the caller, which passed a frame number as the tick.

A rollback still goes to tick `F`, which is `max(d, 2) − 2` ticks earlier than necessary. This
is safe for every `d`, because `RewindTo` re-simulates every tick after it. The upgrade is to
return `F + max(d, 2) − 2`.

The "not seen yet" skip holds only while no tick reads past `current_frame`. `PeekCommand`
clamps a read to the last committed frame, not to `current_frame`, so the API allows a read of
the whole padded delay. Nothing does that today. Decide: write it as a rule, or clamp
`PeekCommand` to `current_frame`.

Status: fixed in the working tree, not committed. Still open: a test of G3 with an entity that
supports a dry run, and G5.

### 9.4 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `NET-1` | A filter tier may say "no rollback" only when it can prove it. When it cannot decide, roll back. | A wrong skip is a desync. An extra rollback only costs time. | [Built] for G1, G2 and G4 (`LateInputVerifierTests`); G3 untested; G5 open |
| `NET-2` | A corrected input at tick `k` also changes the input of each later tick, because prediction carries forward. A skip is valid only if it holds for tick `k` **and** for each later tick whose input changed. | A skip that tests only tick `k` misses a held button that a later tick reads. | [Built] (`LateInputVerifierTests`) |
| `NET-2a` | A declared set (`SubscribedCommands`) is evaluated on the state that read the input: the snapshot of `k − 1`. | The state at the end of a tick can declare less than the state that read the input. | [Built] (`LateInputVerifierTests`) |
| `NET-2b` | Each read of input in the simulation goes through the command source, so `InputReadLog` sees it. An entity never caches a command in its logic object. | A read that the log does not see makes tier 2 skip a correction that mattered. | [Built], by convention |
| `NET-2c` | A skip never accepts a state difference. Each tier proves that the simulation with the corrected input gives the same states. | Peers converge only if each peer computes the same states from the same confirmed input (`NET-5`). | [Built] |
| `NET-3` | The history ring holds more ticks than the prediction window. A correction older than the ring is a protocol error. | A tick that is not in the ring cannot be restored. | [Built] |
| `NET-4` | The transport sends input on an unreliable channel. Each packet carries the last 8 ticks of input (`NetProtocolConfig.InputRedundancy`). | A resend arrives too late. Redundancy makes a lost packet free. | [Built] |
| `NET-5` | The confirmed input of each player and each tick is one value, the same on each peer. | It is the condition for two peers to converge. | [Built] |
| `NET-6` | A peer waits when it is more than the prediction window ahead of the latest confirmed remote input. | The window bounds the worst rollback, and with it the worst cost of a frame. | [Open]: check the session layer before a release |
| `NET-7` | Peers exchange a hash of a fully confirmed tick, at a fixed interval, to find a desync. | A hash of a predicted tick means nothing. | [Open]: needs a fast serialiser (section 2.2) |
| `NET-8` | A recording holds confirmed input only. A session with a rollback in it is not a baseline for a test. | A recording of a predicted timeline replays a game that did not happen. | [Built] (`18-session-recording.md`) |

### 9.5 Extension: skip by outcome, not by state [Open]

Sections 9.2 to 9.4 skip a rollback only when the **state** cannot change. A larger class of
corrections changes the state but not the **outcome** of an interaction.

> **Example.** A remote player walks straight into the path of a projectile. The confirmed
> input shows a small step to the side at tick `c`. The player is still inside the
> projectile's path at the hit tick `H`, so the hit lands in both timelines. To dodge, the
> player had to change input before a tick `H − k`. A cheap test can estimate `k` from the
> player's speed and the size of the projectile. A correction for a tick after `H − k` cannot
> change the hit.

**The constraint: peers must converge, not only agree on the outcome.** A peer that skips
this correction keeps the player at a slightly different position. That difference does not
disappear. `DamageInfo` mixes a radial knockback from `targetPos − sourcePos`, so a different
position gives a different knockback, a different path, and a larger difference each tick.
A skip that is right 99 % of the time still makes a desync once in each hundred skips, and a
session makes thousands of corrections.

The idea is therefore safe only in forms where every peer simulates the same input:

| Form | How | Convergence | Cost |
|---|---|---|---|
| A. **Authority rejection** | The host, as the input authority, decides the confirmed input of a late frame. Inside a committed window of an outcome, it confirms the **prediction** for the changed commands instead of the late real input. The decision becomes input data, broadcast to each peer. | Yes: each peer simulates the same confirmed input (`NET-5`). | Fairness: the late player loses those inputs. The player that sent them rolls back its own simulation once (override repair). |
| B. **Exact bound** | Compute the set of positions that the target can reach from tick `c` to `H` with any input: speed × ticks × `dt` from the folded stats, plus each dash and each instant escape (invincibility, block). If the hit covers the whole set, no input can avoid it. | Not a gate alone. It is the proof that form A uses. | A small geometric test for each interaction kind. |
| C. **View only** | The model still rolls back. The view keeps an effect whose key (tick, source, kind) still exists in the corrected timeline, and does not cancel it and play it again. | Yes: the model is unchanged. | Small. It removes most of what a player sees of a rollback. |
| D. **Game rule** | The game itself commits an outcome in the state (for example, a projectile locks its target at a tick). | Yes: it is part of `Step` on each peer. | A design choice, not a filter. |
| E. **Peer-local lossy skip** | Each peer skips on its own estimate. | **No.** Permanent divergence. | Rejected, unless the contract becomes eventual consistency with a desync hash and a resync (items 3 and 5 of `docs/Engine_Open_Decisions.md`). |

In form A, a probability score is acceptable. The score decides **which** late inputs the host
rejects, not whether the peers converge, because the decision travels as input. A wrong score
costs fairness (a dodge that the host did not allow), never a desync.

| Id | Rule | Reason | Status |
|---|---|---|---|
| `NET-9` | Only the input authority may accept a state difference, and only by changing the confirmed input. No peer skips a rollback on an estimate. | An estimate on one peer is a desync. A changed confirmed input is the same game on each peer. | [Open] |
| `NET-10` | An overridden own input is repaired with a local rollback: the confirmed edges replace the local raw edges, the source re-reads the held state of the device, and the simulation rewinds to the overridden tick. | Form A creates overrides on purpose. The player that sent the input must converge too. | [Open]: today `OnOwnInputOverridden` only writes an error |

The analysis, the order of work and the recommendation are in item 6 of
`docs/Engine_Open_Decisions.md`.

### 9.6 Topology

The reference game uses a relay server and a host. The server forwards packets and never
simulates. The host is the input authority: `HostInputReconciler` decides the confirmed input of
each slot, and `TickDriftRegulator` keeps each peer within 3 ticks of the host. It scales the step
rate by 1 % and never changes the step duration (`LOOP-5`).

### 9.7 The GGPO mapping

| GGPO concept | This engine |
|---|---|
| Save state | `WriteSnapshot` into `LayeredStateHistory` |
| Load state | `RewindTo` / `RewindInsideTick` |
| Advance frame | One tick of `SimLoop` |
| Input delay | `frame_delays` per route |
| Prediction | `Integrate` carry-forward |
| Rollback filter | `LateInputVerifier` tiers 0–3 (section 9.2) |
| Time sync | Tick drift correction in the session layer |

---

## 10. Model, view and the Unity strategy

Deep dives: `Presentation/Documentation~/08-presentation-layer.md`, the walkthrough
`docs/architecture/review-view-frames.yaml`, `docs/architecture/cdec-refactor-plan.md` section 12.

### 10.1 The decision

The simulation is the **model**. Unity is a **view** of it. A view layer translates each state
into what a Unity `GameObject` needs: position, rotation, scale, animation, colour. The model
runs at its fixed rate. Unity draws at any frame rate.

| Question | Decision | Status |
|---|---|---|
| How far is the model separated? | No Unity objects in the model. It keeps `Vector3`, `Quaternion` and `Mathf`. | [Approved] |
| Where do levels come from? | Unity scenes, baked to data. The model builds its entities from the data. | [Approved], GA-169/170 |
| Which clock drives the model? | Unity `FixedUpdate`. Only the order of the reads changes. | [Approved] |
| Which side changes first? | The view side now (proposal 02). The entities later. | [Approved] |

### 10.2 The parts

| Part | What it does | Status |
|---|---|---|
| Frames | The history of section 5. A frame is the snapshot of one tick, with its events. | [Approved] |
| `SimFrames.TryGetPair(out previous, out current, out alpha)` | Gives the view the two newest frames and the interpolation factor between them. | [Approved] |
| `SimFrames.CollectEvents` | Gives the view the events of each frame after its cursor. After a rewind, the cursor resets to `min(cursor, newest)`. | [Approved] |
| `ViewState` | A plain struct: position, rotation, scale, animation id and time, colour, visibility. | [Approved] |
| A projection (`PlayerViewProjection.Project`) | A pure function: (previous state, current state, alpha, content) → `ViewState`. | [Approved] |
| `RenderBridge<TState>` | A `MonoBehaviour` that reads the frames in `Update`, calls the projection, and applies the `ViewState` to its transform, its animation player and its materials. Reflex injects `SceneManager` through `Construct`. | [Built], to change |
| `DeterministicClipPlayer` | Samples a Unity `AnimationClip` at an explicit time through a `PlayableGraph`. The `Animator` is only the output. | [Built] |
| `SpriteAnimationSet`, `ModelAnimationSet` | Map an animation id and a tick playhead to a sprite frame or a clip time. | [Built] |

### 10.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `MVC-1` | A view never writes to the model. | A write from the view is an input that no log holds. | [Built] |
| `MVC-2` | A view reads frames, not live entity objects. It reads in `Update`. | A frame is complete and consistent. A live entity can be in the middle of a re-simulation. | [Approved] |
| `MVC-3` | A projection is a pure function, with a unit test. The `MonoBehaviour` only applies its result. | The translation from state to picture is testable with no scene. | [Approved] |
| `MVC-4` | The view interpolates between the two newest frames with `alpha`. It never extrapolates into a tick that did not run. | An extrapolation draws a future that a rollback can delete. | [Approved] |
| `MVC-5` | No free-running `Animator` exists. The pose comes from the animation id and the tick playhead in the state. | A rollback then corrects the pose. | [Built] |
| `MVC-6` | The view consumes each event of a frame once. A rollback drops the events of the corrected ticks. A re-simulated tick does not replay its events to the view. | A sound or a flash plays once. A corrected timeline does not play its events twice. | [Approved] |
| `MVC-7` | Smoothing of a visual jump after a rollback lives only in the view. | The model must stay exact. | [Open]: no view smooths a correction today. |
| `MVC-8` | A cosmetic colour (a hit flash, a status tint) is a projection of state: an effect entity, a tick stamp. | Colour over time follows `DET-11`. | [Built] |
| `MVC-9` | The camera reads model data (`CameraCue`, `CameraDirective`). The camera rig is a view. | A camera change that a trigger starts must replay. | [Approved], GA-168 |
| `MVC-10` | The debug overlay is a one-way tap. `SimDebugCapture` records during a tick. Simulation code never reads it. | A debug read becomes an input, and rollback breaks. | [Built] |

### 10.4 What the view does in one frame

```
FixedUpdate × n   SceneManager runs n ticks, writes n frames            (order -1000)
Update            each RenderBridge:
                    SimFrames.TryGetPair → previous, current, alpha
                    ViewState v = Projection.Project(previous, current, alpha, content)
                    Apply(v) → transform, DeterministicClipPlayer, materials
                    SimFrames.CollectEvents → sounds, effects, HUD changes
LateUpdate        camera
```

---
## 11. Events

Deep dive: `SimCore/Documentation~/07-event-system.md`.

Two realms exist. Do not mix them.

| Realm | Who reads it | When | Carrier | Status |
|---|---|---|---|---|
| **Simulation** | Other entities | Inside the tick, in the delivery phase (11.2) | `TriggerEventBus.Dispatch` to each `ITriggerListener`; deferred buffers such as `BuffOpBuffer` | [Built] |
| **View** | Sounds, effects, HUD, camera | In `Update`, from frames | `SimEvent` in `PendingEvents`, stored in the frame; `TriggerEventBus.Publish` to subscribers | [Built], [Approved] frames carry the events |

The rest of this section is about the simulation realm.

### 11.1 The order problem

An event goes from a producer to a listener. Entities tick one after the other, in a fixed
order (`DET-6`). If the producer delivers an event at the moment it produces it, the order of
the two entities decides what the listener sees:

- The listener ticks **after** the producer. It sees the event in the same tick.
- The listener ticks **before** the producer. Its tick is over when the event comes. It sees the
  event one tick later, or never, if the producer clears its buffer first.

Both results are deterministic, because each machine computes the same order. But they are two
different games, and an accident chooses between them:

- Two entities with the same `TickOrder` keep their registration order, which comes from the
  scene scan (`DET-6`). A change to the scene file can change the game.
- Two players are not equal. The one that ticks first acts on the other with no delay.
- A trade can break. A and B hit each other in the same tick. A ticks first and puts B in `Hit`,
  so the attack of B does not happen. With the reverse order, the attack of A does not happen.
- A golden fixture fails after an unrelated change to the scene, because the order changed.

`TickOrder` does not solve this. It puts one producer before one listener. Two entities that
listen to each other cannot both tick first (`DET-7`).

### 11.2 The rule: produce in the tick, deliver after it

Divide the entity step of each tick into two phases.

```
TickAllEntities
 3a. Tick phase       each entity in TickOrder: Tick(dt, world)
                      an entity reads its peers and writes only its own state
                      it appends events, spawns and despawns to its own outbox
 3b. Delivery phase   collect the events of all outboxes
                      sort them by (producer EntityId, emission sequence)
                      deliver each event to its listeners, in listener EntityId order
 3c. Spawns, then despawns
```

No entity receives an event before each entity has ticked. At the start of the delivery phase,
all events of the tick exist, and the sort key decides their order, not the tick order. The
problem of section 11.1 therefore cannot occur.

Example: a pressure plate `P` produces `Pressed` in tick `T`, and a gate `G` listens to it.

| Step | Order `P`, `G` | Order `G`, `P` |
|---|---|---|
| Tick phase of `T` | `P` ticks and appends `Pressed`. `G` ticks and sees nothing. | `G` ticks and sees nothing. `P` ticks and appends `Pressed`. |
| Delivery phase of `T` | `G` receives `Pressed` and sets a field in its state. | `G` receives `Pressed` and sets a field in its state. |
| Tick phase of `T + 1` | `G` opens. | `G` opens. |

The two orders give the same game.

The cost is one tick. A listener reacts in the delivery phase of tick `T`, but it acts (moves,
opens, attacks) in its tick `T + 1`. At 60 Hz that is 17 ms, and it is the same for each
listener.

### 11.3 What a reaction can do

A reaction is the code that a listener runs in the delivery phase. Three limits keep the
delivery phase closed.

1. **A reaction writes only the state of its listener**, and the spawn and despawn lists of its
   listener. It does not call a method that writes another entity. Such a call is a new
   delivery at once, and the problem of 11.1 comes back inside the delivery phase.
2. **A reaction emits no simulation event.** To tell other entities, the reaction sets a field
   in the state of its listener. The next `Tick` of the listener reads the field and emits the
   event. Each hop of a chain thus costs one tick, and the chain is in the snapshot at each
   step. Example: a plate is pressed in `T`, the gate opens and emits `Opened` in `T + 1`, and
   the wave spawner starts in `T + 2`.
3. **No event outlives its tick.** Each producer clears its outbox at the start of its tick, and
   no code reads an outbox in a later tick. Events therefore need no place in the snapshot.
   Each fact that must reach a later tick is in a state struct (`DET-2`, `DET-8`).

A listener can receive several events in one tick, in delivery order. If the result depends on
that order, the reaction does not apply the events one after the other. It folds them by a
declared rule, as the stat fold does (section 14). For hits: add the damage, keep the longest
stun, and keep the knockback of the strongest hit. Break a tie by the `EntityId` of the
attacker.

### 11.4 Interactions are events

A hit is an event from the attacker to the target. A status effect that a hit grants is an
event too. The same two phases apply:

1. **Tick phase.** The attacker writes its hitboxes for this tick into its outbox. It does not
   touch a target.
2. **Delivery phase.** The engine tests each hitbox of the tick against each hurtbox, after all
   bodies moved. It delivers each `HitInteraction` to its target, and the result (landed or
   not, damage dealt) back to the attacker. Grants on hit go through `BuffAuthority.Grant` in
   this phase.

A trade now works. Both attacks exist before the engine applies either, so both land. The new
effect entity ticks first in `T + 1`, before its target folds it, as `BUF` already requires.

The attacker reads the result of its hit in the delivery phase of `T`. It acts on the result in
`T + 1`, as it does today: a chain needs `CancelFlags.OnHit`, and transitions run at the start
of a tick.

### 11.5 Confirming a hit

Many mechanics depend on the answer to one question: did this hit land on that target? A
combo cancels into the next attack only on a hit. An attack grants a debuff only on damage.
A move costs more recovery on a whiff. A counter-hit opens a longer combo. Each of these
patterns uses the same mechanism, in four parts.

**1. A hit resolves once, in two fixed steps.** Both steps run in the delivery phase of the
tick that made the hitbox.

```
Delivery phase of tick T, for each hit, sorted by (target EntityId, attacker EntityId, hitbox id):
 step 1  the target applies the hit and returns the outcome
         (its gates decide: invincible, block, armour, counter-hit; section 13.3)
 step 2  the engine gives the outcome to the attacker, to its credited owner,
         and to the listeners of hit outcomes
then     grant requests and spawn requests, drained by their one owner (DET-13)
```

The target decides the outcome, because only the target knows its invincibility, its guard and
its current move. The engine, not a reaction, carries the outcome to the attacker. Step 2 is
therefore a fixed part of the pipeline, not a new event that a reaction emits (`EVT-7`).

**2. The outcome is a kind, not a flag.** A mechanic names the kinds it accepts.

| Kind | Meaning | Example of a mechanic that accepts it |
|---|---|---|
| No record | No hitbox overlapped the target: a whiff. | Whiff recovery. |
| `Absorbed` | Overlap, no effect: invincibility or a dodge. | None. Nothing triggers. |
| `Blocked` | The target guarded. Chip damage only. | Block-string pressure, guard meter. |
| `Landed` | Damage applied. | Chains, debuffs on hit, meter gain, lifesteal. |
| `CounterHit` | Landed during the startup of the target's own attack. | A longer stun, a counter-only cancel. |
| `Killed` | The hit took the last health. | On-kill effects, the end of a combo counter. |

**3. A confirmation is state, not a message to remember.** Step 2 writes the outcome into the
`AttackResult` of the attacker. `AttackResult` is scoped to the current move: the state change
that enters a move clears it (`AttackResult.Begin`). Step 1 writes into the state of the target
(health, stun, `HitRecord`). A mechanic reads that state in a later tick. No mechanic waits
for an event or keeps one. A rollback restores the confirmation with the rest of the state,
and the re-simulation builds it again.

**4. Each consequence goes to the entity whose state it changes.**

| The consequence changes | Who applies it | Where |
|---|---|---|
| The attacker (a cancel window, meter, a heal, its own hitstop) | The attacker, from its `AttackResult` | Its next tick, or its step-2 reaction |
| The target (damage, stun, knockback, its own hitstop, consumed marks) | The target | Step 1 |
| A new entity (a debuff, a buff on the attacker, an impact effect, a follow-up projectile) | One owner, from a request | After the delivery phase: `BuffAuthority` for grants, the factory for spawns |
| A third party (an aura that reacts when an ally takes a hit, a passive that counts kills) | The third party, as a listener of hit outcomes | Its step-2 reaction writes its own state; it acts in its next tick |

#### One hit through the ticks

A jab (`Skill_Jab1`) lands on an enemy in tick `T`. Its row has `CancelFlags.OnHit`, `ChainsTo`
`Skill_Jab2`, and an `on_hit_buff` of `Vulnerable`.

| When | What happens |
|---|---|
| Tick phase of `T` | The player ticks and writes the jab hitbox into its outbox. The enemy ticks. The order does not matter. |
| Delivery, step 1 | The enemy applies the hit: damage, stun, knockback. Outcome: `Landed`. |
| Delivery, step 2 | The player's `AttackResult` records `Landed` for the jab hitbox. The row asks for `Vulnerable`, and the outcome is `Landed`, so the engine queues a grant request. |
| After delivery | `BuffAuthority` spawns the `Vulnerable` effect entity on the enemy. |
| Snapshot of `T` | It holds the damaged enemy, the confirmed jab and the new effect entity. |
| Tick `T + 1` | The effect entity ticks first (`TickOrder` -70). The enemy folds it and runs `Hit`. The player's transitions read `AttackResult.AnyEffective`. If Attack is pressed inside the cancel window, the player enters `Skill_Jab2`. |

The earliest tick in which an attacker can act on a hit is the tick after the hit. A cancel
window that closes on the frame of the hit therefore never opens. No test checks the windows of
the move table against this yet (conformance test EV-03).

#### Common patterns

| Mechanic | It reads | It acts | Status |
|---|---|---|---|
| Chain or cancel on hit (combos) | `AttackResult.AnyEffective` of the current move | Transition in the next tick, inside the cancel window of the row | [Built] (`MoveTransitions`) |
| Whiff penalty | No `Landed` outcome in `AttackResult` when the move ends | `move.Duration(connected)` adds `WhiffRecovery`. An `Absorbed` hit counts as a whiff. | [Built] (`MoveTransitions`, expiry step) |
| Debuff on the target on hit | `on_hit_buff` of the row, and outcome `Landed` | Grant request after the delivery phase | [Built] in the attacker's tick (11.7). [Open]: the delivery phase |
| Buff on the attacker on hit, meter, lifesteal | The outcome, in the attacker's step-2 reaction | Writes the attacker's state, or queues a grant on itself | [Open] |
| Hitstop: both sides freeze for `N` ticks | The outcome, in both reactions | Each side sets its own freeze counter. Both freeze from `T + 1`, so they stay in step. | [Open] |
| Counter-hit and punish | The target's own move in step 1 | Outcome `CounterHit`. The attacker's row can accept it for a special cancel. | [Open] |
| Multi-hit moves, one hit per target per window | `HitRecord` of the target | Step 1 rejects a hit that is still on cooldown | [Built] |
| Consume a mark on hit (detonate) | The target's effect entities | Step 1 queues `BuffOpKind.ConsumeMarks` | [Built] |
| Combo counter and damage scaling | A counter in the target's state, reset when it leaves `Hit` | Step 1 scales the damage by the counter | [Open] |
| Projectile hits | The projectile is the source; its owner is the credited entity | The projectile's reaction handles pierce and despawn. The owner's `AttackResult` gets the credit for combos, meter and on-hit effects. | [Open]: projectiles hit nothing today |
| Effect that needs the target's identity (mark, then detonate on the same target) | A target id in the `AttackResult` slot | The attacker's next tick | [Open]: `AttackResult` holds hitbox ids, not targets |
| Hit spark and hit sound | The outcome | An effect entity spawned after delivery (it rolls back), or a view event keyed by (tick, attacker, target, hitbox) (`EVT-4`) | [Built] for the impact effect |

### 11.6 Rejected alternatives

| Alternative | Why not |
|---|---|
| Deliver at once, by a direct call or a C# `event` | The tick order decides the result (11.1). A call can also enter a listener while that listener ticks. |
| Put the producer before the listener with `TickOrder` | It works for one pair. Two entities that listen to each other have no correct order, and each new listener adds a constraint (`DET-7`). |
| Deliver in the next tick, from a mailbox | It is safe for the order, but the mailbox crosses a tick boundary. It must then be in the snapshot, and a list in a snapshot breaks `DET-14`. Each event also waits one more tick than in 11.2. |
| Repeat delivery rounds until no event is left | A chain then costs no tick. But the number of rounds has no limit, two listeners that answer each other never stop, and the cost of a frame is unknown. Keep it as an extension, if a one-tick hop is too slow for a game. |

### 11.7 What the engine does today

| Path | What happens | Status |
|---|---|---|
| Trigger signals | `TriggerVolumeEntity` appends to its signal list. `SimLoop.DispatchTriggerSignals` delivers after each entity has ticked, and the spawns run after it. The three listeners (`GateEntity`, `WaveSpawnerEntity`, `CameraSelectionEntity`) only set a field of their own state. `SimEntityBehaviour.Tick` clears the list at the start of the tick. | Correct. Order: producers in `_entities` order, listeners in registration order. The `EntityId` sort is open decision 9. |
| View events | `SimEvent` in `PendingEvents`. The view reads them in `Update`. | Correct (`EVT-2`). Not a simulation path. |
| Hits | `HitEmitter.ResolveAndDispatch` runs in the `Tick` of the attacker and calls `ApplyHit` on the target at once. `DamageProcessor` puts the target in `Hit` immediately. Players and enemies both have `TickOrder` 0, so the scene scan decides which one ticks first. | **Depends on the order.** A target that ticks after its attacker runs `Hit` in `T`. A target that ticks before it runs `Hit` in `T + 1`. A trade can cancel one of the two attacks. |
| Grants on hit | `HitEmitter` calls `BuffAuthority.Grant` in the `Tick` of the attacker, which activates an effect entity at once. | **Depends on the order.** A target that ticks after its attacker folds the effect in `T`. A target that ticks before it folds the effect in `T + 1`. |
| Buff requests from dialogue | `GrantBuffOutcome` runs in `DialogueController.Update` and calls `PlayerEntity.RequestBuff`. The request waits in a `List` field until the next `OnTick`. | **Outside the tick.** The list is not in the snapshot, so a rollback can lose the buff (`DET-5`, `DET-8`). The dialogue entity of section 15 removes this path. |

A move of hits and grants to the delivery phase changes the time of a hit by one tick, for each
target that ticks after its attacker. After the move, record the golden fixtures and the session
cases again, and read each difference before you accept it.

### 11.8 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `EVT-1` | A simulation-realm event changes game data. It is delivered inside the tick, in the delivery phase, to the listeners in a fixed order. | The order of delivery is part of the game (`DET-6`). | [Built]: the order of registration, which comes from the scene scan. [Open]: sort by `EntityId`, as for `DET-6`. |
| `EVT-2` | A view-realm event never changes game data. A system that must change the game listens in the simulation realm. | A view event is dropped after a rollback (`MVC-6`). The game must not depend on it. | [Built] |
| `EVT-3` | Never deliver a simulation event through a C# `event` delegate that a view can subscribe to. | The order of delegate calls follows the order of subscription, which the view controls. | [Built] |
| `EVT-4` | A view event carries what the view needs to play it once: a kind, a position, the source entity and the tick. | The view uses (tick, source, kind) as the key that stops a second play. | [Approved] (`TickEvent {Source, Event}`) |
| `EVT-5` | In the tick phase, an entity writes only its own state and its own outbox (events, spawns, despawns). It never calls a method that writes another entity. | A write into a peer is a delivery at once, and the tick order decides its result (11.1). | [Built] for trigger signals, spawns and despawns. [Open] for hits and grants on hit (11.7). |
| `EVT-6` | Simulation events are delivered after each entity has ticked. They are sorted by (producer `EntityId`, emission sequence), and each one goes to its listeners in `EntityId` order. | All events of a tick exist before the first delivery. The sort key, not the tick order, decides the order. | [Built]: delivery after the tick phase. [Open]: the `EntityId` sort (decision 9). |
| `EVT-7` | A reaction writes only the state of its listener, and the spawn and despawn lists of its listener. It emits no simulation event. A chain continues from the state of the listener, in its next tick. | A reaction that delivers or emits opens the order problem again inside the delivery phase. One tick for each hop keeps the chain in the snapshot. | [Built], by convention (the three trigger listeners) |
| `EVT-8` | No event outlives its tick. A producer clears its outbox at the start of its tick. | An event that crosses a tick boundary is state outside the snapshot (`DET-8`). | [Built] (`SimEntityBehaviour.Tick`) |
| `EVT-9` | When the result of several events to one listener depends on their order, the reaction folds them by a declared rule. | The delivery order is deterministic but arbitrary. A fold rule makes it unimportant. | [Open] |
| `EVT-10` | Hits and grants on hit resolve in the delivery phase, from all hitboxes of the tick, against the hurtboxes after all bodies moved. | A trade lands both hits. A target reacts at the same tick, whatever its place in the tick order. | [Open] (decision 11) |
| `EVT-11` | Code outside the tick never puts work in a queue of an entity. A request from the view or a menu enters as input (`DET-5`) or through a simulation entity. | A queue on a `MonoBehaviour` is not in the snapshot. A rollback loses it. | [Open]: `PlayerEntity.RequestBuff` (11.7) |
| `EVT-12` | A hit resolves once, in the delivery phase, in two fixed steps: the target applies it and returns an outcome, then the engine gives the outcome to the attacker, to its credited owner and to the listeners of hit outcomes. | The target alone knows its gates. A fixed second step gives the attacker the answer without a reaction that emits (`EVT-7`). | [Built] in one step, inside the attacker's tick (`ApplyHit` returns `HitApplicationResult`). [Open]: the delivery phase (decision 11). |
| `EVT-13` | A hit confirmation is state. The attacker records each outcome in its `AttackResult`, which the entry into a move clears. Mechanics read that state in a later tick. No mechanic waits for an event or keeps one. | State rolls back and re-simulates. A remembered event does not. | [Built] (`AttackResult`, `HitRecord`, `MoveTransitions`) |
| `EVT-14` | The outcome is a kind: none (whiff), `Absorbed`, `Blocked`, `Landed`, `CounterHit`, `Killed`. Each mechanic names the kinds it accepts. | "It touched" and "it hurt" trigger different mechanics. A debuff on an invincible target is a bug. | [Built] as two flags (`Overlapped`, `DamageApplied`). [Open]: the kinds. |
| `EVT-15` | A consequence of a hit is applied by the entity whose state it changes. A new entity (a buff, an effect, a projectile) comes from a request that one owner drains after the delivery phase. | One writer for each state keeps the result independent of the order (`EVT-5`, `DET-13`). | [Open]: grants on hit run inside the attacker's tick (11.7). |
| `EVT-16` | A hit names its source (the entity with the hitbox) and its credited entity (the owner of a projectile or a summon). The source gets the outcome for its own logic. The credited entity gets it for combos, meter and on-hit effects. | A projectile despawns on a hit, but the combo belongs to the player who fired it. | [Open]: projectiles hit nothing today. |

---

## 12. Physics and collision (optional module)

Deep dives: `Sim/Physics/Documentation~/04-physics-engine.md`, `Collision_Redesign_Guide.md`.

The `GameEngine.Physics` module is a 2D, edge-based collision world for bodies that walk, jump
and slide. A project with other needs supplies its own world behind `ISimWorld`. The rules
that follow hold for any world.

| Id | Rule | Reason | Status |
|---|---|---|---|
| `PHY-1` | The simulation never uses Unity physics. Collision is the engine's own code, with its state in state structs. | Unity physics holds hidden state and is not deterministic across runs. | [Built] |
| `PHY-2` | The position of a body is the centre of its box. Every query and every overlap test uses centres. | One wrong convention lifted every hurt box half a body above its owner. The error grew with the body. | [Built] (`HazardTests`) |
| `PHY-3` | Space the collision samples by distance (`MaxRaySpacing` 0.25), never by count. The count is odd and at least 3, so both corners and the middle always get a sample. | A fixed count makes a big body blind to a small ledge. | [Built] |
| `PHY-4` | A sample spacing is a resolution, not the detector. Geometry shorter than the spacing is caught by an exact end-point test. | No density of rays catches arbitrarily small geometry. | [Built] |
| `PHY-5` | Keep the motion primitive and the ground snap apart. `CharacterMotion.Move` resolves a displacement. `GroundSnap.Apply` keeps a grounded body on a slope. Only grounded states call the snap. | A snap in an airborne state cancels upward speed. | [Built] |
| `PHY-6` | The body is authored data. The model is a view asset. Only an explicit editor command fits the body to a model. | A measured mesh changes size when somebody adds an animation. | [Built] |
| `PHY-7` | Geometry that the world builds at start is configuration. Geometry that moves is an entity with its own state. | Configuration is the same on each peer (`DET-12`). Moving geometry must roll back. | [Built] |

---

## 13. Health, damage and combat

Deep dives: `Sim/Combat/Documentation~/05-combat-and-buffs.md`, `docs/subsystems/17-authoring-an-attack.md`.

### 13.1 The generic part

| Block | What it does | Status |
|---|---|---|
| `ICombatTarget` | An entity that has a hurt box and health. | [Built] |
| `HitboxSystem.Evaluate` | Pure overlap of hit boxes and hurt boxes. It decides contact, not damage. | [Built] |
| `DamageMath` | The damage formula. | [Built] |
| `DamageProcessor.Apply` | The gate order from a contact to a health change. | [Built] in game code (`Sim/Player/`); move it to the Combat module for a new project |
| `HitApplicationResult` | `{Overlapped, DamageApplied, DamageDealt}`: what one hit did. | [Built] |
| `AttackResult` | The hits of one attack in one tick, in 8 inline slots. | [Built] |
| `HitRecord` | A 16-entry inline ring of recent hits, so one swing hits one target once. | [Built] |

### 13.2 The damage formula

```
base        = Damage + DamageScaling × attacker.Power
penetration = attack.ArmorPenetration + attacker.ArmorPenetration
defense     = max(0, target.Defense − penetration)
mitigation  = clamp(defense / 100, 0, 0.95)
final       = max(0, base × (1 − mitigation))
```

### 13.3 The gate order

`DamageProcessor.Apply` runs these gates in this order. A gate that stops the hit stops each
later gate.

| # | Gate | Stops the hit when |
|---|---|---|
| 1 | Interaction | The contact is an interaction (talk, pick-up), not an attack. Another system handles it. |
| 2 | Invincibility | The target has active invincibility frames. |
| 3 | Immunity | An active effect blocks damage (`BlocksDamage`). |
| 4 | Compute | — (the formula of 13.2) |
| 5 | Marks | — (a mark effect adds its bonus, and is consumed if it says so) |
| 6 | Lethal save | A killing hit meets an effect with `LethalSaveHealPercent`. The effect heals the target, and no later gate runs. |
| 7 | Health | — (`CurrentHealth −= final`) |
| 8 | Knockback, stun, `Hit` state | Only if `final > 0`. |
| 9 | Invincibility frames | — (the target gets its i-frames) |
| 10 | On-hit effect | — (a grant through the effect authority, never a direct write) |

### 13.4 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `CMB-1` | Health lives in the state struct of the target. One damage pipeline and the effect fold change it. | Two pipelines drift apart: a gate added to one is missing in the other. | [Open]. Today three code paths write damage and knockback: `DamageProcessor` (player), `NpcDamage` and `TurretEntity`. The gate order of 13.3 is the player path. Move one pipeline into Combat for a new project. |
| `CMB-2` | Grant an on-hit effect on `DamageApplied`, never on contact. | A blow that invincibility absorbed leaves nothing behind. | [Built] |
| `CMB-3` | An attack names which effect it grants and how many stacks. The effect's numbers live in the catalogue. | The same effect from three attacks behaves the same way. | [Built] |
| `CMB-4` | Damage, knockback and frame counts are gameplay numbers. They never scale with the size of a character. Only the geometry of an attack (hit box offsets and sizes, motion) scales, by `AttackScale = Height / AttackReferenceHeight`. | A bigger character must not hit harder because it is bigger. | [Built] |
| `CMB-5` | A state struct holds no array of hits. Use inline slots (`AttackResult`) and an inline ring (`HitRecord`). | `DET-14`. | [Built] |
| `CMB-6` | An attack is data: a table row for its frames and a data file for its hit boxes, damage and motion. One handler runs every row. | Fifteen attacks are fifteen rows, not fifteen handlers (`ENT-7`). | [Built] |
| `CMB-7` | The debug overlay records each knockback where the code writes it into the target. A new entity type that takes knockback adds one `RecordPush` call. | The arrow then shows what the target received. | [Built] |

> **Example (reference game).** `LaunchKind` is the combo vocabulary: `StunLock` holds a
> target, `LaunchUp` starts a juggle, `Spike` ends one, `PushAway` ends the exchange. A chain
> needs `CancelFlags.OnHit` plus `ChainsTo`, and its last move is a `PushAway`, so an infinite
> chain is impossible by construction. `WhiffRecovery` makes a missed heavy move costly. A
> launched body bounces above `BounceThreshold`, and stays in `Hit` until it is grounded.
> These are content of a fighting game. A different genre writes its own rows.

---

## 14. Stats and status effects

Deep dives: `Sim/Combat/Documentation~/Stats_And_Buffs_Guide.md`, `Effect_Entity_Model.md`.

### 14.1 Stats

`StatsSnapshot` is a value struct of the stats of one entity. **Its schema is a per-game
template.** Each project edits the field list.

| Kind | Fields | Engine or content |
|---|---|---|
| Combat (generic) | `MaxHealth`, `Power`, `Defense`, `ArmorPenetration` | Engine: `DamageMath` reads them. |
| Movement (reference game) | `GroundSpeed`, `AirSpeed`, `JumpSpeed`, `DashSpeed`, `Gravity`, `MaxJumps`, `MaxAirDashes` | Content. |
| Timing (reference game) | Frame counts of states and moves | Content. |

Each tick, a target computes its effective stats from its base stats and its active effects.
It stores the result for the rest of the tick only (`DET-8`).

### 14.2 Status effects are entities

| Principle | Meaning |
|---|---|
| P1 | An effect is an entity, with an `EntityId` and a source (`SourceId`). |
| P2 | An effect targets one entity. |
| P3 | No fixed capacity: a target has as many effects as it receives. |
| P4 | Effects compose: two locks or two modifiers apply together by a defined rule. |
| P5 | The visual choice is content: the highest `RenderPriority` wins, and a tie goes to the latest. |
| P6 | A target does not know that effects exist. It reads a folded result. |
| P7 | Effects apply in the order `(AppliedTick, EntityId)`. |

| Block | Role | Status |
|---|---|---|
| `BuffId` | An append-only `byte` id of an effect definition. | [Built] |
| `BuffDefinition` / `BuffCatalog` | The effect's numbers: stacking, lock, polarity, damage over time, on-expire, marks, immunity, lethal save, up to 6 `StatModifier`s (`Add` or `MultPercent`). | [Built] |
| `BuffEntity` / `BuffState` / `BuffInstance` | One effect on one target. | [Built] |
| `BuffIndex.Collect` | The read side: a plain scan of the active effects of a target. | [Built] |
| `BuffRuntime.Step` / `Resolve` | The pure engine: advance timers, fold modifiers into stats, build `BuffSummary`. | [Built] |
| `BuffAuthority.Grant` | The write side: the only way to add an effect. | [Built] |
| `BuffOpBuffer` | Deferred grants, drained once (`DET-13`). | [Built] |

### 14.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `BUF-1` | Effect entities tick at `TickOrder -70`, before each target. | A target folds effects that already ticked. A new grant does not tick in its grant tick. | [Built] |
| `BUF-2` | `BuffIndex` keeps no cache between ticks. | A tick stamp does not survive `RewindTo` (`DET-8`). | [Built] |
| `BUF-3` | Modifiers fold in the order of P7. `Add` and `MultPercent` apply in that order, one effect after the other. | The fold is not commutative. A fixed order gives one result on each peer. | [Built] |
| `BUF-4` | `BuffId` values are append-only. Never reuse or reorder one. | Recordings and catalogues store the id. | [Built] |
| `BUF-5` | Each grant goes through `BuffAuthority.Grant`. No code writes a `BuffState` directly. | One place applies stacking, immunity and `BlocksIncomingBuffs`. | [Built]; menu outcomes [Approved] |
| `BUF-6` | The HUD reads effects by `EntityId`, through a view publisher, never from the target entity. | The target does not know that effects exist (P6). | [Built] |
| `BUF-7` | A lock (`LockMode`: `FullStun`, `Levitate`, `Fear`, `Root`, `Silence`) is a fold result that the FSM gates read. It is not a flag on the target. | Each gate that reads the folded capability gets the lock for free. | [Built] |

---

## 15. Menus, dialogue and UI

Deep dives: the walkthrough `docs/architecture/review-menu-entity.yaml`,
`docs/architecture/cdec-refactor-plan.md` section 12.4, `docs/subsystems/16-ui-design-system.md`.

### 15.1 The decision

A dialogue is a **menu entity**, and it behaves like each other entity. It reads input from
the input system. It has an FSM that tracks the open node, the selected option and the reveal
of the text. Its outcomes change the game: they grant an effect, write a variable or raise a
signal.

The same core serves each menu that changes the game: a dialogue, a shop, an inventory, a
simple minigame. This version builds dialogue only on it. Shops and inventories come later, on
the same core. [Approved]

| Question | Decision |
|---|---|
| Does a menu stop the world? | Per asset. A menu with `FreezesWorld` stops the other entities. A menu without it runs with the world. |
| Where do variables live? | In the simulation, as entities. Both scopes, `Save` and `Session`, are game state. |
| Engine or game? | A generic core (`GameEngine.Menus`) and the dialogue as its first use. |
| Input delay in menus? | A menu accepts the delay of its route. |

### 15.2 The parts

| Part | Module | What it does | Status |
|---|---|---|---|
| `MenuState` | Menus | `Fsm`, `NodeId`, `Selected`, `Revealed`, `RevealAll`, `InRange`, `OwnerSlot`, `OpenedTick`, `ClosedTick`. | [Approved] |
| `MenuFsmState` | Menus | `Closed`, `Revealing`, `AwaitConfirm`, `AwaitOption`. | [Approved] |
| `MenuGraph` | Menus | Baked, immutable content: `MenuNode`, `MenuOption`, `MenuOutcome`, indexed by `int`. | [Approved] |
| `MenuOutcome` | Menus | `Kind` (`GrantBuff`, `SetVariable`, `RaiseSignal`), `Name`, a typed value. | [Approved] |
| `MenuInput.Read(source)` | Menus | Reads the committed input of the owner slot: up, down, confirm, cancel, hold. | [Approved] |
| `RevealingState` | Menus | Reveals `CharsPerTick` characters each tick, ×4 while confirm is held. | [Approved] |
| `MenuTransitions.FindTransition` | Menus | The routing map of section 6. | [Approved] |
| `MenuStateChange.Apply` | Menus | Enters a node and collects the outcomes that fired. | [Approved] |
| `MenuFocus` | Menus | Which entity owns a slot's input; the fence tick. | [Approved] |
| `MenuEntity` | Game | `ICommandConsumer`, `ITriggerListener` (an interact zone opens it). | [Approved] |
| `MenuOutcomes.Apply` | Game | Applies the outcomes inside the tick: `BuffAuthority.Grant`, `VariableIndex.Write`, the trigger bus. | [Approved] |
| `VariableEntity` / `VariableState` | Game | One variable: `Key`, `Scope`, and an `Int`, `Float`, `Bool` or `String` value. | [Approved] |
| `VariableIndex.Find` / `Write` | Game | Read and deferred write of variables. | [Approved] |
| `DialogueBaker.Bake` | Dialogue | Bakes a dialogue asset into a `MenuGraph`. It strips rich-text tags to count the visible characters. | [Approved] |
| `DialogueRenderBridge` | Dialogue | Projects `MenuState` into text, options and the reveal. | [Approved] |

### 15.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `MNU-1` | A menu that changes the game is a simulation entity. Its open node, its selection and its reveal are state. | A rollback, a replay and a save must see the menu. | [Approved] |
| `MNU-2` | Content is baked before tick 0 into an immutable graph indexed by `int`. The state holds indices into it. | The state stays small and holds no reference to content. | [Approved] |
| `MNU-3` | A menu counts the visible characters at bake time. The view never decides when the reveal ends. | The end of the reveal gates input. It must be a simulation fact. | [Approved] |
| `MNU-4` | An outcome applies inside the tick, through the same authority as each other writer: effects through `BuffAuthority.Grant`, variables through `VariableIndex.Write`. | One write path for each kind of data (`DET-13`, `BUF-5`). | [Approved] |
| `MNU-5` | A menu that does not change the game (a title screen, the options) stays in the view. It is data (`MenuTree`) and one view. | A front-end screen is not part of a match. It needs no rollback. | [Built] |
| `MNU-6` | The view of a menu is a projection like each other view (section 10). Text, the cursor and the reveal come from `MenuState`. | A rollback corrects the menu on screen too. | [Approved] |
| `MNU-7` | UI uses one design system: shared primitives, one shader, one material. A new screen composes primitives. It never writes a new control. Nothing glows at rest. The HUD does not animate at rest. | A glow means a value moved. An animated material repaints the screen for ever. | [Built] (`HudDesignSystemTests`) |

The menu entity removes these classes of today: `DialogueController`, `DialogueInputReader`,
`DialogueTrigger`, `NpcInteractable`, `DialogueOutcomeContext`, `IBuffGrantTarget`,
`PlayerEntity.RequestBuff` and its pending list, `CommandSource.InputSuppressed` and its
pending raw edges, `DialogueView.TickTypewriter`, and the `Execute` methods of the outcome
classes. Each did a job outside the tick that the menu entity now does inside it.

---
## 16. Persistence

Deep dive: `Persistence/Documentation~/12-save-system.md`.

Two different things are called "save". Keep them apart.

| Kind | What it holds | Inside the simulation? | Status |
|---|---|---|---|
| **Quick save** | A `StateSnapshot` plus the raw input log of each slot. `LoadQuickSave` restores both. | Yes: it is a frame. | [Built] |
| **Save file** | Facts that outlive a session: the `Save`-scope variables. | No: the save system reads and writes disk, outside the tick. | [Built], to change |

### 16.1 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `PER-1` | A variable that changes the game is an entity (`VariableEntity`). Both scopes are game state: `Save` (written to disk) and `Session` (not written). | A dialogue that sets a flag changes the game. The flag must roll back with it. | [Approved] |
| `PER-2` | At load, `SaveSystem` seeds the variable entities before tick 0. During play, only `VariableIndex.Write` changes a variable. | One writer during play (`DET-13`). | [Approved] |
| `PER-3` | `SaveSystem` writes only `Save`-scope variables to disk. | `Session` variables end with the session by design. | [Approved] |
| `PER-4` | A save file holds facts, not engine positions: no state id, no tick, no entity id. | A new state, a new entity or a new level layout must not break an old save (`FSM-9`). | [Built] |
| `PER-5` | A disk write reads the variables from a frame that no rollback can change: a confirmed tick in online play, any tick offline. | A save from a predicted tick can store a fact that a correction deletes. | [Open] |
| `PER-6` | `SaveCondition` reads variables to decide content (which dialogue opens). In the simulation it reads the variable entities, not the disk store. | The disk store does not roll back. | [Approved] |

---

## 17. Dependency injection with Reflex

Deep dive: `docs/subsystems/10-dependency-injection.md`. Library: Reflex
(https://github.com/gustavopsantos/Reflex).

### 17.1 The composition roots

| Root | Binds | Status |
|---|---|---|
| `GameSceneInstaller` | The simulation side: `SceneManager`, the `ISimWorldFactory`, the `CommandSourceRouter` built from the routes, the catalogues (`ISkillLibrary`, `BuffCatalog`, NPC configurations), `BuffAuthority`, `TriggerEventBus`, `SaveSystem`. | [Built] |
| `HudInstaller` | The view side: `PlayerHudPublisher`, `BuffViewPublisher`. [Approved]: the view projections. | [Built] |

### 17.2 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `DI-1` | Get each dependency by injection. Never use a singleton, a static instance, a service locator, `FindFirstObjectByType` or `GameObject.Find`. | A hidden global is shared mutable data (`DET-4`). A lookup by scene search is slow and breaks when the scene changes. | [Built] |
| `DI-2` | A plain C# class gets its dependencies through its constructor. A `MonoBehaviour` gets them through an `[Inject]` method or field. | The constructor makes a dependency visible and testable. Unity creates a `MonoBehaviour`, so it cannot take a constructor. | [Built] |
| `DI-3` | An object that the game instantiates at runtime is injected before it runs: `GameObjectInjector.InjectRecursive(go, container)`. `EntityFactory` does this for each pooled object. | Reflex injects only the objects in the scene at start. A pooled object with no injection has null dependencies. | [Built] |
| `DI-4` | Injection happens at construction time and at warm-up. A tick never resolves a dependency. | A tick reads only immutable configuration (`DET-4`). | [Built] |
| `DI-5` | An injected service that the simulation uses holds no mutable data, or holds only per-tick scratch that it clears at the start of each tick. | A rollback does not restore a service (`DET-3`, `DET-8`). | [Approved]. Today `SaveSystem` holds variable stores that dialogue writes during play. Proposal 03 moves them into variable entities. |
| `DI-6` | Reflex finds a private `[Inject]` method on a base class. A base class may own its own injection. | `RenderBridge<TState>` injects `SceneManager` once for each subclass. | [Built]; [Approved] for `RenderBridge` |
| `DI-7` | The simulation root binds nothing from the view. The view root may read simulation services. | The dependency points from the view to the model (`MOD-4`). | [Built] |

---

## 18. Design patterns

| Pattern | Where | Why |
|---|---|---|
| Pure function (functional core) | Handlers, transitions, `DamageMath`, `BuffRuntime`, projections | Testable with no scene. Safe to call on a copy for a dry run. |
| State, with a table | `IFsmState` and `FsmStateTable`, `MenuFsmState` | One class for each state, chosen by one rolled-back field. |
| Table-driven content (Type Object) | `MoveTable`, `BuffCatalog`, `MenuGraph`, the stat schema | Content is rows. A new attack, effect or dialogue is data, not code. |
| Flyweight | Catalogues shared by all instances; the state holds only ids | Small states and small snapshots. |
| Component | Cores inside state structs (`FsmCore`, `AnimCore`, ...) | Shared machinery reads a core and ignores the rest of the entity. |
| Memento | `StateSnapshot`, `LayeredStateHistory` | Rollback, replay, quick save. |
| Command | `CommandPattern`, `SpawnCommand`, `BuffOp` | Input and side effects are data that a log can hold and a rollback can replay. |
| Outbox (deferred buffer) | `PendingSpawns`, `BuffOpBuffer`, the variable writes | Exactly-once application, after the readers ran (`DET-13`). |
| Object Pool | `EntityFactory` | No allocation in a tick, and stable ids (`ENT-1`). |
| Strategy | `CommandSource` (local, recorded, network), `ISimWorld` | The same entity runs with any source and any world. |
| Factory | `CommandSourceFactory`, `EntityFactory`, `ISimWorldFactory` | Construction stays in one place, behind an interface. |
| Dependency injection, composition root | Reflex installers | No globals. The scene decides the wiring. |
| Observer (pull) | `RenderBridge`, HUD publishers, `SimFrames` | The view reads the model. The model does not know the view. |
| Double buffer | The previous and current frame of `SimFrames.TryGetPair` | The view interpolates between two complete ticks. |
| Model–view–projection | Section 10 | The translation from state to picture is a tested pure function. |

### 18.1 Patterns that this engine rejects

| Rejected | Why | Use instead |
|---|---|---|
| Singletons, service locators, scene search | Hidden global data; order bugs; untestable. | `DI-1`. |
| Unity `Animator` state machines | A free-running clock and hidden state. | `FSM-8`, `MVC-5`. |
| Coroutines and timers in gameplay | A clock outside the tick. | A tick count in the state. |
| C# `event` delegates to deliver simulation events | The subscriber decides the order. | `EVT-3`. |
| Inheritance to reuse code | One change to a base breaks unrelated archetypes. | Cores and shared helpers (composition). |
| One handler for each attack, each NPC, each dialogue | Copies drift. | A table row and one shared runner (`ENT-7`). |
| A cache from one tick to the next | It does not roll back. | `DET-8`. |

---

## 19. Verification

Determinism that nobody tests is an assumption.

### 19.1 The gates

| Gate | Command | Proves | Run it |
|---|---|---|---|
| Unit suites | `run_tests.bat` | Each rule, each handler, each projection. Auto-discovered `*Tests` classes. Baseline 674 passed in 71 suites (2026-10-11). | Before each commit. |
| Recorded sessions | `run_replay_tests.bat` | Whole sessions replay byte-exact against their recorded states. | Before each commit that touches the simulation. |
| Timeline | `run_playback_check.bat` | Seek, step and replay of the session player in play mode. | After a change to playback, the trace reader, `RewindTo` or a source's `Seek`. |
| Scene smoke | `run_bear_smoke.bat` | Scene wiring: the loop ticks, pools warm and inject, effects resolve to a mesh, a material and a compiled shader. | After a change to a scene builder, a pool, an installer or a shader. |
| Architecture | `cdec check` | Module references, layers, statelessness tags, locks, watched spines. | Before and after each change. |
| Compile | `refresh_scripts.bat` | All scripts compile. | After each edit. |

### 19.2 Conformance tests for a new project

These tests come from the reference specification. Ship them on day one.

| Id | Test | Existing coverage in GameEngineCore |
|---|---|---|
| D-01 | Two runs from the same state and input are identical on each tick. | `run_replay_tests.bat`, `CharacterGoldenTests`, `BuffGoldenTests` |
| D-02 | A different registration order with the same `TickOrder` values gives the same result. This test proves `EVT-5` and `EVT-6`: reverse the order of each group of equal `TickOrder` and compare the states of each tick. | To build. It fails today on hits (section 11.7). |
| EV-01 | Two entities hit each other in the same tick. Both take the hit, in both registration orders. | To build (`EVT-10`) |
| EV-02 | A reaction in the delivery phase adds no simulation event, and each outbox is empty at the start of the next tick of its producer. | To build (`EVT-7`, `EVT-8`) |
| EV-03 | A chain on hit fires in the tick after the hit, in both registration orders. A debuff on hit appears on `Landed` and never on `Absorbed`. Each cancel window of the move table is still open in the tick after the first active frame. | Partial: `MovesetTests.Test_ChainRequiresAHit` (the chain needs a hit). The order, the debuff and the window checks are to build. |
| D-03 | A copied state continues identically. | Partial: quick save, no dedicated suite |
| D-04 | Each tick, re-simulated from N ticks back, equals the straight run. | Partial: `BuffRollbackTests`, `EntityLifecycleTests` |
| D-05 | A new world with the same content reproduces a copied state (no hidden state). | Partial: `run_playback_check.bat` |
| I-01 | `Integrate` is pure: the live log equals a log rebuilt from raw. | `CommandSerializationTests`, `EdgeQueueTests` |
| I-02 | Input older than the read window never changes the output. | To build |
| I-03 | One buffered press causes one action. | `PlayerJumpPhaseTests`, `GroundMovementTests` |
| R-01 | With jittery latency, each confirmed tick equals the offline run, and at least one rollback happened. | Partial: `NetworkCommandSourceTests`; the two-peer test is manual (`Networking_MVP_Test_Script.md`) |
| R-02 | A silent peer stalls the session after the prediction window, with no exception. | To build (`NET-6`) |
| R-03 | Seeks through keyframes reproduce the recorded states. | `run_playback_check.bat`, `SimTraceTests` |
| V-01 | A correction that changes a later tick, which an entity reads, rolls back (gap G1). A correction that the entity read from its start state rolls back (gap G2). | `LateInputVerifierTests` (G3 still to build) |
| E-01 | Ids are never reused. | Partial: `EntityLifecycleTests` |
| S-01 | State classes have only `readonly` fields. Static handlers have no instance fields. | cdec `stateless` tags ([Approved] with GA-115) |
| S-03 | No writable static field in simulation types. | To build (a reflection test, or a cdec rule) |
| S-04 | No forbidden API in the simulation: clocks, `System.Random`, Unity objects, threads. | Partial: cdec rules; `BuffNamespaceLintTests` |

A test that can pass with nothing happening is vacuous. A rollback test fails if no rollback
happened. An order test fails if no tick spawned two entities.

### 19.3 Rules

| Id | Rule | Reason | Status |
|---|---|---|---|
| `TST-1` | A test never depends on an open scene or play mode, except the play-mode gates of 19.1. | A unit gate must run headless and fast. | [Built] |
| `TST-2` | Never change a test or a threshold to make a change pass. | The test is the proof of the behaviour. | [Built] |
| `TST-3` | A recorded session starts at tick 0 and holds no rollback. | Otherwise it is not a baseline (`NET-8`). | [Built] |
| `TST-4` | Each frame number in a content table is a placeholder until its animation exists. A test asserts the shape of the content ("a jab is cheaper to whiff than a smash"), never a count. | Content gets retuned. A test of a count breaks for no bug. | [Built] (`MovesetTests`) |
| `TST-5` | After a change to a view or a shader, look at the picture: run the preview capture. | A unit test proves the numbers in a mesh, not the pixels. | [Built] |

---

## 20. Guardrails and class shape

cdec (`.cdec/rules.yaml`, `.cdec/reference.xmi`) turns the rules of this document into gates.

| Guardrail | Keeps |
|---|---|
| Package and layer rules | `MOD-1` to `MOD-5`. |
| `stateless(mode=init, deep)` on state classes | `DET-3`, `FSM-6`. |
| Implementation locks and watched spines (`[Spine]`) | The order of `SimLoop.TickAllEntities` and the other main loops. A change needs a lead. |
| `no-cyclic-package-dependencies` | `MOD-4`. |
| `max-class-fanout` | No hub class. |

### 20.1 Class shape

| Rule | Meaning |
|---|---|
| One reason to change | A class serves one archetype or one shared behaviour, not both. |
| Small states | A state struct holds only what the game needs. A view-only field (animation) has no `SimulationEquals`. |
| Sealed leaves | A state class and an entity class are `sealed`. |
| Flat hierarchies | Two levels of project classes at most. Reuse comes from cores and helpers. |
| No speculative abstraction | An interface exists for a real second implementation or a test seam. |
| Parameter objects | A tick context struct (`NpcTickContext`) instead of a long parameter list. |

---

## 21. Cost model and limits

| Item | Budget | Why |
|---|---|---|
| One tick | ≤ 2 ms before rendering at 60 Hz with a 7-tick rollback window | The worst frame runs the window plus the live tick. |
| One snapshot | entities × bytes per state | A 5 s ring at 60 Hz holds 300 snapshots. |
| Allocation in a tick | None in steady play | A garbage collection pause during a rollback is a visible hitch. |
| Floats | Same build and CPU family only | Section 2.2. |

Measure these early, with real content, before you write a lot of content.

> **Genre notes.** Fighting games and platformers fit rollback very well. Action games with
> projectiles fit well: a projectile is an entity, a hit-scan is a query inside the tick.
> Physics-heavy games need a deterministic physics step with its state in structs. Games with
> thousands of units use lockstep without rollback. Turn-based games rarely roll back, but
> still gain replays, tests and saves from determinism.

---

## 22. Open decisions

`docs/Engine_Open_Decisions.md` analyses items 1 to 5 and item 10, with a recommendation for each.

| # | Decision | Options | Blocks |
|---|---|---|---|
| 1 | Numbers | Keep floats (same build and CPU family) or move to fixed-point. | Cross-platform netplay. Decide before content. |
| 2 | Strings in state | Keep immutable strings in states (`VariableState.Key`, `NpcState.TrackingGroup`) or intern them into ids at bake time. | The byte snapshot and the hash. |
| 3 | Fast serialiser | Keep the boxed dictionary and the reflection trace, or add a `Serialize` visitor to each core. | Live desync detection (`NET-7`), snapshot cost. |
| 4 | Content handshake | Hash of build and content in the session handshake (`DET-12`). | Safe online play with mods or patches. |
| 5 | Prediction window stall | Where the session waits for a silent peer (`NET-6`, R-02). | A bounded worst-case frame. |
| 6 | Disk save timing | Write from a confirmed tick only (`PER-5`). | Online play with save points. |
| 7 | Shops and inventories | Their outcome kinds and states on the menu core. | Shops, inventories. |
| 8 | Test freeze | Lock the characterisation tests before the FSM refactor (GA-123, GA-124). | The FSM refactor (GA-115). |
| 9 | Tie order | Break `TickOrder` ties and listener order by `EntityId`, not by scene-scan order (`DET-6`, `EVT-1`). | Order that is independent of the scene file. |
| 10 | Skip by outcome | Authority rejection inside a committed window, with an exact bound (section 9.5). | Fewer rollbacks with many projectiles. Needs the gaps of 9.3 closed and `NET-10`. |
| 11 | Hit resolution phase | Move `ApplyHit` and the grants on hit from the tick of the attacker to the delivery phase (`EVT-10`), with a fold rule for several hits on one target (`EVT-9`). | Fair trades, hits that do not depend on the tick order, conformance test D-02. Costs a new recording of the golden fixtures and session cases. |

---

## 23. Starting a new project

### 23.1 The building blocks to copy

| Order | Block | Module | Status |
|---|---|---|---|
| 1 | `ISimWorld`, `ISimWorldFactory` | SimContracts | [Built] |
| 2 | `CommandSource`, `Integrate`, `InputRoute`, `CommandSourceFactory`, `CommandSourceRouter`, `InputReadLog` | Inputs | [Built] |
| 3 | `EntityId`, `ISimEntity`, `IEntityState`, `IPooledEntity`, `ICommandConsumer`, `IEntityFactory` | SimCore | [Built] |
| 4 | `FsmCore`, `AnimCore`, `AnimFramePolicy`, `StateRegion`, `CoreState`, `Xorshift32` | SimCore | [Built] |
| 5 | `SceneManager`, `SimLoop`, `StateSnapshot`, `LayeredStateHistory` | SimCore | [Built] |
| 6 | `LateInputVerifier`, `IInputDependent`, `IPredictableEntity` | SimCore | [Built] |
| 7 | `TriggerEventBus`, `ITriggerListener` | SimCore | [Built] |
| 8 | `IFsmState`, `FsmStateTable` | SimCore | [Approved] |
| 9 | `SimFrames`, `ViewState`, `PublishFrame` | SimCore, Presentation | [Approved] |
| 10 | `RenderBridge<TState>`, `DeterministicClipPlayer`, animation sets | Presentation | [Built], to change |
| 11 | `SaveSystem`, `SaveCondition` | Persistence | [Built] |
| 12 | `MenuState`, `MenuGraph`, `MenuInput`, `MenuFocus`, the menu states | Menus | [Approved] |
| 13 | `StatsSnapshot` (template), `DamageMath`, `HitboxSystem`, `BuffRuntime`, `BuffCatalog` | Combat | [Built], optional |
| 14 | The collision world, `CharacterMotion`, `GroundSnap` | Physics | [Built], optional |
| 15 | Transport, lobby, session, `TickDriftRegulator` | Netcode | [Built], optional |

Game-side templates to copy and rename: `GameSceneInstaller`, `HudInstaller`, `EntityFactory`,
`BuffEntity` / `BuffIndex` / `BuffAuthority`, `VariableEntity` ([Approved]), `MenuEntity` ([Approved]).

### 23.2 The checklist

1. Copy the modules of 23.1 with their `.meta` files, their `README.md` and their `Documentation~/`.
2. Decide the open items 1 to 3 of section 22 before you write content.
3. Write the stat schema (`StatsSnapshot`) for the genre. Keep the four combat fields if you use Combat.
4. Choose the `ISimWorld` of the genre: the edge world, or your own behind the interface.
5. Write the installers: one for the simulation, one for the view (`DI-7`).
6. Define the input commands (`CommandType`, the `.inputactions` asset) and the routes.
7. For each archetype: a state struct from cores, a state-id region, the transition table, the
   state classes, the emissions table and the animation selection. Answer the three questions
   of `ENT-7` first.
8. For each archetype: a projection to `ViewState`, with a unit test, and a render bridge.
9. Register each runtime-spawned type in a pool and warm it (`ENT-2`, `DI-3`).
10. Put the conformance tests of 19.2 in the test folder. Make `run_tests.bat` green.
11. Record a first session from tick 0 and promote it to a replay test.
12. Run `cdec check`, the smoke test of your first scene, and the preview captures.

### 23.3 To add an entity type

1. Write the state struct from cores. Seed each field with an invalid default (`DET-15`).
2. Give it a `TickOrder` and write the reason next to it. Use 0 when no order dependence exists.
3. Write its tick as `(state, input, context) → state`, with no mutable field in the logic.
4. If it reads input: `ICommandConsumer`, and `IInputDependent` for the verifier.
5. If it spawns at runtime: `IPooledEntity`, a pool entry, an id at warm-up.
6. Write its projection and its render bridge.
7. Add it to a rollback test: a rewind to any past tick reproduces it exactly.

### 23.4 Common traps

| Trap | Symptom | Fix |
|---|---|---|
| A mutable field on a logic class | Desync after the first rollback | Move it into the state struct. |
| A reference type in a state | The saved snapshot changes later | Values, inline slots, or child entities. |
| Iteration over a `Dictionary` for a result | A different order on another run | Iterate a list in a defined order. |
| A cache kept across ticks | Stale data after a rollback | Recompute each tick. |
| `Time.deltaTime` or `Time.time` in a tick | Results depend on the frame rate | The `fixedDeltaTime` parameter and the tick counter. |
| A shared random stream | A small change shifts every later roll | One stream for each purpose, in the state. |
| An `Animator` or a particle clock in gameplay | State survives a rollback | The tick playhead, effect entities. |
| A view that writes to the model | An input that no log holds | `MVC-1`. |
| A position read as the feet of a body | Hurt boxes float above their owners | `PHY-2`. |
| A predicted tick in a recording | Replay of a game that did not happen | `NET-8`. |
| A pooled object with no injection | Null dependencies at the first spawn | `DI-3`. |

---

## Appendix A. Source documents

| Topic | Document |
|---|---|
| Concepts for a from-scratch engine | `docs/Deterministic_Simulation_Philosophy.md` |
| The pure reference specification | `prompts/Deterministic rollback game engine — specification.md` |
| Architecture tour | `docs/subsystems/00-overview.md` |
| Simulation, loop, rollback, events | `GameEngineCore/Assets/src/SimCore/Documentation~/01`, `03`, `06`, `07` |
| Input | `GameEngineCore/Assets/src/Inputs/Documentation~/02-input-system.md` |
| Physics | `GameEngineCore/Assets/src/Sim/Physics/Documentation~/` |
| Combat, stats, effects | `GameEngineCore/Assets/src/Sim/Combat/Documentation~/` |
| Presentation | `GameEngineCore/Assets/src/Presentation/Documentation~/08-presentation-layer.md` |
| Dialogue (today) | `GameEngineCore/Assets/src/Dialogue/Documentation~/11-dialogue-system.md` |
| Saves | `GameEngineCore/Assets/src/Persistence/Documentation~/12-save-system.md` |
| Dependency injection | `docs/subsystems/10-dependency-injection.md` |
| Character composition | `docs/subsystems/14-character-composition.md` |
| VFX, UI, attacks, session recording | `docs/subsystems/15`, `16`, `17`, `18` |
| Decisions of 2026-12 | `docs/architecture/cdec-refactor-plan.md`, `docs/architecture/review-npc-pilot.yaml`, `review-view-frames.yaml`, `review-menu-entity.yaml` |
