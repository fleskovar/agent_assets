# Genre-specific considerations and engine feature requirements

Multiplayer game genres vary widely in pace, interactivity, and tolerance for lag, so the ideal networking and simulation model differs by genre. We summarise recommended approaches, deterministic scope, tick/latency sensitivity, and key engine features for each genre. A comparison table follows at the end. Universal engine requirements for rollback-friendly design include: a lockstep-capable fixed-step simulation, input buffering, state snapshot/save-and-restore, and a clear separation between gameplay state and presentation. Optional modules (like physics engines or UI systems) may need special **rollback-aware** implementations. 

- **Fighting / Platform Fighters:**  These are twitch-based 1v1 (or few) games where player actions are frequent and timing-critical. **Rollback netcode (peer-to-peer)** is generally preferred. The entire gameplay state must be deterministic and included in the rollback snapshot (character positions, velocities, collision, etc.). Clients predict only opponent inputs (often by holding last input). Frame rate is high (60–120 Hz), and added latency is extremely noticeable. Failure modes include one-sided rollbacks (if one client lags or runs slow) and visual “jumps” on correction, so engines often include dynamic buffering or occasional input delay fixes. Required engine features: fully-deterministic physics/animation, input buffering, rollback state manager, and reversible game loop. For example, GGPO’s approach depends on a fully snapshot-able simulation so the same *audio and visual cues* occur online as offline.

- **2D/3D Action & Platformers:**  Multiplayer action/platform games (e.g. co-op platformers or party platform fighters) can use either rollback or client-server depending on design. If gameplay is fast and competitive (like a Smash-style platform fighter), rollback is ideal. If slower or more casual, a **client-server** or even lockstep model may suffice. Deterministic scope can be smaller (e.g. only character movement and critical object states), but visual effects often not deterministic. Clients typically predict only player movement. Tick rates ~30–60 Hz; moderate sensitivity to lag (platformers can tolerate a few frames of input lag, but not hundreds). Failure modes include desyncs if third-party physics differ. Engine features: configurable prediction for movement, snapshot logging for core gameplay state, and interpolation of character positions. Effects (particles, camera pans) should be decoupled from the simulation state.

- **Shooters (FPS/TPS):**  Fast-paced shooting games almost always use a **server-authoritative** model with client-side prediction. The server simulates physics, hit detection, and world state; clients predict their own movement and gunfire effects to hide latency. Full determinism is typically *not* enforced – the server state reigns. Tick rates are high (often 60 Hz or more) and latency sensitivity is severe. Failure modes include warping or “rubber-banding” when corrections arrive, and cheating if prediction is too permissive. Required features: client-predicted movement and aiming, server reconciliation (e.g. acknowledge/correct predicted movement), interpolation/extrapolation for entity positions, and network-level interest culling. Sound and hit effects are usually replayed upon server confirmation to avoid duplication. Note that Unity’s high-performance “Netcode (DOTS)” solution is designed as server-authoritative with client prediction, reflecting this common approach.

- **Racing & Sports:**  High-speed racing and sports games also generally use a **client-hosted or client-server model**, not full rollback. Physics determinism is hard (see next genre), so servers (or a host) track authoritative vehicle/ball state. Clients locally predict their own vehicles and perform visual interpolation of opponents. Ticks are high (60 Hz typical) and latency sensitivity is high for steering/grip, but minor mispredictions can be hidden by smoothing. Failure modes include jitters or collision mismatches, which are mitigated by dead-reckoning and periodic state corrections. Engine features: deterministic vehicle physics if possible, but more commonly a rollback-unfriendly physics engine with server reconciliation. Interpolation of opponent cars/players, and possibly a “spectator” mode camera smoothing. Prediction might use simple extrapolation of velocity. Snapshots of positions and velocities are used for network updates, but full rollback is rarely practical in complex physics scenarios.

