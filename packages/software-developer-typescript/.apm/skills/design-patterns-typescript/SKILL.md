---
name: design-patterns-typescript
description: The design patterns from the clean-code-developer standard in TypeScript that a Python or C# developer recognises — small classes with constructor injection for anything with collaborators, plain functions for rules, discriminated unions instead of Visitor and State, named `Error` classes for failure, and no closure factories or dependency-injection container. Use when choosing how to structure TypeScript code, not just how to write a line of it.
type: reference
theme: code-craft
best_for:
  - "Implementing Strategy, Factory, Adapter, Facade or Repository in TypeScript"
  - "Replacing an inheritance hierarchy with a discriminated union"
  - "Wiring dependencies in a TS app without a DI container"
---

## Purpose

`subagents/clean-code-developer.md` says to use the well-known patterns and name
them out loud. This file says what each one looks like in TypeScript.

Three questions decide the form of almost every pattern here:

1. **Does it have collaborators or state?** Then it is a small **class**. The constructor
   receives the collaborators, and named methods do the work, exactly as in C# or Python.
2. **Is it a rule over values?** Then it is a plain **function** in a module.
3. **Is it a closed set of shapes?** Then it is a **discriminated union** with an exhaustive
   `switch`, which replaces the patterns that dispatch on type.

TypeScript also permits a fourth form: a function that returns functions, and keeps its state
in a closure. **Do not use it.** The reader must run it in their head to know what exists, and
its type has no name. Keep the name of the pattern in the symbol.

| Pattern | TypeScript form | Notes |
| --- | --- | --- |
| Strategy | A function with a named type, or a `Record` of them | An interface and classes when it has state or several methods |
| Factory | A `createX()` function that chooses an implementation | With one implementation, call `new` |
| Singleton | One instance that the composition root makes | Never a global that a module exports |
| Adapter | A class that `implements` a port | — |
| Facade | A class, or a module of a few functions | — |
| Decorator (GoF) | A class that `implements` a port and receives another one | — |
| Template Method | A function that takes the varying step as a named function | — |
| Command | A discriminated union: data, not a closure | It can be logged, saved, replayed and undone |
| Observer | A class with `subscribe` and `unsubscribe`, or `EventTarget` | — |
| State / Visitor | Discriminated union + exhaustive `switch` | — |
| Builder | An options object; a fluent chain only for query DSLs | — |
| Iterator | A generator function | Never hand-write one |
| Repository | A class that `implements` a port | — |
| DI container | Constructors + a composition root | A container only if the framework has one (Nest, Angular) |

---

## Discriminated unions replace the type-dispatch patterns

Before reaching for State, Visitor, or a class hierarchy, ask whether the thing is
a closed set of shapes. Usually it is, and then this is the whole pattern:

```ts
type PricingRule =
  | { readonly kind: 'flat'; readonly amount: Money }
  | { readonly kind: 'perUnit'; readonly unitPrice: Money }
  | { readonly kind: 'tiered'; readonly tiers: readonly Tier[] };

export function price(rule: PricingRule, lines: readonly OrderLine[]): Money {
  switch (rule.kind) {
    case 'flat':    return rule.amount;
    case 'perUnit': return multiply(rule.unitPrice, totalUnits(lines));
    case 'tiered':  return priceTiered(lines, rule.tiers);
    default:        return assertNever(rule);
  }
}

export function assertNever(value: never): never {
  throw new Error(`Unhandled variant: ${JSON.stringify(value)}`);
}
```

`assertNever` in the default branch is the point: add a variant and **every**
switch that handles the union fails to compile until you update it. No class
hierarchy gives you that. Use this for state machines, AST nodes, events, API
results and UI states.

The class form is right only when each variant carries substantial behaviour *and*
new variants come from other modules — which, in application code, is rare.

---

## Strategy

```ts
// A named function type is what makes it a pattern
export type RetryDelay = (attempt: number) => number;

export const exponentialDelayMs: RetryDelay = (attempt) => BASE_DELAY_MS * BACKOFF_FACTOR ** attempt;
export const fixedDelayMs: RetryDelay = () => BASE_DELAY_MS;
```

A constant that implements a named function type is the one place for a module-level arrow.
If the body needs a second line, write a `function` with the same signature.

**A `Record` of strategies** when the choice comes from data — it is a lookup table
with compile-time completeness:

```ts
const FORMATTERS: Readonly<Record<ExportFormat, ReportFormatter>> = {
  [ExportFormat.CSV]: formatAsCsv,
  [ExportFormat.JSON]: formatAsJson,
  [ExportFormat.PARQUET]: formatAsParquet,
};

const formatReport = FORMATTERS[request.format];   // no switch, no default case to forget
```

The `Record<ExportFormat, ...>` type makes a missing format a compile error.

When a strategy has settings of its own, it is a class behind an interface
(`class TieredPricing implements PricingRule`), not a function that returns a function.

---

