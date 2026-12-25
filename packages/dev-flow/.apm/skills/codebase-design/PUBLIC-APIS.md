# Interfaces that you cannot change with their callers

An HTTP API, an event, a published package, a file format, a plugin hook. Its callers have a
different release than you, so each mistake in the interface stays.

## What the interface includes

With sufficient users, somebody depends on **each** behaviour that they can observe: the order of a
list, the text of an error, the time it takes. So:

- Expose as little as possible. It is easy to add a field and difficult to remove one.
- Write the contract first: types, errors, limits, order. Then implement it.
- Read data from outside with a check of its shape, at the seam. Inside the seam, trust the types.

## Change it by addition

| Change | Safe? |
| --- | --- |
| New optional input, new output field, new operation | Usually. A strict reader can reject an unknown field |
| New value of an enum in the output | Only if callers were told to accept unknown values |
| New required input, stricter check, different default | No |
| Remove, rename or change the type or meaning | No |

If it is not safe, add the new form beside the old one, move the callers, then remove the old one. The
`migrate-safely` skill has the steps (package `dev-flow-deliver`, if installed). Two versions at the
same time are a cost: have an end date.

## One shape for each thing

- **Errors:** one shape for all operations, with a fixed code for programs and a message for people. Do
  not return internal details. Never report a failure as a success with an error inside.
- **Lists:** a limit from the first day, and a stable order. If records are added during reading, a
  page number skips or repeats records. A cursor does not.
- **Names:** follow the API that exists, also if you prefer a different style.

## Requests that are safe to repeat

A timeout does not tell the caller if the operation occurred. The caller tries again. So each
operation with an effect, such as a payment, needs an **idempotency key**, or a clear statement that a
repeat is not safe.

1. **The key names the intent.** The caller creates it one time and sends it again with each retry. A
   key with a time or a new random value for each attempt protects nothing. User and amount is also
   wrong: two real payments can be equal.
2. **Claim the key in one atomic step,** before the effect: insert it under a unique constraint. "Look,
   then insert" lets two requests through.
3. **Store a hash of the request.** The same key with different content is an error of the caller.
   Reject it.
4. **Decide what a second request gets** while the first one runs. The simple answer is a conflict
   error. Never let it through because the first one appears to be blocked.
5. **Store the final answer,** also a final rejection, and give it again. If the result is unknown, for
   example after a timeout to the provider, keep it as unknown and find out. Do not try again blindly.
6. **Keep the key longer than the longest retry.** This includes a queue that is replayed after a week.

Test this with two real requests at the same time, and with a process that stops between the claim and
the answer.
