---
name: game-multiplayer
description: >-
  Makes a game multiplayer when every player runs the same simulation and an authoritative server decides. Covers client
  prediction, server reconciliation and rollback, lag, jumps, showing effects once, cheating, hidden information and
  undo online, with tested C# code. Also covers lockstep and rollback without a server. Works with any networking library.
  Use when adding online play, choosing a network model, or fixing lag, rubber-banding, desyncs or cheating.
---

# Multiplayer

The default here: **every player runs the rules, and the server decides.**

1. You press a button. Your machine applies the command at once, so the game feels instant.
2. The command also goes to the server. It runs the same rules with everybody's commands.
3. The server's state arrives later, so it describes the past.
4. Your machine goes back to that state and plays your newer commands again. If the prediction was right, you see nothing.

This needs rules as described in [game-simulation-core](../game-simulation-core/SKILL.md). Without them, stop and do that first: prediction
means running the same rules many times.

**Start from the code.** Copy [PredictedGame.cs](assets/PredictedGame.cs), [ShownEvents.cs](assets/ShownEvents.cs) and
[PredictedGameTests.cs](assets/PredictedGameTests.cs). They contain no network code. The tests use delayed messages on one machine.

## Choose the model

| Model | Sent | Choose it when | Main cost |
| --- | --- | --- | --- |
| **Server decides, players predict** (default) | Commands up, state down | Action games, strangers, cheating matters | A server, and visible corrections |
| Server decides, no prediction | Commands up, state down | Turn-based and slow games. A short delay is fine | Your own actions are late |
| No server, exchange commands | Commands only | Fighting games with two players, or strategy games with thousands of units | Exact numbers on all machines, and weak protection. See [without a server](references/without-a-server.md) |

Start with the second model if the game is turn-based. Prediction can be added later, because both use the same rules.

## The messages

| Message | Contents | Delivery |
| --- | --- | --- |
| Player → server | The commands of the last few ticks, with tick, and the branch number | Fast and unreliable. Repeating the last ticks repairs a lost message |
| Server → player | State, its tick, the branch number | Fast and unreliable. The newest one wins |
| Join, leave, chat, undo request | | Reliable |

Before the match, compare the game version and config version. Different rules on the two sides look like constant lag.

## Player's side

Each tick: collect local commands, call `Advance`, send them. When a state arrives: call `OnServerState`.

- **Run ahead.** The player's tick must be ahead of the server by the travel time plus a small reserve, so that commands
  arrive before the server needs them. If they arrive late, run slightly faster until they don't.
- **Stop when the server is silent.** `CanAdvance` becomes false. Show "connecting" if it lasts.
- **Show each event once.** Replayed ticks report their events again. Ask `ShownEvents.IsNew` before playing a sound or effect.
- **Don't show what you can't know.** Show the swing of the sword at once. Wait for the server before showing a kill, a rare drop or a
  final score, because taking those back feels terrible.
- **Smooth the corrections.** Keep the difference between the shown and the corrected position in the *display*, and let it shrink in
  about a tenth of a second. If it is large, jump. The rules always use the corrected position.
- **Other players** keep doing what they did last. That is a guess, so being hit or pushed always causes a correction.
  Showing others slightly in the past looks smoother, but then what you see and what you hit differ.

## Server's side

- **Commands are requests.** The rules check owner, range and cooldown. The server also checks that the player who
  sent a command is the player named in it.
- **Limit what arrives:** at most a few commands for each player and tick, only ticks near the present, each command once.
- **A late command** is used at the next tick or dropped. Never go back in time for one player, because all others would jump.
- **Send full states first.** Then send only the changes, when the size is a measured problem.
- **Record on the server.** Its game is the true one, so its recording is the replay.

More about hidden information, cheating and many players: [server side](references/server-side.md).

## Undo online

Undo is a request. The server accepts or refuses it (a vote, or only in a cooperative game), restores the state, and raises the
branch number. Each player who sees a higher number drops their waiting commands and takes the server's state. Commands with
an older number are ignored, otherwise they would leak from the abandoned timeline into the new one. `Timeline` of
[game-replay-undo-save](../game-replay-undo-save/SKILL.md) does this for the server, and `PredictedGame` for the player.

## Test before you use a real network

1. Two players on one machine, with an artificial delay. Then add lost messages, doubled ones and ones in the wrong order.
2. When the players stop pressing buttons, all states are equal to the server's after the delay.
3. Make the player's rules deliberately wrong. The error must stay small, because the server corrects it.
4. Play it yourself with 100 and 200 ms of travel time and some loss. Numbers can't tell you if it feels good.
5. Measure the time for one tick. After each server state, the player runs all ticks of the round trip again in one frame: about 12 ticks at
   200 ms.

Point 2 is in the supplied tests, together with undo and silence of the server. The rest depends on your game and library.

## Find the cause

| You see | Probably |
| --- | --- |
| Your own character jumps back all the time | Commands arrive too late, or the versions of the rules or config differ |
| It jumps only when somebody touches you | Normal. Improve the smoothing |
| Sounds play twice | `ShownEvents` is missing |
| It stutters every few frames | Replaying ticks takes too long. Measure `Step` |
| It is worse after each undo | Commands of an old branch are used |

## Networking library

None is required. It must send small messages quickly, both reliable and unreliable, and report who is connected. Turn off its own
synchronisation of objects and its own prediction, because two systems that correct positions fight each other. If you prefer a
library that brings its own prediction, use its model completely and not this code.

## Further reading

- [Client-side prediction and server reconciliation](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html)
- [State synchronization](https://gafferongames.com/post/state_synchronization/) and
  [deterministic lockstep](https://gafferongames.com/post/deterministic_lockstep/)
- [Introduction to prediction](https://docs.unity3d.com/Packages/com.unity.netcode@6.5/manual/intro-to-prediction.html) in Unity's Netcode for Entities
