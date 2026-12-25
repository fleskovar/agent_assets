# Rollback Netcode Engine Architecture

Rollback netcode requires the game engine to run a **fully deterministic** simulation at a fixed tick rate, capture and restore snapshots of game state, and perform local input prediction and reconciliation. In each frame, the engine samples local inputs immediately, updates the simulation, renders output, and sends the inputs over the network. Remote inputs arrive with latency, so the engine must predict missing inputs (typically by repeating the last known input) and continue the simulation. When actual inputs arrive later, the engine detects any mismatches and **rolls back** to the saved state at the divergence point, then re-simulates forward to the present frame before rendering. The overall loop must ensure all clients run the same simulation given the same inputs. Key components include:

- **Fixed Timestep Simulation:** The engine uses a constant tick (e.g. 60 Hz), running one deterministic frame per tick regardless of rendering. All physics, game logic, and state updates happen in this step. This ensures clients stay in lockstep, except for latency.
- **Input System:** Each frame the local player's inputs (e.g. controls) are sampled and applied to the simulation immediately. The inputs are buffered per frame and sent to other peers (or to the server). If remote inputs for a given frame aren’t yet available, a predicted input is used (usually the last received input).
- **Snapshot Manager:** After each tick, the engine saves a snapshot of the entire game state (or the differences) to a ring buffer. The **snapshot** must include all deterministic state (positions, velocities, game variables, random seeds, etc.). Saving can be implemented by memcpy’ing a contiguous state block, or by incremental diffing (Easel, for example, snapshots only changed data).
- **Network Manager:** A networking layer sends each frame’s local input (and optionally recent past inputs for redundancy) to peers (or to a server). On receipt of remote input packets, inputs are inserted into the corresponding frame in each remote player’s input queue. Packets may be unordered or dropped, so inputs often carry a frame index and checksum, and reliable acknowledgment/resend logic is used to ensure delivery.
- **Rollback & Re-simulation:** When a packet arrives late for a past frame, the engine compares the new input to what was predicted. If it differs, the engine **restores** the saved state snapshot from the frame before that input, then replays the simulation forward from that frame to the current tick, applying the correct inputs. All frames up to the present are recalculated before rendering. This must happen within the same tick budget to avoid noticeable lag.
- **Rendering & Side Effects:** Rendering (graphics, audio, UI updates) is decoupled from the simulation. The game displays the *current* game state after each simulation step. However, visual and audio effects triggered during simulation may need special handling: because rollback can “undo” state, effects like sounds or particles triggered on mispredicted actions must be cancelled or smoothed. A common strategy is to log effect *triggers* in state, and if rolled back, stop/fade them. Short, non-critical effects can be allowed to play out (impact sounds or short particles) since quick cancellation is jarring. Camera, UI and animation should also be tied to game state so that a rollback rewinds or corrects their state (or smooths over changes).
- **Determinism:** *Every* aspect of simulation must be deterministic across machines. Use fixed-point or controlled floating-point math, a single global RNG seed, and avoid any unsynced randomness or multi-threading that could diverge. Common pitfalls include physics engines with floating-point drift, non-deterministic physics steps, or inconsistent order of operations. The engine must guarantee “same inputs ⇒ same outputs”. Periodic checksums or hash comparisons can detect desyncs during development.

```mermaid
flowchart TB
    subgraph GameLoop [Main Game Loop]
      A[Capture local input (frame N)] --> B[Predict/apply remote inputs]
      B --> C[Advance simulation (tick) to frame N]
      C --> D[Save snapshot of state (frame N)]
      D --> E[Render frame N (graphics, audio, UI)]
      E --> F[Send local input(frame N) over network]
    end
    subgraph NetworkFlow [Network Events]
      F --> G[Network: remote receives input]
      G --> H[Remote input arrives (for some frame k<N)]
    end
    H --> I{Prediction correct?}
    I -- Yes --> J[No action needed]
    I -- No --> K[Restore snapshot at frame (k-1)]
    K --> L[Re-simulate frames k..N using correct inputs]
    L --> D
```

