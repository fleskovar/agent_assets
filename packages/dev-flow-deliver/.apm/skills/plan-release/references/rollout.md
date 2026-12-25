# Staged rollout

The numbers on this page are start values. Replace them with values from the history of your
system. A small product with 40 users cannot see a 1% change: use fewer stages and look at each
error.

## Stages

| Stage | Who gets it | Go to the next stage when |
| --- | --- | --- |
| 1. Test environment | Nobody | The full suite and the main journeys pass |
| 2. Production, feature off | Nobody | The deployment is healthy, and nothing changed |
| 3. Team | Internal users | One day without a new defect |
| 4. Canary | About 5% | One day, all limits green |
| 5. More | 25%, 50%, 100% | The same limits at each step |
| 6. Clean up | All | One week. Then remove the flag and the old path |

Include a time with high load in the canary. A quiet night proves little.

## Limits

Compare the canary with the group that does not have the change **at the same time**. A
comparison with last week also measures the difference between the weeks.

| Signal | Advance | Hold and investigate | Roll back |
| --- | --- | --- | --- |
| Error rate | Within 10% of the baseline | Up to 2 times the baseline | More than 2 times |
| Slowest 5% of requests | Within 20% | 20% to 50% slower | More than 50% slower |
| Business result, such as completed orders | Same or better | Less than 5% down | More than 5% down |
| Wrong or lost data | None | - | One case |

**Hold** has an end. If you cannot explain the number in the agreed time, roll back.

If the team has a service level objective, look also at how fast the change uses the error
budget. When the budget is empty, release only corrections.

## Feature flags

- Each flag has an owner and a date of removal. Create the removal ticket with the flag.
- The default is off, and also when the flag service does not answer.
- Test both states in CI.
- Do not put one flag inside another. Two flags have four states, and nobody tests four.
- A flag does not protect a schema change. Both states must work with the schema.