- **RTS / MOBA:**  These real-time strategy and MOBA games traditionally use **deterministic lockstep**. Each client simulates the entire world but only sends player commands (build, move, attack) each turn; the simulation is deterministic so every machine stays in sync. The deterministic state includes all unit positions, game-timer, random seeds, etc. Tick rates are low (10–30 Hz or even lower) since gameplay is not frame-critical. Latency tolerance is moderate (players expect some delay but not too high). Failure modes: desynchronisation if a single float, AI behavior or RNG diverges on any client. To support lockstep, engines must fix random seeds, use fixed-point or identical floats, and employ checksums and state rolling backups for desync recovery. As an alternative, some modern RTS use a server-as-referee: clients send commands to a server that re-broadcasts them (still deterministic simulation) – effectively client-server lockstep. A large object count means lockstep’s bandwidth-savings (input-only) is huge. If true determinism cannot be guaranteed, a hybrid model is needed (e.g. server authoritative with frequent small-state updates), but classic RTS rely on pure lockstep with occasional replay validation.

- **Turn-based tactics & Card/Board games:**  Turns are slow and discrete, so network load is light. A **lockstep or authoritative** model works well: clients can simulate moves locally if deterministic, or a server can validate moves. Only player actions and possibly RNG seeds need transmission. Ticks are essentially per-turn, latency sensitivity is very low. State determinism is easy (small state space, explicit turn order, fixed randomness seed). Failure modes are few – mismatches are often simply replaying a turn. Engine features: a deterministic game state and seeded RNG, ability to serialize/deserialize moves as events, and a replay/log of actions (often built-in for undo/AI). UI and animations can be mostly client-side since correctness is decided by the server or consensus on input. The engine should still allow snapshots for save/load and move validation, but rollback is unnecessary (there is no simultaneous input to correct).

- **Co-op PvE / Action RPGs:**  Cooperative multiplayer action RPGs (e.g. Diablo, Destiny-style raids) usually use **server-authoritative** simulation to prevent cheating and handle many players. Clients predict only local movement and minor actions; the server simulates combat outcomes and NPC AI. Determinism can be relaxed since the server is authority. Tick-rates moderate (30–60 Hz). Latency sensitivity is lower than in PvP: minor lag is acceptable. Failure modes include inconsistencies in loot drops or hit registration if clients get too far out of sync, so an authoritative source (server) is common. Engine features: networked health/buff state syncing, area-of-interest management (only send nearby events), and interpolation of other players. Effects (spells, animations) should be played locally and corrected if the server’s result differs (e.g. if an attack misses server-side, one may need to cancel its hit effects on the client). 

- **Physics-heavy / Sandbox games:**  Open-world physics or massive sandbox games (e.g. building games with destructible terrain) virtually require **server-authoritative or hybrid** models because real-time deterministic physics across clients is impractical. The authoritative source (often the server) runs the “true” physics; clients simulate locally and apply occasional corrections. Dead-reckoning and interpolation are heavily used. Tick rates are moderate (30 Hz or less), as too high an update rate is impossible to network. Latency sensitivity is moderate – precise timing matters less if the world is chaotic. Failure modes include simulation divergence and visible state warping; these are handled by reconciliation. Engine requirements: an authoritative physics engine (server instance, or compute on cloud), state-delta compression, and maybe a fallback “physics accumulator” to smooth out corrections. Deterministic lockstep is usually off the table unless the entire physics stack is replaced with a deterministic solver (rare in large 3D worlds). Instead, prediction (e.g. clients assume static or linear motion) plus occasional authoritative corrections is standard.

- **Rhythm games:**  Multiplayer rhythm or music games have unique needs. Typically these games synchronise a common music track and expect millisecond-level input timing. For synchronous play, it’s common to **synchronise clocks and track positions** rather than run simultaneous simulation. A small authoritative server may broadcast the beat/time code, and clients simply play locally in lockstep. Rollback is unsuitable because you cannot “undo” music or taps. Tick rate is effectively the music BPM (timing windows are ~10–50 ms), so any input lag is extremely noticeable. Failure modes include desynchronisation of audio – systems must clock-sync players (e.g. NTP or in-game offset calibration). Engine features: high-precision timer, central timing authority, deterministic input judgement. Effects (on-screen notes, scoring sounds) are purely presentation driven by the confirmed rhythm timeline; speculative events could be used, but typically one just waits for actual input confirmation (because the cost of an extra frame’s audio delay is small compared to causing wrong music).

