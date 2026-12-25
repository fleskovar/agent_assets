# Server side: hidden information, cheating and many players

## Hidden information

Anything that reaches a player's machine can be read there. Hiding it in the display is not enough.

- **Make a copy for each player** and remove what they may not know: units in the fog, cards of others, traps, the contents of a chest.
- **Never send the real seed.** Whoever has it knows all future rolls. Send another number that is not 0, and let the player's machine
  show the swing at once but the damage number only when the server's state arrives.
- **Remove empty hints too.** The number of units, the next ID and gaps in the ID list can tell that something hidden exists.
  If that matters, give each player their own IDs.
- **Consequence:** the player's rules must work with missing units, and a hash of the player's state can't be compared with the server's.
- **Test it:** make the copy for player A, and check that nothing about B's hidden units is in it.

## Cheating

| Cheat | Protection |
| --- | --- |
| "I hit for 9999" | Impossible: commands contain only wishes |
| Attack without cooldown or range | The rules check it on the server |
| Commands for another player | The server compares sender and player |
| Many commands or old ticks | Limits for each player |
| Seeing hidden things | Not sent |
| Speeding up the clock | The server decides how many ticks pass |
| Automatic aiming | Can't be prevented by the rules. Look for it in the recordings |

## Many players

Order of steps. Measure after each one:

1. Send changes only, or send distant things less often.
2. Send each player only what is near.
3. Then each player's machine doesn't know everything, so its rules must accept missing units, as with hidden information.
4. Split the world into areas with their own simulation. Crossing a border then needs its own design, so avoid it as long as you can.

## Where the server runs

| | Good | Bad |
| --- | --- | --- |
| Dedicated server | Fair, and hard to cheat | Costs money for each match |
| One player is the server | Cheap | That player has no delay, can cheat, and ends the match by leaving |

The rules have no engine code, so the server can be a small .NET program without the game engine.
