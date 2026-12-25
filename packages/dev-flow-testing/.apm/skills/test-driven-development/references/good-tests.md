# Good tests

The rules for the test code. For the shape of the full suite, see
[suite-design.md](suite-design.md).

## Rules

- **One behaviour for each test.** Separate arrange, act and assert.
- **Name the behaviour:** `refund_over_original_amount_is_rejected`, not `refund_test_2`.
- **Use the public interface**, for the check also. If you create a user through the
  interface, read the user through the interface. Do not query the table.
- **Assert the value**, not "a list" or "no exception". For a failure path, assert the error.
- **Pin each boundary from both sides.** One row at the limit cannot separate `<=` from `<`.
- **Cover the edges that you can name:** empty, one, boundary, duplicate, failure.
- **Make each input explicit:** clock, ids, random values, locale, order and configuration.

```typescript
// Good: observable behaviour through the interface
test("created user is retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  expect((await getUser(user.id)).name).toBe("Alice");
});

// Bad: pinned to the implementation, and proves nothing about the result
test("checkout calls paymentService.process", async () => {
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

## Expected values need an independent source

Take each expected value from the specification, a worked example, a hand calculation or an
oracle. Write down which one. Never copy it from the output of the code, and never calculate
it the way that the code does.

```typescript
// Bad: passes by construction
expect(total(items)).toBe(items.reduce((sum, i) => sum + i.price, 0));
// Good: a known value
expect(total([{ price: 10 }, { price: 5 }])).toBe(15);
```

A characterisation test is the one exception. It pins what legacy code does now, before a
refactor. Its name or README must say so.

## Mocks

Mock only at a system boundary that you do not control: an external API, time, randomness.
Do not mock your own modules. For a database or a file system, prefer a real test instance.
To test a crash or a rollback, cause a real one: stop the process, or let the real transaction fail.
A mock that throws does not show what the database keeps.

- **Mock a port that you own**, not a vendor type. Prefer a small fake that implements it.
- **Pass the dependency in.** A function that creates its own client cannot be tested.
- **Give the port one function for each operation** (`getUser`, `createOrder`). A generic
  `fetch(endpoint)` puts logic into each mock.
- **Take the behaviour of the fake from the real dependency:** a recorded response, its types
  or a contract test. A mock that returns what the dependency never returns hides defects.

## Anti-patterns

| Anti-pattern | How you see it | Correction |
| --- | --- | --- |
| Coupled to the implementation | The test breaks in a refactor, and the behaviour did not change | Assert the result at the seam |
| Tautology | The expected value repeats the calculation | Use an independent value |
| Mock drift | Tests pass, and the real dependency fails | Add a contract or integration test |
| Bulk tests | All tests exist before any code | One behaviour for each cycle |
| Happy path only | No failure or boundary rows | Add the edges |
| Hidden flakiness | A retry, a sleep or a skip | Find the ambient input and make it explicit |