```mermaid
sequenceDiagram
    participant Local
    participant Remote
    loop Each fixed frame (tick)
      Local->>Local: Sample local input (frame N)
      Local->>Local: Use predicted remote input (if missing)
      Local->>Local: Simulate frame N
      Local->>Local: Save state snapshot (frame N)
      Local->>Local: Render frame N
      Local->>Remote: Send input for frame N
      alt Remote input arrives late for frame k
        Remote->>Local: Input for frame k arrives
        Local->>Local: Detect mismatch at frame k
        Local->>Local: Restore state at frame k-1
        Local->>Local: Re-simulate frames k..N
      end
    end
```

These diagrams illustrate how inputs and states flow. Crucially, the engine must maintain a **history of past states** (a ring buffer of snapshots) and inputs. On each tick it applies local input immediately, predicting remote input if needed. When the real remote input is received (often several ticks later), the engine restores the saved state from just before that tick and re-simulates all subsequent ticks with the corrected input. The final state is then rendered, so the local player always sees a continuous game (any corrections “jump” instantaneously).

**Audio, Animation and Effects:** Audio cues, particle effects, and animation state generally **aren’t fully rewound** during a rollback. Instead, effects are tied to events. For example, a “punch landed” event triggers a sound. If a later input says the punch was blocked, the event’s state is rolled back and the sound is silenced or faded. Likewise, particle effects may be cancelled or let finish. Camera and UI usually follow player positions and thus will adjust when the simulation state corrects. Many implementations also smooth out corrections (e.g. rubberband) to avoid jarring pops. 

**Timeline of Predicted Frames:**  Consider a 60 Hz game with 3 frames of input delay. If the local player presses a button at frame 100, it is sent instantly but only applied after frame 103. Meanwhile, frames 101–103 are simulated with the last known remote input (prediction). If the remote input for frame 100 arrives at frame 103, the engine will restore to frame 99 and replay frames 100–103 with the true remote input. The result is that frame 103 is rendered with the corrected state. In practice, by adding a fixed delay of a few frames, most inputs arrive on time, so rollbacks are infrequent. 

## Trade-offs and Mitigations

Rollback nets have several trade-offs. Each has architectural and algorithmic remedies:

- **Prediction Errors (Inconsistency):**  Mis-predicting remote inputs causes “snaps” or jumps in game state. Mitigation:  
  - *Design for Rollback:* Add extra animation frames or startup frames so that when remote inputs arrive, the important action is just beginning. For example, include a brief wind-up before a punch. Remote players may then see the end of the animation rather than the entire motion, reducing visual artifacts. This requires animators to anticipate common actions.  
  - *Fixed Input Delay:* Intentionally render frames a few ticks behind local input. For example, apply a 3-frame delay: input for frame N is sent at N but rendered at N+3. This way, local and remote inputs usually arrive before being applied, greatly reducing rollbacks. Make this delay configurable (players often choose 0–6 frames). The engine can adaptively increase delay when latency spikes. *Implementation:* Expose a parameter (e.g. `inputDelayFrames`) and buffer inputs accordingly. In the main loop, simulate using inputs from `(currentFrame - inputDelay)`. Test by simulating high-latency (e.g. 100 ms) in QA and ensuring rollbacks drop as delay increases.

- **Performance (CPU Budget):** Rollbacks require re-simulating multiple ticks within one frame. If each simulation tick takes *T* ms, rolling back *R* ticks takes *R×T* ms. In a 60 Hz game (16.7 ms per frame), even 5–10 ticks of rollback can overflow the budget. Mitigation:  
  - *Optimize Simulation:* Ensure the game logic per tick is very fast. Use simple physics, limit collision checks, avoid heavy algorithms per frame. Profile the rollback routine to eliminate bottlenecks (e.g. cache-friendly data, avoid memory allocations during simulate).  
  - *Limit Tick Rate or Rollback Depth:* If the game is very CPU-intensive (e.g. complex physics), consider lowering tick rate (e.g. to 30 Hz) or capping maximum rollback frames. Use more input delay instead of deep prediction in that case. Expose knobs like `maxRollbackFrames`.  
  - *Decouple Rendering:* Render once per frame, but allow simulation to run multiple ticks internally. Use frame time budgets and possibly multi-thread simulation vs rendering. If the simulation overruns, the engine may choose to skip frames or increase delay (dynamic throttling) to break the “spiral of death”.  
  - *Test/Validation:* Measure worst-case rollback time (simulate backlog). Ensure re-simulating R frames fits within a single frame (e.g. 2 ms). If not, adjust tick rate or delay.  

