# Multiplayer without a deciding server

Players exchange only commands. Each machine calculates the whole game, so all machines must get **exactly** the same result.
Nothing corrects a difference.

| Variant | How it works | Fits |
| --- | --- | --- |
| **Lockstep** | Wait for everybody's commands of a tick, then run it. Input is delayed by a few ticks to hide the wait | Strategy games with many units, few players |
| **Rollback** | Guess the missing commands ("same as before"), run on, and go back when the real ones differ | Fighting games, two to four players |

**Advantages:** very little data, whatever the number of units, and no server for the rules.

**Costs:**

- Exact numbers on all machines. Use fixed-point for everything in the state, and see
  [repeatable results](../../game-simulation-core/references/repeatable-results.md).
- One slow player slows everybody down.
- Every machine knows the full state. Hidden cards and maps can't be protected.
- Joining in the middle needs a full state from another player.
- All players need the same version of the game and config.

**What you need in addition to the default model**

1. Send each command to all players, with its tick. Send the last few ticks again, against loss.
2. Agree on the seed and the player order before the start.
3. Compare `Hash()` of an old, confirmed tick every second. If it differs, stop the match and save both recordings. Going on makes no sense.
4. For rollback: keep the last snapshots, restore the one at the first wrong guess, and play forward. `Timeline` of `game-replay-undo-save`
   shows how to restore and replay, but it records known commands and does not guess.

The supplied code is for the server model. The rules stay the same, but the exchange of commands must be written.