## Factory

A function that chooses the implementation. No `class XFactory`, and no factory where
`new X(...)` says it all.

```ts
export function createPaymentGateway(config: GatewayConfig): PaymentGateway {
  switch (config.kind) {
    case 'stripe':  return new StripeGateway(config.apiKey);
    case 'sandbox': return new SandboxGateway();
    default:        return assertNever(config);
  }
}
```

**A factory returns an object with a named type, never a bare function.** A use case with
dependencies is a class:

```ts
// No — you cannot see what it returns, and its type is ReturnType<typeof ...>
export const createChargeInvoice = (deps: ChargeDeps) => async (request: ChargeRequest) => { ... };
export type ChargeInvoice = ReturnType<typeof createChargeInvoice>;

// Yes — the class is its own name and its own type
export class ChargeInvoice {
  constructor(private readonly invoices: InvoiceRepository, private readonly gateway: PaymentGateway) {}

  async execute(request: ChargeRequest): Promise<Receipt> { ... }
}
```

---

## Adapter and Port

The port is an interface declared **where it is consumed**; the adapter is a class that
implements it, and the only place the vendor exists.

```ts
// application/ports/payment_gateway.ts
export interface PaymentGateway {
  /** @throws PaymentDeclinedError if the bank refuses the payment. */
  charge(amount: Money, chargedAt: Date): Promise<Receipt>;
}

// adapters/stripe_gateway.ts — the only module importing 'stripe'
export class StripeGateway implements PaymentGateway {
  private readonly stripe: Stripe;

  constructor(apiKey: string) {
    this.stripe = new Stripe(apiKey);
  }

  async charge(amount: Money, chargedAt: Date): Promise<Receipt> {
    const paymentIntent = await this.stripe.paymentIntents.create(toStripePayment(amount, chargedAt));
    return toReceipt(paymentIntent);
  }
}
```

- `toStripePayment` / `toReceipt` are pure functions in the same module. They are the
  boundary where the wire shape dies. `toReceipt` turns a declined payment of Stripe into a
  `PaymentDeclinedError`: nobody else knows the error codes of the vendor.
- Parse untrusted responses with a schema here (zod). An `interface` over
  `await response.json()` is an assertion, not a check.
- The same shape wraps `fetch`, `localStorage`, `Date`, `crypto`, the filesystem —
  each behind a small port so the domain stays pure.

---

## Facade

A module of a few exported functions, or a class with a few verbs:

```ts
// billing/index.ts — the package's public surface
export type { Invoice, Receipt } from './domain/invoice';
export { Billing } from './billing';
```

`Billing` has `chargeInvoice`, `issueRefund` and `listOverdue`, and hides six collaborators
behind those three verbs. Keep the facade's surface small — a facade that re-exports
everything is a barrel file with ambitions, and it defeats tree-shaking.

---

## Decorator

A class that implements an interface and wraps another object with the same interface.
Cross-cutting behaviour without touching the implementation:

```ts
export class CachedInvoiceRepository implements InvoiceRepository {
  private readonly invoicesById = new Map<InvoiceId, Invoice>();

  constructor(private readonly source: InvoiceRepository) {}

  async get(invoiceId: InvoiceId): Promise<Invoice | undefined> {
    const invoice = this.invoicesById.get(invoiceId) ?? (await this.source.get(invoiceId));
    if (invoice !== undefined) this.invoicesById.set(invoiceId, invoice);
    return invoice;
  }

  async save(invoice: Invoice): Promise<void> {
    await this.source.save(invoice);
    this.invoicesById.set(invoice.id, invoice);
  }
}
```

In the composition root, give each layer its own line and name, instead of
`withRetry(withLogging(withCache(repository)))`:

```ts
const sqlInvoices = new SqlInvoiceRepository(databasePool);
const cachedInvoices = new CachedInvoiceRepository(sqlInvoices);
const invoices = new LoggedInvoiceRepository(cachedInvoices, logger);
```

Caching, retry, logging, metrics and tracing all belong here rather than inside
the adapter, which is how the adapter stays about one thing.

**Do not use TS `@decorator` syntax** for this unless the project is
Nest/Angular/TypeORM and already committed to it. Legacy decorators need
`reflect-metadata`, complicate the build, and hide control flow.

---

## Command

A command is data, so it is a discriminated union:

```ts
export type CartAction =
  | { readonly kind: 'addLine'; readonly line: OrderLine }
  | { readonly kind: 'removeLine'; readonly sku: Sku }
  | { readonly kind: 'applyCoupon'; readonly code: CouponCode };

export function applyCartAction(cart: Cart, action: CartAction): Cart { ... }
```

That is Command plus a pure reducer — serialisable, loggable, undoable, and
testable as a plain function. Redux, Zustand and every event-sourced system are
this pattern with a runtime attached.

---

## Observer

