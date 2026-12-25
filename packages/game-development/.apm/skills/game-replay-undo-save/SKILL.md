---
name: game-replay-undo-save
description: >-
  Adds replays, undo, rewind and save games to a game with a separate simulation, using snapshots plus a log of
  commands. Includes tested code for recording, jumping to a moment and undoing, and rules for save files that survive
  updates.
  Use when adding or fixing replays, a kill cam, undo, rewind, checkpoints, save and load, or old saves that no longer open.
---

# Replays, undo and saves

Three features, one mechanism: **a snapshot is the full state, and a log is the list of commands for each tick.** To reach any
moment, restore the nearest snapshot before it and play the commands from there.

This needs rules as described in [game-simulation-core](../game-simulation-core/SKILL.md). If the rules live in engine objects, move
them first. Recording positions instead gives a video, and not a game that you can continue.

**Start from the code.** Copy [Timeline.cs](assets/Timeline.cs) and [TimelineTests.cs](assets/TimelineTests.cs). It records,
jumps and undoes. `Timeline` is an `IMatch` for live play, and `Playback` is one for watching, so the display uses both like a normal match.

| You want | Call | Keeps the recording? |
| --- | --- | --- |
| Play and record | `Advance` | Adds to it |
| Watch the recording | `new Playback(timeline)`, after `GoTo` to the start | Yes |
| Jump, rewind, scrub | `GoTo` | Yes |
| Undo | `UndoTo` | Forgets everything after that moment |

## Which one stores what

| | Contains | Survives an update of the game? |
| --- | --- | --- |
| **Save** | One state | **Yes, it must.** It has a version number and upgrade steps |
| **Replay** | First state, all commands, regular snapshots, game version, config version | Usually not. New rules give another result. Say so in the UI, or keep the old version |
| **Undo** | Recording in memory | Not needed |

Use the commands for replays and not for saves. A save made of commands breaks when you change one balance value, and takes longer
to load the longer the match is.

## Undo

- **Undo is above the rules.** The rules only know the present. A layer above them restores an older state.
- **Undo goes back in time. It does not reverse actions.** Reverse actions need new code for each feature, and are wrong as
  soon as one action has a side effect.
- **Luck is undone too.** The seed is in the state, so the same move gives the same roll. Otherwise players undo until they win.
  If the design wants new luck, change the seed after the undo, as a recorded command.
- **Choose the step.** In a turn-based game, remember the tick before each move and undo to it. In a real-time game, go back a
  fixed number of seconds.
- **Count the branches.** `Branch` goes up at each undo. A command that carries an old number belongs to a timeline that no
  longer exists, so ignore it. This matters online.
- **Redo:** keep the removed commands until the player does something new. The supplied code doesn't include it.

## Display after a jump

After `GoTo` or `UndoTo`, many ticks have run without display:

1. Rebuild views from the state: create missing ones, remove those that no longer exist.
2. Don't play the skipped events. `GoTo` already drops them.
3. Forget which events were shown after that tick: `ShownEvents.ForgetFrom` in [game-multiplayer](../game-multiplayer/SKILL.md).
4. Don't blend between the old and the new position. Set the previous state equal to the current one (`Snap` of the runner in `unity-game-shell`, if installed).

## Snapshots: how often?

More snapshots mean faster jumps and more memory. The code takes one every 300 ticks (5 seconds). Measure with a real match, then
change the number. For long matches with undo limited to the last minutes, drop the oldest snapshots and their commands together.

## Save files

Read [save files](references/save-files.md) before you write one. In short: a separate class for the file, a version number,
one upgrade step for each version, and never overwrite the only good copy.

## Traps

| Trap | Result |
| --- | --- |
| Copying a state that contains a reference or list | The snapshot changes together with the game |
| A value outside the state: a static field, a cache, a timer in the display | Correct until the first jump |
| Changing config during a recorded match | The replay shows another game. Start a new recording from the current state |
| Replaying with another game or config version without a check | The replay slowly drifts, and it looks like a bug in the rules |
| Undo without removing later snapshots | Jumping forward returns to the abandoned timeline |

## Check

- The state after `GoTo(t)` equals the state of live play at tick `t`, for several `t`, backwards and forwards.
- Undo, then the same commands, gives the same end. Undo, then other commands, gives another end.
- Save, load, play on: the same result as without the save.
- One real save file of each released version stays in the tests and still opens.

The first two are in [TimelineTests.cs](assets/TimelineTests.cs). Write the last two with your file format.

## Pros and cons

- **Pro:** new features get replay and undo for free, as long as their data is in the state.
- **Pro:** a bug report can be a recording that you can run again.
- **Con:** all rules must be repeatable. One mistake breaks the whole recording, so keep the test from
  [game-simulation-core](../game-simulation-core/SKILL.md#the-one-test-that-you-must-have).
- **Con:** replays end with a version. If they must live longer, record the display data as a second format.

**Further reading:** [Memento](https://refactoring.guru/design-patterns/memento),
[video: Capture Game State Snapshots](https://www.youtube.com/watch?v=sDNLXnIJP6k)