- **State Snapshot Overhead:** Saving full state each tick can use a lot of memory and time. Mitigation:  
  - *Incremental State:* Only snapshot changed data (deltas) instead of full state. For example, keep a diff of entity states each tick. This is complex but reduces time and memory.  
  - *Efficient Serialization:* Use a large contiguous memory block or a serialization library to copy state quickly. For example, in C++ put all game state in one struct and use `memcpy`. Reuse buffers to avoid allocations.  
  - *Garbage Collection:* Limit dynamic memory usage. Pre-allocate arrays of entities, avoid unpredictable heap allocations mid-simulation.  
  - *Test/Validation:* Track memory used by the snapshot ring buffer (state size × buffer length). Ensure it fits. Profile snapshot time per tick and optimize critical paths.

- **Non-Deterministic Effects:** Floating-point differences, random numbers, animations and audio can break determinism. Mitigation:  
  - *Deterministic Maths:* Use fixed-point or deterministic float (always same hardware math modes), or run physics with an engine guaranteed deterministic across platforms. Seed any RNGs from a fixed seed synchronized at game start. Do not use system time or asynchronous tasks.  
  - *Stateful Effects:* Treat audio/particle triggers as events in state. On re-simulation, re-fire events. On rollback, cancel or dampen incorrectly predicted ones. For example, store a boolean “playedHitSound” in state; if it rolls away, fade out the sound.  
  - *Testing:* Run multiple clients on the same system with artificial latency. Verify that given identical inputs they never diverge (use checksums). Log and debug any desyncs.  

- **Network Reliability:** Lost or reordered packets can cause missing inputs. Mitigation:  
  - *Input Redundancy & ACKs:* Each input packet can include the last *N* frames of inputs, so a lost packet is recovered from subsequent ones. Upon receiving inputs, send ACKs back. If a packet is missing, retransmit or use redundancy. GGPO SDK uses reliable UDP with acknowledgement to ensure no frames are permanently missed.  
  - *Dead Reckoning:* (Optional) If packet loss is severe, clients can extrapolate movements of remote players over one tick, but this adds complexity.  
  - *Test/Validation:* Introduce packet loss and jitter in testing. Ensure the game continues without hanging, using input buffering and timeout.  

- **One-Sided Advantage (Clock Drift):** In pure P2P, one fast client can simulate more ticks while others wait, causing uneven rollback loads. Mitigation:  
  - *Frame Locking:* Enforce that no client runs ahead more than a certain number of ticks. If a local clock is ahead, pause simulation briefly.  
  - *Clock Sync:* Use ping times to synchronize the notion of “current frame” across clients. For example, timestamp packets and adjust local frame counters so all peers agree on frame indices. (Easel uses in-band clock sync on input packets.)  
  - *Server Authority:* In client-server mode, the server decides the authoritative tick count; clients must reconcile to it. This avoids drift but adds round-trip delay.  

- **Security & Cheats:** P2P rollback trusts all inputs, so a hacked client can send bad inputs. Mitigation:  
  - *Authoritative Arbiter:* Use a server or one designated host to verify inputs. The server can check for illegal moves or filter out cheats, then broadcast the valid inputs to clients. This combines rollback with an authoritative model (Easel’s server-authoritative peer-to-peer).  
  - *Checksum Validation:* Periodically compare checksums of the full state across peers. A large mismatch can trigger a desync or disconnect of the offending client.  
  - *Limit Complexity:* Keep gameplay finite and deterministic so cheating requires more effort.  

Each remedy above should be implemented explicitly in the engine. For example, to add input delay, buffer inputs in an array such that the simulation applies inputs from a few ticks ago. To manage snapshots, create a `GameState` struct and maintain a circular buffer of these structs. Expose config (like `MaxRollbackFrames`, `InputDelay`, `DeterminismMode`, etc.) to tune performance and consistency. Test each feature thoroughly under simulated network conditions (lag, jitter, loss) and with debug overlays (e.g. showing “rollback occurred” markers on-screen). The result is a game engine architecture that remains **engine-agnostic** (it doesn’t rely on Unity, Godot, or Unreal specifics) and supports rollback netcode in any genre requiring tight input synchronization. All the above components and practices form the blueprint of a rollback-capable game engine, enabling responsive online play while hiding network latency.

**Sources:** Authoritative resources and implementations of rollback networking (GGPO SDK documentation, technical blogs, and articles) were used to distill these requirements and architectural guidelines.