- **Simulation / Building / Management games:**  Large-scale sims (city builders, sim managers) either run asynchronously or server-authoritative. In rare synchronous multiplayer (SimCity-style), a **deterministic lockstep** can be used for game ticks (often very slow ticks), but more often a server handles global simulation. Tolerance for lag is high; ticks may be once per second or less. Deterministic state includes resource counts, object positions, etc. Failure modes are moderate: e.g. race conditions on shared objects; using an authority solves these. Engine features: tick-based simulation, ability to serialize state on load/save, and event-driven netupdates for user commands (build, demolish). Rollback is rarely used – instead, game commands are applied when received, and clients simply interpolate changes visually.

- **Large-world / MMO games:**  Massively multiplayer games must be **server-authoritative** almost without exception. The world is partitioned (zones or regions) to limit per-client load. Ticks are low (a few Hz for world updates) and latency tolerance is moderate; players expect slight delays in NPC or other-player reactions. Deterministic simulation is not enforced across clients – each client is just a viewer of the server state. Failure modes include late arrivals of world updates, handled by interpolation or effects. Required features: **interest management** (only sync nearby actors), streamable world state, robust authoritative physics/AI on server, and client-side smoothing. Rollback is not feasible; instead, predictive pre-fetch and high-latency accommodating mechanics (e.g. dodge windows) are used.  

Below is a **genre–model comparison table**. In each row, the “Deterministic scope” indicates which parts of the simulation must be identical on all peers (in lockstep/rollback scenarios), and “Engine features” notes key capabilities needed. This highlights which systems (physics, effects, UI) must be deterministic or can remain loose.

| Genre                            | Netcode model               | Deterministic scope                        | Tick/Latency              | Key engine features                                 |
|----------------------------------|-----------------------------|--------------------------------------------|---------------------------|-----------------------------------------------------|
| Fighting / Platform Fighter      | P2P rollback                | Full gameplay state (char. physics, etc)   | 60–120 Hz / Very low      | Fixed-step sim, state-snapshot/restore, input buffer, event journaling, rollback queue  |
| 2D/3D Action/Platformer          | P2P or client/server (opts) | Player controllers, core physics           | 30–60 Hz / Low–medium     | Prediction for movement, interpolation for visuals, optional rollback support            |
| Shooters (FPS/TPS)               | Server-authoritative + pred | Local player state (movement) only         | 60 Hz+ / Medium–high      | Client prediction + server reconciliation, interpolation/extrapolation, authoritative hit detection  |
| Racing / Sports                  | Host-authoritative/dead-reckoning | Vehicle/ball positions (approximate) | 60 Hz / Medium–high       | Dead-reckoning, network smoothing, authoritative physics or leaderboard correction, interpolation  |
| RTS / MOBA                       | Deterministic lockstep      | Entire simulation (unit positions, RNG)    | 10–30 Hz / Low            | Fixed-step with synced RNG seeds, checksums, rollback fallback, command/event queue  |
| Turn-based Tactics / Card Games  | Lockstep or Auth server     | Game logic, RNG seed, turn order           | Turn-based / Very high    | Move serialization, deterministic RNG, action log, replay/rollback for desync recovery |
| Co-op PvE / Action-RPGs          | Server-authoritative + pred | Combat state (HP, position, etc.)         | ~30 Hz / Medium           | State snapshots, predicted movement, authoritative event resolution, freeze-frame corrections |
| Physics-heavy / Sandbox          | Server-authoritative (+ DR)  | Core physics states                        | ~30 Hz / Medium           | Authoritative physics engine, state diffs, dead-reckoning, LOD culling, correction impulses |
| Rhythm                          | Clock-sync (client-side judge) | Timing/sequencer state                  | Per-beat (~240+ Hz) / Ultra-low | Precise timer sync, locked audio clock, input timing buffer |
| Sim/Building/Management         | Lockstep or Auth server      | Game state (resources, env states)         | ~1 Hz (slow) / High       | Deterministic simulation ticks, serialization, event-driven updates, replay for undo     |
| Large-world/MMO                 | Server-authoritative         | Regional environment, AI state             | 1–20 Hz / Medium          | Interest management, streaming state, interpolation, prediction for latency hiding      |