```ts
export type ChargeListener = (receipt: Receipt) => void;

export class ChargeNotifier {
  private readonly listeners = new Set<ChargeListener>();

  subscribe(listener: ChargeListener): void {
    this.listeners.add(listener);
  }

  unsubscribe(listener: ChargeListener): void {
    this.listeners.delete(listener);
  }

  notify(receipt: Receipt): void {
    for (const listener of this.listeners) {
      listener(receipt);
    }
  }
}
```

- `subscribe` and `unsubscribe` are `+=` and `-=` of a C# event. Keep the listener in a
  variable or a field: a new arrow function is a different listener, and it stays subscribed.
- **One class per event, with the event in its name.** A generic emitter with a typed event
  map needs casts and mapped types inside. Take one from a library if you need many events.
- **Each subscription needs its unsubscribe** — without one it is a memory leak with a schedule.
- Prefer the platform (`EventTarget`, `AbortController`/`AbortSignal` for
  cancellation) over your own class when you are in the browser. A framework that asks for a
  cleanup function (`useEffect`, `$effect`) gets a named one.

---

## Repository

```ts
export interface InvoiceRepository {
  get(id: InvoiceId): Promise<Invoice | undefined>;
  save(invoice: Invoice): Promise<void>;
  findOverdue(asOf: Date): Promise<readonly Invoice[]>;
}
```

- Domain-shaped, not table-shaped. `findOverdue(asOf)`, never
  `query(sql, params)`.
- Returns domain types, never ORM entities or driver rows.
- `undefined` for "not found" — not `null`, not a thrown error. The use case that needs the
  invoice throws `InvoiceNotFoundError`.
- An in-memory class backed by a `Map` is the test double. It type-checks
  and refactors, which `vi.mock` does not.

---

## Dependency injection and the composition root

No container. Constructors, called once in one place:

```ts
// src/main.ts — the only module importing both adapters and use cases
const config = parseConfig(process.env);
const clock = new SystemClock();
const invoices = new SqlInvoiceRepository(databasePool);
const gateway = new StripeGateway(config.stripeKey);

const chargeInvoice = new ChargeInvoice(invoices, gateway, clock);

startServer(createRouter(chargeInvoice));
```

- Everything below `main.ts` receives what it needs and constructs nothing global.
- **More than four collaborators** means that the class does several jobs. Split it before
  you hide them in a `deps` object.
- **A route or an event handler calls the method through an arrow**:
  `(request) => chargeInvoice.execute(request)`. Without it, `this` is lost.
- If the framework imposes a container (Nest, Angular), use it — but keep the
  domain free of its decorators, so the rules stay portable and unit-testable.

---

## MVVM / MVC in the frontend

- **Model** — plain `.ts`: types and pure functions. No framework import.
- **View model** — state plus named actions, in the form that the framework expects: a hook
  in React, a class in a `.svelte.ts` module in Svelte, a composable in Vue. Holds no markup.
  A hook is a closure and that is fine. Keep it small, and call functions of the model from it.
- **View** — the component. Renders and wires events. No rules, no `fetch`.

A component calling `fetch` directly has fused all three layers and can only be
tested with a network stub. Put the call behind a port, inject it, and the view
model becomes a plain unit test.

---

## Error handling as a pattern

An operation that cannot do its job throws a named error, as in Python:

```ts
/** The refund is larger than what the customer paid. */
export class RefundTooLargeError extends Error {
  override readonly name = 'RefundTooLargeError';

  constructor(readonly requested: Money, readonly paid: Money) {
    super(`Refund of ${requested.cents} cents, but only ${paid.cents} cents were paid`);
  }
}
```

- **Failure** (validation, a declined payment, an unreachable service) → throw a subclass of
  `Error`. Name it in the `@throws` line of the function, because the signature does not show it.
- **The caller catches only what it can handle**, with `instanceof`, and throws the rest again.
  One handler at the top of the program or the request logs what is left.
- **Nothing found** → `T | undefined`. A search without a result is not a failure.
- **Several normal outcomes** → a union that names them, such as a decision of a rule.
- **No result object with an `error` field, no `Either`**, unless the project already uses it:
  a caller that forgets to look at the field continues with a failure.

---

## Anti-patterns

- A function that returns a function, or an object of functions over a closure, where a class
  would have a name, a type and visible fields.
- `ReturnType<typeof createX>` as the name of a type.
- A class hierarchy where a discriminated union would be exhaustive-checked.
- `class XFactory`, `class XManager`, `class XHelper` with no state — those are
  modules.
- A singleton exported from a module that constructs itself on import — it runs at
  import time, cannot be configured, and cannot be replaced in a test.
- `abstract class` with one implementation.
- A barrel `index.ts` at every folder level: import cycles, slow builds, no
  tree-shaking.
- `@decorator` syntax for cross-cutting concerns in a project that is not already
  a decorator framework.
- A subscription without `unsubscribe` or cleanup.
- `any` at a boundary "for now". It propagates further than you think.