Some observations: **Full rollback is not always default**. It excels in fast 1v1 genres (fighters), but is overkill or impractical for large worlds, heavy physics or non-time-critical games. Universal engine capabilities include fixed-step update, snapshot/restore API, an event bus or journal system, and client-side prediction mechanisms. Genre-specific modules (e.g. deterministic physics, networked UI, particle rollback handlers) can be enabled as needed. Table entries in *italics* denote optional features.

# Rollback-safe presentation (audio, VFX, UI, etc.)

A key insight is **separating deterministic gameplay state from transient presentation state**. The core game state (positions, health, physics) is strictly snapshotted and rolled back as needed. In contrast, things like sounds, particle effects, camera motion, UI animations, and haptic feedback are *not* part of the locked game state – they are side effects. We must design a robust **event/journal system** to handle these effects in a rollback-friendly way. 

## Event journaling and stable IDs 

During each simulation frame, any gameplay action that would produce a sound or visual effect should emit an **event** into a journal instead of playing it immediately. Each event carries a *stable unique ID* (for example: `(frameNumber, entityID, localSequenceNumber)`) so that the same logical event in a re-simulated frame can be recognized. Events are tagged as **speculative** (resulting from predicted inputs) or **confirmed**. A suggested ID scheme is: `EventID = (frame, entity, eventIndex)` where `eventIndex` increments per entity per frame.

The event journal is a time-indexed log of events. After simulation each frame, any new events (e.g. “player fired gun”, “explosion at X,Y”) are appended. They include metadata: event type, parameters, and their confirmation status. The **game logic remains deterministic**, so if we roll back and re-simulate, we will re-generate the *same* events (with the same IDs) if the inputs match; this idempotency avoids duplication. In practice, pseudocode looks like:

```python
class Event:
    frame:int
    entity:int
    index:int
    type:enum
    data:...
    confirmed:bool = False
    played:bool = False

journal = []  # list of Event

def simulate_frame(t, localInput, remoteInput=None):
    apply_input(localInput, isLocal=True)
    predicted = remoteInput if remoteInput is not None else predict_remote_input()
    apply_input(predicted, isLocal=False)
    events = generate_game_events()  # e.g. hit, jump, spawn particle
    for ev in events:
        ev.frame = t
        ev.entity = ev.sourceEntity
        ev.index = next_index_for_entity(ev.entity, t)
        # If this frame had an actual remote input, we can mark confirmation:
        ev.confirmed = (remoteInput is not None and predicted == remoteInput)
        journal.append(ev)

def on_remote_input(frame, inputData):
    if inputData != predicted_input_for_frame(frame):
        # Misprediction: rollback
        rollback_to_frame(frame)
        redo_simulation_from(frame)
    else:
        # Event at this frame is now confirmed:
        for ev in journal:
            if ev.frame == frame and matches_input(ev, inputData):
                ev.confirmed = True
```

When a discrepancy is detected (remote input differs from prediction), we **rollback**: restore the game state to just before that frame, delete all journal events at or after that frame (`journal = [e for e in journal if e.frame < frame]`), and re-simulate. This will *re-log* events. Because our ID scheme is consistent, any event that truly occurred in both runs will have the same `(frame,entity,index)`. Thus, we can avoid double-playing it (by checking `played` flags or skipping if already handled).  

## Speculative vs confirmed events

Speculative events occur on the client immediately (e.g. local player shoots a predicted bullet), and are tentatively put in the journal (typically with `confirmed=False`). If the opponent’s input later proves out this event (or it was local), we mark `confirmed=True`; otherwise, on rollback we simply remove or overwrite it. When rendering frames, the presentation layer reads **confirmed events** (and optionally tentative speculative ones) from the journal for the current frame. Each event should have an *idempotent* handler: it should only cause an effect once. After playing, mark `played=True` so a re-simulation doesn’t replay it. If a predicted event never gets confirmed (because it was wrong), it will have been removed or ignored after rollback.

## Audio and haptics

Sound effects and rumble cannot literally be undone. Common strategies:

- **Immediate speculative playback**: play sounds immediately on the client for responsiveness (e.g. a gunshot sound when the player clicks). Mark the sound in the journal. If a rollback later invalidates that event, *we cannot un-ring the bell*. Instead, engines often simply let the sound finish or fade. To avoid confusion, use short, one-shot sounds that won’t overlap noticeably if re-played. Many fighting games tolerate a mis-predicted sound (e.g. a punch sound for an attack that later misses) since it’s brief. 
- **Confirmation-delayed playback**: alternatively, delay playing certain sounds until input is confirmed. This adds latency to audio feedback (undesirable for feel) but guarantees consistency. A middle-ground is to spec-play on local player actions (never rollback local inputs) but confirm-only for remote actions.
- **Fade or cross-fade policy**: if a sound must be cancelled (e.g. continuous roar or voice line that’s now wrong), apply a quick fade-out or volume dampening when an event is undone. Design sounds to be interruptible (not abrupt on/off). For example:
  ```python
  def play_sound_event(ev):
      sound_id = audio.play(ev.sound, loop=ev.loopable)
      ev.soundHandle = sound_id

  def cancel_event(ev):
      if ev.soundHandle: audio.fadeout(ev.soundHandle, 0.1s)
      # likewise cancel haptics or continuous effects
  ```
- **Duplicate suppression**: because a re-simulated frame might regenerate a similar event, use the event’s ID. If we see a *confirmed* event with the same ID after rollback, skip playing it again (it was already played as a speculative event). This avoids hearing the same gunshot twice.

## Particles and VFX

Particle effects (explosions, sparks, decals) and UI animations are typically **ephemeral** and not part of the authoritative state. We handle them via events:
- On event e.g. “spawn explosion at (x,y)”, add a journal event. For a mis-predicted explosion, we *should not spawn two*. The ID scheme solves this: if the predicted explosion was played speculatively and then the real simulation produces it again, detect same ID and do nothing the second time.
- **Rewind vs replay**: For short-lived particles (smoke puffs), an invalidated one can simply be left to die. For persistent effects (like a scorch mark), one might want to remove it if the event is undone. Implement an effect handle: when playing an effect, get a handle or tag; if the journal event is cancelled, remove or fade the effect. Example:
  ```python
  effect = spawn_particle(effectType, position)
  ev.effectHandle = effect
  # on rollback:
  if ev.effectHandle: effect.destroy(ev.effectHandle)
  ```
  Use this sparingly, as abrupt removals can jarringly “pop” visuals. Often a gentle fade or ignore is sufficient, since players rarely notice a brief extra puff of smoke.
- Particle systems themselves often cannot be deterministic across runs, so we never rely on re-simulating them. Instead, treat them as clients just playing out logged events.

## Animation and camera

Character animations and camera moves can also desync. Approaches:
- **Deterministic animation state**: If possible, include animation frame indices in the rollback state (so on re-sim all clients show the same animation). Many engines allow controlling animation time steps deterministically.
- **Client-side smoothing**: More often, animation is just a local response to gameplay state. On rollback, abruptly switching animations can look bad. Use cross-fades: if an animation should change due to corrected state, blend the outgoing animation into the new one over a few frames.
- **Camera jitter**: If camera position/pan is tied to gameplay (e.g. follow AI), then a rollback could snap the camera. A fix is to treat camera motion as a visual filter with its own smoothing. For example, apply a lerp or spring towards the corrected target rather than instantly teleporting. This is a presentation layer effect, not part of the deterministic state.

## UI and irreversible side-effects

UI elements (scoreboards, damage numbers, menus) and irreversible game consequences (score changes, achievements) require special care:
- **Delayed UI updates**: Game outcome displays (e.g. “Player killed enemy” counter) should only update once the corresponding event is confirmed. If the player’s hit is speculative, show a tentative UI (e.g. a greyed hit marker) and finalize it on confirmation.
- **Confirmed-frame callbacks**: At the moment a frame becomes confirmed (no more rollbacks are possible before it), trigger any “commit” logic there (e.g. award XP, log kill). This avoids awarding XP for kills that were rolled back.
- **One-shot tolerance**: Some UI/haptics (like a short rumble on gunfire) may be played speculatively and never retracted. Usually one extra rumble or toast popup is unnoticeable if mispredicted. But do not replay them on re-simulation.

## Event life-cycle and reconciliation

A useful diagram of the event/presentation flow is shown below. The **Simulation** loop writes to the **Event Journal**; the **Presentation** loop reads from it. On rollback, events are removed from the journal and their side effects cancelled or left to fade.

```mermaid
sequenceDiagram
    participant Client
    participant Sim as Game Simulation
    participant Journal as EventJournal
    participant AudioSys as Audio/VFX System

    Client->>Sim: simulate frame (t) with predicted inputs
    Sim->>Journal: log events (speculative)
    Sim->>AudioSys: output sounds/VFX (mark handles in Journal)
    Note over Client,Journal: When remote inputs arrive:
    Client->>Sim: new input for past frame
    alt misprediction (predicted≠actual)
        Sim-->>Sim: rollback to past state
        Journal-->>Journal: remove events ≥ rollbackFrame
        AudioSys-->>AudioSys: cancel fade earlier effects
        Sim->>Sim: re-simulate frames (with correct input)
        Sim->>Journal: log events (confirmed)
        Sim->>AudioSys: play corrected effects
    else
        Sim->>Journal: mark events confirmed
    end
    Note over Journal,AudioSys: Each frame, AudioSys consumes confirmed events from Journal once.
```

In practice, the engine would iterate this each network tick. The pseudocode above, together with careful assignment of **event IDs** and flags (`confirmed`, `played`), ensures that presentation effects line up with the final game state. Key points: 

- **Stable IDs** prevent duplicates. If a re-simulation generates an event with the same ID as a previously logged (but speculative) one, we skip or overwrite the old event rather than play it twice.  
- **Idempotent handlers** mean “play sound X on event Y” has no extra effect if Y is re-encountered.  
- **Cancellation policies** ensure that irreversible or long-running effects are gracefully handled if their cause is undone. For example, a looping battle music might be bound to a fight start event – if the fight start was wrong, fade the music out.  

## Engine feature recommendations

To support all of the above in an engine-agnostic way, implement the following features and APIs:

- **Deterministic simulation boundary:** A clear boundary between deterministic game logic (which can be snapshotted and rolled back) and presentation. All nondeterministic systems (rendering, OS time, audio playback) should be on the “presentation” side.  
- **Rollback-aware event bus:** A global event manager that assigns unique IDs to events, logs them by frame, and can prune old events. It should support flags (speculative vs confirmed) and a way to mark events as handled.  
- **Effect handles & cancellation API:** When playing any side effect (sound, particle, UI element), return a handle or reference. Store that in the event record so it can be cancelled. Provide a method like `cancel_effect(handle)` or `fade_out_effect(handle)`.  
- **Deterministic options for physics/animation:** Where possible, offer a deterministic mode (fixed time-step, fixed-point math, synced RNG) so that rollback can re-simulate physics. If not, allow those systems to be excluded from rollback state and handled via corrections.  
- **Replayable input/event logs:** Engine should optionally record all inputs and events so that a simulation can be deterministically replayed (useful for rollback re-sim or debugging desyncs).  
- **Per-system rollback policy:** For each subsystem (audio, UI, particles, etc.), define how it behaves on rollback: ignore (purely visual), replay (idempotent), or cancel (irreversible must be undone).  
- **Confirmed-frame callbacks:** Allow scheduling callbacks when a frame is fully confirmed (no more rollbacks can affect it). This is where one would commit score changes or perform cleanup.  
- **Debug inspection tools:** Ability to visualize the event journal, current buffer of predicted inputs, and to step through rollbacks frame by frame for debugging.  
- **Configurable prediction/rollback:** Let developers tune how many frames of input to predict, or optionally disable rollback per genre (some games may stick to input delay instead).  

By designing the engine with a firm simulation/presentation separation and an event-journal mechanism, you can support rollback across many genres while keeping effects consistent. Effects that **must not be rolled back** (e.g. persistent world changes, player chat messages, irreversible stats) should only be triggered on confirmed frames.

**Sources:** Authoritative discussions of lockstep vs rollback, physics determinism, and GGPO-style rollback guided these recommendations. The Unity engine documentation also explicitly describes using server-authoritative simulation with client prediction for high-performance games, illustrating that choice for shooter/racing genres. The above design synthesises these insights into a unified, engine-agnostic blueprint.

