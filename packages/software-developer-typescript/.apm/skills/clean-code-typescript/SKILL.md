---
name: clean-code-typescript
description: How to write TypeScript that reads like clear Python or C# — full descriptive names, flat control flow with named steps instead of nested closures and lambdas, classes with constructor injection, strict types with no `any`, no casts and no `!`, enums and discriminated unions, parsing at the boundary with zod, pure rules under a thin async shell, single-exit functions, ESLint rules that enforce all of it, and strict tsconfig. Use before writing, refactoring or reviewing any TypeScript or JavaScript, and when TypeScript code is hard to read, badly named, spaghetti, too clever or full of `any`.
type: reference
theme: code-craft
best_for:
  - "Writing new TypeScript modules that a Python or C# developer can read at once"
  - "Untangling nested callbacks, long chains and unclear names"
  - "Replacing `any`, casts, loose object literals and stringly-typed state with checked types"
---

## Purpose

The language-specific form of `subagents/clean-code-developer.md` for TypeScript.
That file states the rules; this one states what they look like in TS, which TS
idioms fight them, and which tools enforce them.

**The target: a developer who knows Python or C#, and little TypeScript, understands
each function on the first read.** Much of the TypeScript in circulation fails that
test: one-letter names, functions that return functions, five chained lambdas, `any`
wherever the types got hard. It is common, and it is not the standard here.

- **Structure comes from Python and C#; spelling comes from the Google TypeScript style
  guide.** Classes with constructors, named methods, plain loops, enums, a type on every
  signature. But `camelCase` functions, no `IInvoice`, no `_field`.
- **Four rules here are stricter than Google**, which permits each of these with care: full names
  also in short functions, no `any`, no function inside a function, a return type everywhere.
- **Simple means easy to read, and one line is often the simplest form.** It stops being
  simple when the reader must decode it. See *One line, or several?*
- This guide wins over the "expressions over loops" default of the agent file.

Assumes TypeScript 5 or later with `strict: true`. If you are writing Svelte components,
read `skills/clean-code-svelte5/SKILL.md` as well — this file governs the `.ts` modules
those components call.

---

## Names

A name says what the value **is in the domain**, in full words. The reader must not
have to find the assignment to learn what a variable holds.

```ts
// No
const d = await getData(u.id);
const res = d.filter((x) => x.st === 'open' && x.amt > lim);
const flag = res.length > 0;
const t = 30;

// Yes
const invoices = await invoiceRepository.findByCustomer(customer.id);
const largeOpenInvoices = invoices.filter(
  (invoice) => invoice.status === InvoiceStatus.OPEN && invoice.amountCents > reviewLimitCents,
);
const needsReview = largeOpenInvoices.length > 0;
const reviewTimeoutSeconds = 30;
```

| Kind | Rule | No | Yes |
| --- | --- | --- | --- |
| Variable | The domain noun | `data`, `result`, `item`, `obj`, `tmp`, `info` | `overdueInvoices`, `chargeOutcome` |
| Callback parameter | The element, in full | `(x) =>`, `(i) =>`, `(acc, cur) =>` | `(invoice) =>`, `(totalCents, line) =>` |
| Function, method | Verb and object | `process()`, `handle()`, `invoiceStuff()` | `calculateLateFee()`, `sendReminder()` |
| Boolean | A question: `is`, `has`, `can`, `should`, `needs` | `flag`, `valid`, `check` | `isOverdue`, `hasDiscount` |
| Quantity | The unit is in the name | `timeout`, `price`, `size` | `timeoutMs`, `priceCents`, `sizeBytes` |
| Collection | Plural noun | `invoiceList`, `arr` | `invoices` |
| Map | `<value>By<key>` | `map`, `lookup`, `cache` | `invoicesById` |
| Type parameter | `T` alone, otherwise `T` + word, as in C# | `<K, V, E>` | `<TKey, TValue>` |
| Class, type, enum | `PascalCase` noun | `invoiceMgr`, `IInvoice` | `Invoice`, `InvoiceStatus` |
| Enum member, module-level constant | `CONSTANT_CASE` | `InvoiceStatus.Paid`, `kLimit` | `InvoiceStatus.PAID`, `MAX_LOGIN_ATTEMPTS` |
| File | `snake_case` | `lateFee.ts`, `late-fee.ts` | `late_fee.ts` |

- **No abbreviations**: `req`, `res`, `ctx`, `cfg`, `btn`, `idx`, `cb`, `fn`, `evt`, `qty`,
  `amt`, `usr`. Write the word. The exceptions are the ones everybody says aloud: `id`,
  `url`, `http`, `json`, `html`, `api`, and `x`/`y`/`z` for coordinates.
- **An acronym is one word**: `loadHttpUrl` and `customerId`, not `loadHTTPURL` or `customerID`.
- **A loop index is `index`, or better `rowIndex`** — and `for (const row of rows)`
  usually removes the need for it.
- **Do not pad.** `currentInvoiceDataObject` is `invoice`. Inside the class `Invoice`, the
  field is `total`, not `invoiceTotal`. One exact word beats three vague ones.
- **If no honest name comes, the code is wrong, not the name.** `processData` is a
  function that does several things: split it until each part has an obvious name.

---

## Flat code: named steps, not nested functions

The most common way for TypeScript to become unreadable is functions inside functions.
Each level adds variables that the reader must hold in mind.

```ts
// No — callbacks in callbacks, a reduce that builds an object, `any` twice.
// It also scans all orders again for each customer.
const proc = (us: any[], os: any[]) =>
  us.filter((u) => u.act).reduce((acc, u) => {
    const t = os.filter((o) => o.uid === u.id).reduce((s, o) => s + o.amt, 0);
    return t > 10000 ? { ...acc, [u.id]: t } : acc;
  }, {} as any);

// Yes — reads from top to bottom, like the Python or C# version
interface CustomerSpend {
  readonly customerId: CustomerId;
  readonly totalCents: number;
}

export function findBigSpenders(
  customers: readonly Customer[],
  orders: readonly Order[],
  minimumSpendCents: number,
): CustomerSpend[] {
  const spendCentsByCustomer = sumOrdersByCustomer(orders);
  const bigSpenders: CustomerSpend[] = [];

  for (const customer of customers) {
    const totalCents = spendCentsByCustomer.get(customer.id) ?? 0;
    if (customer.isActive && totalCents > minimumSpendCents) {
      bigSpenders.push({ customerId: customer.id, totalCents });
    }
  }

  return bigSpenders;
}

function sumOrdersByCustomer(orders: readonly Order[]): Map<CustomerId, number> {
  const spendCentsByCustomer = new Map<CustomerId, number>();

  for (const order of orders) {
    const previousCents = spendCentsByCustomer.get(order.customerId) ?? 0;
    spendCentsByCustomer.set(order.customerId, previousCents + order.amountCents);
  }

  return spendCentsByCustomer;
}
```

**The rules:**

1. **An inline callback is one expression that fits on its line.** If it needs a second
   statement, a branch or its own callback, make it a named function or write a loop.
2. **No function returns a function, and no function declares another one.** State and
   dependencies that a closure would capture are the fields of a class. See *Explicit
   dependencies*.
3. **Named logic is a `function` declaration** at module level, or a method:
   `function priceOrder(...)`, not `const priceOrder = (...) =>`. Arrows are for inline
   callbacks, and for a constant that implements a named function type.
4. **One short `filter` and/or `map` is fine.** It is the comprehension or the LINQ query
   of TypeScript. For more steps, name the intermediate values or write `for...of`.
5. **`reduce` is for a sum, on one line.** To build an object, a `Map` or an array, use a loop.
6. **`async`/`await` only.** No `.then()` chains, and no `await` buried in an expression:
   `const response = await fetch(url);`, then use `response` on the next line.
7. **One idea per line.** No nested ternary, no `condition && doSomething()` as a
   statement, no `!!value`, no assignment inside an expression.
8. **Destructure one level at most**, and do not rename while you destructure. `invoice.total`
   tells the reader where the value came from; a bare `total` does not.
9. **Public first, helpers below, in the order of the calls.** The file reads like an article.

**When a framework needs a closure** — a React hook, an Express route, an event listener —
write the closure and keep its body to one call of a named function. If nobody uses the return
value, give the body braces, so that no value leaks out:
`button.addEventListener('click', () => { cart.removeLine(sku); });`.

### One line, or several?

"Make it one line" means "make it simple". Write one line when a reader understands it on
the first read, from left to right, and it fits the line length of the project.

```ts
// One line is right: each of these says one thing. More lines would only hide it.
const isOverdue = invoice.dueDate < today;
const displayName = customer.nickname ?? customer.fullName;
const openInvoices = invoices.filter((invoice) => invoice.status === InvoiceStatus.OPEN);
const hasFragileLine = order.lines.some((line) => line.isFragile);
const deliveryCents = order.isExpress ? EXPRESS_CENTS : STANDARD_CENTS;
const uniqueTags = [...new Set(tags)];
```

```ts
// No — five lines and a mutable variable for one simple question
let hasFragileLine = false;
for (const line of order.lines) {
  if (line.isFragile) {
    hasFragileLine = true;
  }
}
```

**Too dense: several decisions in one expression.** Name each decision. Each step can then be
one simple line again.

```ts
// No — you must match the "?" and ":" to know what an express order costs
return order.isExpress ? (order.totalCents > 5000 ? 0 : order.lines.some((line) => line.isFragile) ? 1500 : 900) : order.totalCents > 2000 ? 0 : 400;

// Yes
const hasFragileLine = order.lines.some((line) => line.isFragile);
const expressCents = hasFragileLine ? FRAGILE_EXPRESS_CENTS : EXPRESS_CENTS;
const fullPriceCents = order.isExpress ? expressCents : STANDARD_CENTS;
const freeDeliveryFromCents = order.isExpress ? FREE_EXPRESS_FROM_CENTS : FREE_STANDARD_FROM_CENTS;

return order.totalCents > freeDeliveryFromCents ? 0 : fullPriceCents;
```

```ts
// No — the whole algorithm is one chain, and its steps have no names
return Object.entries(rows.reduce((a, r) => ({ ...a, [r.k]: [...(a[r.k] ?? []), r] }), {}))
  .map(([k, v]) => ({ k, n: v.length })).sort((a, b) => b.n - a.n).slice(0, 5);

// Yes — each step has a name, and each helper can be tested
const ticketCounts = countTicketsByCategory(tickets);
const mostFrequentFirst = sortByCountDescending(ticketCounts);
return mostFrequentFirst.slice(0, TOP_CATEGORY_COUNT);
```

**Too long: simple, but past the line length.** If each part is simple, one statement on
several lines is fine, with one step on each line. If it is a condition, name its parts.

```ts
// Yes — one statement, two simple steps, one on each line
const overdueInvoiceNumbers = invoices
  .filter((invoice) => invoice.dueDate < today)
  .map((invoice) => invoice.invoiceNumber);

// No — it runs off the screen
if (customer.isActive && !customer.isBlocked && invoice.status === InvoiceStatus.OPEN && invoice.dueDate < today) {

// Yes — short, and the names say why
const canBeContacted = customer.isActive && !customer.isBlocked;
const isOverdue = invoice.status === InvoiceStatus.OPEN && invoice.dueDate < today;

if (canBeContacted && isOverdue) {
```

**Split the line when** it makes more than one decision, it must be read from the inside out,
it has a callback in a callback, it needs a comment to say what it does, or you would want to
see a value in the middle of it in the debugger. **Do not split it** only because it is short:
a variable that repeats its expression (`const invoiceTotal = invoice.total;`) adds nothing.

`references/untangling-example.md` shows a realistic tangled module and its rewrite, step
by step. Read it when you refactor existing code.

---

## Comments

Names and types say *what*. A comment says what they cannot: why, a unit, a limit, a surprise.

```ts
// No — repeats the code, and will soon be wrong
// Loop over the invoices and send a reminder for each
/** @param invoiceId The invoice id. */

// Yes — the reader cannot know this from the code
// The bank rejects more than 50 payments in one request.
const MAX_PAYMENTS_PER_REQUEST = 50;

/**
 * Cancels the invoice and refunds what was paid. Does nothing if it is already cancelled.
 * @param reason Printed on the credit note, so the customer reads it.
 */
export function cancelInvoice(invoice: Invoice, reason: string): CancelledInvoice { ... }
```

- **A comment that names a block of code is the name of a function.** Extract it.
- **`/** ... */` is for the person who calls the code**; `//` is for the person who changes it.
  Each exported function, class, type and constant has the first one. Begin with a verb in the
  third person ("Cancels"), and say what the name and the types cannot: when to use it, limits,
  side effects, the errors that it throws. No types in it: TypeScript has them. The examples in
  this guide leave it out to stay short; `references/untangling-example.md` has it.
- **A bare `true` or number in a call needs a name.** Not `exportReport(report, true, 3)` but
  `exportReport(report, { includeDrafts: true, retryCount: 3 })`, or an enum.

---

## The type system is the linter

Most of the agent's rules are free in TypeScript if the compiler is configured to
care. Start here — a lax `tsconfig.json` makes every other rule in this file
advisory.

```jsonc
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,      // arr[i] is T | undefined, which is the truth
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true
  }
}
```

`noUncheckedIndexedAccess` is the one people disable and should not: array and
record access genuinely can be `undefined`, and every bug it surfaces is real.

---

## No `any`, no silent casts, no silent `!`

`any` turns off the type checker, silently, for everything that the value touches. `as` and
`!` do the same for one expression: they tell the compiler to stop checking. **When a type is
hard to write, that is the design talking. Find the cause in this table.**

| You want `any` or a cast because… | Do this |
| --- | --- |
| `JSON.parse` and `response.json()` return `any` | Annotate the variable as `unknown`, then parse it with a schema |
| The value in `catch` has no type | It is `unknown`. Narrow it: `if (error instanceof HttpError)` |
| The library has no types | Declare the few functions that you use in a `.d.ts` file, and wrap them in one adapter |
| "It is some object" | Name it: an `interface` with its fields |
| "It is some function" | Name it: `type PricingRule = (line: OrderLine) => Money`. Never `Function` |
| It works for many types | A generic: `function firstOf<T>(values: readonly T[]): T \| undefined` |
| The shape has variants | A discriminated union, and a `switch` on `kind` |
| The keys are not known | `Map<Sku, Price>` or `Record<string, Price>`, with a real value type |
| `invoice!.total`: "it is never undefined" | Handle `undefined`, or throw an error that says what was missing |
| `{} as Invoice`, to fill in later | Compute the values first, then build the complete object once |
| `event.target as HTMLInputElement` | `if (event.target instanceof HTMLInputElement)` |
| A test needs a partial object | A builder function with defaults: `makeInvoice({ total })` |

```ts
// No — compiles, and fails far away from here when the API changes
async function loadUser(id: any): Promise<any> {
  const res = await fetch('/api/users/' + id);
  return (await res.json()) as User;
}

// Yes — the types are true, because something checked them
const userResponseSchema = z.object({ id: z.string(), display_name: z.string() });

async function loadUser(userId: UserId): Promise<User> {
  const response = await fetch(`${USERS_URL}/${userId}`);
  const body: unknown = await response.json();
  const userResponse = userResponseSchema.parse(body);
  return { id: userId, displayName: userResponse.display_name };
}
```

- **Every function has parameter types and a return type**, exported or not. It is the
  contract, and it puts the error in the function that is wrong. Inline callbacks are the
  exception: the compiler knows their types.
- **`Invoice[]` for a simple element type, `Array<Invoice | undefined>` for a longer one**, and the
  same with `readonly Invoice[]` and `ReadonlyArray<...>`.
- **Let the compiler infer local variables.** `const total = sumLines(lines);` needs no
  annotation. An empty collection does: `const overdue: Invoice[] = [];`.
- **Check at runtime instead of `as` or `!`.** Use `instanceof`, compare with `undefined`, or
  write a type predicate that really checks the value: `function isSku(text: string): text is Sku`.
  `as const` is always fine.
- **If a check is impossible, the cast needs its reason in a comment**, next to the lint
  suppression: `// eslint-disable-next-line <rule> -- the canvas exists: index.html declares it`.
  If you cannot write that sentence, you do not know that the cast is safe.
- **Annotate an object literal where you write it**: `const policy: LateFeePolicy = { ... };`.
  The error is then on the wrong field, and not in a call far away.
- **A type parameter that only the return type uses is a hidden cast.** `readJson<T>(path): T`
  checks nothing. Return `unknown` and parse it.
- **No `| undefined` inside a type alias.** Write `Invoice | undefined` where the value can be
  absent, so that the reader sees it there.
- **Keep types as simple as the code.** `Partial`, `Pick`, `Omit` and `Readonly` are fine, but
  a small `interface` with its fields is easier to read, and "rename" and "find references" work.
  Conditional types, `infer`, recursive mapped types and template-literal types belong in
  libraries. In application code, write the two interfaces out.

---

## Typed containers, not loose objects

| Need | Use |
| --- | --- |
| Immutable value object (a `record`, a frozen dataclass) | `interface` with `readonly` fields |
| A closed set of shapes | Discriminated union on a literal `kind` field |
| A distinguishable primitive (ids, units) | Branded type |
| Contract a class implements | `interface`, with methods |
| Genuine key→value collection, unknown keys | `Record<K, V>` / `Map` — legitimate |

```ts
// No — an unnamed, uncheckable contract in both directions
function priceOrder(order: any, opts?: Record<string, unknown>): number;

// Yes
type Sku = string & { readonly __brand: 'Sku' };

function isSku(text: string): text is Sku {     // a type predicate: no cast necessary
  return SKU_PATTERN.test(text);
}

export function parseSku(text: string): Sku {
  if (!isSku(text)) throw new InvalidSkuError(text);
  return text;
}

interface OrderLine {
  readonly sku: Sku;
  readonly quantity: number;
  readonly unitPrice: Money;
}

interface PricingOptions {
  readonly currency: Currency;
  readonly includeTax: boolean;
}

function priceOrder(lines: readonly OrderLine[], options: PricingOptions): Money;
```

- **`readonly` on every field and array** you do not intend to mutate. It is the
  cheapest correctness win in the language.
- **Brand your ids.** `UserId` and `OrderId` as bare `string` are the same type, so
  `transfer(orderId, userId)` compiles. Branded, it does not.
- **Discriminated unions instead of optional-field soup.** Not
  `{ status: string; error?: string; value?: T }` — three impossible states — but:

```ts
type LoadState<T> =
  | { readonly kind: 'idle' }
  | { readonly kind: 'loading' }
  | { readonly kind: 'loaded'; readonly value: T }
  | { readonly kind: 'failed'; readonly error: LoadError };
```

  A `switch` on `kind` is then exhaustive-checked, which is the Strategy pattern
  with compiler support.

- **Parse at the boundary.** External JSON becomes a domain type in the adapter, as in
  `loadUser` above, and nothing downstream sees the raw payload. Without a runtime parse,
  an interface over `await response.json()` is a *claim*, not a check — the most common
  source of `undefined is not a function` in typed code.

---

## Constants and closed sets

```ts
// No
if (user.role === 'admin' && attempts > 3) lockFor(30_000);

// Yes
export enum Role {
  ADMIN = 'admin',
  VIEWER = 'viewer',
}

const MAX_LOGIN_ATTEMPTS = 3;
const LOCKOUT_MS = 30_000;

if (user.role === Role.ADMIN && failedAttempts > MAX_LOGIN_ATTEMPTS) {
  lockFor(LOCKOUT_MS);
}
```

- **A closed set of plain values is a string `enum`**, as in C# or Python's `StrEnum`. The members
  are `CONSTANT_CASE`, as in Python. Give
  each member its string: a numeric enum logs as `2` and accepts numbers that it does not have.
- **Variants that carry different fields are a discriminated union**, with a literal `kind`.
  The compiler checks those literals, so they are not magic strings.
- **Never `const enum`** — it breaks under `isolatedModules` and bundlers.
- **Look for `erasableSyntaxOnly` in the tsconfig first**, and for Node running `.ts` files
  directly. Both reject `enum` and constructor parameter properties. There, use a named union,
  `type Role = 'admin' | 'viewer'`, and write the fields and their assignments out. If the
  project already uses `as const` maps, follow it.
- Constants live in the module that owns them. A project-wide `constants.ts` that
  everything imports becomes a god module and a bundling hazard.

---

## Ports, and the domain that does not import the framework

Interfaces are the ports. Keep them narrow and defined by the *consumer*, not the
implementation.

```ts
// application/ports.ts — declared where it is used
export interface Clock { now(): Date }
export interface InvoiceRepository {
  get(id: InvoiceId): Promise<Invoice | undefined>;
  save(invoice: Invoice): Promise<void>;
}
```

`domain/` and `application/` import no framework, no `fetch`, no `node:fs`, no ORM
client. Enforce it rather than hoping:

```jsonc
// eslint.config.js — import/no-restricted-paths
{ "target": "./src/domain", "from": "./src/adapters" }
```

---

## Explicit dependencies

**A use case, an adapter or anything else with collaborators is a class. The constructor
receives the collaborators, and the methods receive the data.** It is the form that a C# or
Python developer expects, "go to definition" works, and each dependency has a name and a type.

```ts
// No — the module reaches for two globals; untestable without stubbing the world
export async function chargeInvoice(id: InvoiceId): Promise<Receipt> {
  const invoice = await db.invoices.find(id);
  return stripe.charge(invoice.total, { at: new Date() });
}

// No — a function that returns a function; the dependencies are hidden in a closure
export const makeChargeInvoice = (deps: Deps) => async (req: ChargeRequest) => { ... };

// Yes
export class ChargeInvoice {
  constructor(
    private readonly invoices: InvoiceRepository,
    private readonly gateway: PaymentGateway,
    private readonly clock: Clock,
  ) {}

  async execute(request: ChargeRequest): Promise<Receipt> {
    const invoice = await this.invoices.get(request.invoiceId);
    if (invoice === undefined) throw new InvoiceNotFoundError(request.invoiceId);

    return this.gateway.charge(invoice.total, this.clock.now());
  }
}
```

- **Not everything is a class.** A rule with no collaborators is a plain exported
  `function` in a module, as in Python. No classes with only `static` methods, and no
  `XManager` or `XHelper`.
- **Collaborators are `private readonly`.** Not `#gateway`, and not `_gateway`. State that others
  read is a public field, `readonly` if possible: a getter that only returns a private field adds
  nothing. No inheritance to share code: pass a collaborator.
- **Ambient globals get one reference each.** `Date.now()`, `Math.random()`,
  `crypto.randomUUID()`, `process.env`, `localStorage`, `window`, `fetch` — each
  behind a port, injected. A pure function takes `now: Date` as a parameter.
- **`process.env` is read once**, validated (zod) into a `readonly` config object, and
  passed down. Not `process.env.X ?? 'default'` scattered across twelve modules.
- **Composition root**: `src/main.ts` builds the concrete adapters with `new` and wires
  them. It is the only module that imports both an adapter and a use case.
- **No module-level side effects.** A module that opens a connection, starts a timer or
  reads config at import time makes every consumer untestable and every import order
  significant. Export a class; construct it in the composition root.

---

## Pure logic, explicit failure

- **Pure does not mean clever.** A function that takes values, uses a loop with a local
  accumulator and returns a new value is pure. Prefer it to a dense pipeline.
- Return new objects: `{ ...invoice, status: InvoiceStatus.PAID }`, never `invoice.status =`.
- `readonly T[]` in parameters; return the concrete array.
- **An operation that cannot do its job throws.** Do not return `{ kind: 'failed', error }` or an
  object with an `error` property. See *Exceptions*. A query that finds nothing is not a failure:
  it returns `T | undefined`.
- **A discriminated union is for outcomes that are all normal**, and that the caller handles
  one by one: `LateFeeDecision` below, or the states of a screen.
- Exhaustive switches with an `assertNever(value: never)` default — the compiler then
  tells you every place to update when a variant is added.
- **No fp-ts, `pipe(...)`, currying, point-free style or `Either` monad** unless the
  project already uses them.

### Exceptions

```ts
/** The bank refused the payment. The customer can try again with another card. */
export class PaymentDeclinedError extends Error {
  override readonly name = 'PaymentDeclinedError';

  constructor(readonly reason: DeclineReason) {
    super(`The bank declined the payment: ${reason}`);
  }
}
```

- **Throw a named subclass of `Error`, with `new`**, never a string. Its fields carry the data
  that the caller needs, so that nobody parses the message.
- **The signature does not show what a function throws, so its `/** ... */` comment does**:
  `@throws PaymentDeclinedError if the bank refuses the card.`
- **Catch it where somebody can do something about it**, with `instanceof`. Throw all other
  errors again. One handler at the top logs them.

```ts
// No — which line can fail? And a mistake in the parsing also looks like "no settings"
try {
  const text = await readFile(settingsPath, 'utf8');
  const settings = parseSettings(text);
  applySettings(settings);
} catch {}

// Yes — only the call that can fail is inside, and only the expected failure is handled
let settingsText = DEFAULT_SETTINGS_TEXT;
try {
  settingsText = await readFile(settingsPath, 'utf8');
} catch (error) {
  if (!isFileNotFound(error)) throw error;
  // No settings file: this is normal on the first start.
}
applySettings(parseSettings(settingsText));
```

- **Keep the `try` block small**, and never leave a `catch` empty without a comment that says why.
- **Add context when you throw again**:
  `throw new SettingsError(settingsPath, { cause: error })`. `cause` keeps the first stack trace.

### Effects rise, logic sinks

```ts
// No — the pricing rule needs a database, a clock and a mailer to run at all
export async function applyLateFee(invoiceId: string): Promise<void> {
  const invoice = await db.invoice.findUnique({ where: { id: invoiceId } });
  if (invoice!.dueDate < new Date()) {
    await db.invoice.update({ where: { id: invoiceId }, data: { fee: ... } });
    await mailer.send(invoice!.customerEmail, lateFeeNotice(invoice!));
  }
}

// Yes — the rule is a pure function over values: no await, no dependencies
export function assessLateFee(
  invoice: Invoice,
  today: Date,
  policy: LateFeePolicy,
): LateFeeDecision { ... }

// ...and a class with no rules in it carries out the decision
export class ChargeOverdueInvoice {
  constructor(
    private readonly invoices: InvoiceRepository,
    private readonly mailer: Mailer,
    private readonly clock: Clock,
  ) {}

  async execute(invoiceId: InvoiceId): Promise<LateFeeDecision> {
    const invoice = await this.invoices.get(invoiceId);
    if (invoice === undefined) throw new InvoiceNotFoundError(invoiceId);

    const decision = assessLateFee(invoice, this.clock.now(), LATE_FEE_POLICY);
    if (decision.kind === 'charged') {
      await this.invoices.save({ ...invoice, fee: decision.fee });
      await this.mailer.send(decision.notice);
    }

    return decision;
  }
}
```

- **`async` is the effect marker; read it as one.** A domain function that must be
  `async` is usually a domain function with I/O in it. Keep the rules synchronous
  and let the `await`s live in the layer above.
- **Return a decision, not `void`.** A `Promise<void>` on a function with rules in
  it is the signature saying "everything interesting happened invisibly". Return a
  discriminated union and let the caller act on it.
- **Where it stops.** A local accumulator, a memoised pure function, and an
  `AbortSignal` passed through an adapter are not what this rule is about.

### One way out

**Prefer a single `return`.** TypeScript's expression forms usually make it
shorter, not longer.

```ts
// No — four exits, and the state write hides between two of them
private shouldTick(): boolean {
  if (this.factory === null || this.world === null) return false;
  if (!this.isPaused) return true;
  if (!this.pendingStep) return false;
  this.pendingStep = false;
  return true;
}

// Yes — one exit; the branches enumerate the cases
private shouldTick(): boolean {
  let shouldTick = true;

  if (this.factory === null || this.world === null) {
    shouldTick = false;
  } else if (this.isPaused) {
    if (!this.pendingStep) {
      shouldTick = false;
    } else {
      this.pendingStep = false;
    }
  }

  return shouldTick;
}
```

- **An exhaustive `switch` over a discriminated union, with `assertNever` in the
  default, is the best form** — every arm returns one value, the compiler proves
  the set is covered, and there is nothing to trace. That counts as one exit.
- **A `const` map or `Record<Kind, T>` lookup beats an `if` ladder** that assigns,
  and a ternary beats a four-line `if`/`else` around a single assignment. Do not
  branch to produce a value the expression already states:
  `const isReady = factory !== null && world !== null;`
- **Use `let` once, `const` everywhere else.** The single result is the one `let`
  in the function; if you need two, you probably have two functions.
- **`.find()`, `.some()` and `.every()` replace the loop you would
  have returned from.** In a hand-written loop, assign and `break`.
- **`throw` is not a return**: raise a failure where you find it. Neither is an early `return` from a type guard
  narrowing at the very top — one guard, before any logic, is tolerable when it
  saves a level of nesting. A ladder of them is not.
- **If avoiding early returns nests past three levels, split the function.**
- **Do not fight `finally`** — it is the cleanup mechanism, not a violation.

---

## Vectorization, TypeScript edition

There is no numpy here, so "vectorize when it's free" mostly means **batch the I/O**:

- One query with `WHERE id IN (...)` instead of a query per id; one `Promise.all`
  over a batched request instead of an awaited loop (the N+1 in both DB and HTTP
  form is the real cost in TS, not CPU).
- `Promise.all` / `Promise.allSettled` for independent async work; a sequential
  `for await` loop only when the work genuinely depends on the previous result.
- Build a `Map` once and look up in the loop, rather than `find()` inside a loop —
  that is the O(n²) that shows up in profiles.
- `TypedArray`s (`Float32Array`, `Uint8Array`) for genuinely numeric bulk data,
  canvas/WebGL buffers, and anything crossing into WASM.

Do not micro-optimise array methods into `for` loops without a profile; in
application-shaped TypeScript the allocation is essentially never the bottleneck.

---

## Layout

```
src/billing/
  domain/         invoice.ts  money.ts  pricing_policy.ts   # types + pure functions
  ports/          payment_gateway.ts  invoice_repository.ts  clock.ts
  adapters/       stripe_gateway.ts  sql_invoice_repository.ts  system_clock.ts
  application/    charge_invoice.ts  issue_refund.ts
  constants.ts
```

- One concept per file; `snake_case` filenames; named exports only. An existing project keeps its
  file names, and a framework decides its own (`+page.ts`). `export default`
  breaks rename-refactoring and makes the import name a per-file opinion.
- **Barrel files (`index.ts`) sparingly** — at most one per package boundary. Deep
  barrels create import cycles and defeat tree-shaking.
- No `utils.ts`, `helpers.ts`, `common.ts`, `types.ts` as a dumping ground. Types
  live next to the code that owns them.
- `import type { … }` for type-only imports (`verbatimModuleSyntax` enforces it).

---

## Tests

vitest (or jest). **Additive only** — never edit an existing test to make your
change pass.

```ts
it('rejects a refund larger than the original amount', () => {
  const invoice = makeInvoice({ total: money(100, Currency.USD) });

  const refundTooMuch = (): Refund => issueRefund(invoice, money(150, Currency.USD));

  expect(refundTooMuch).toThrow(RefundTooLargeError);
});
```

- Name the behaviour in the `it`, arrange / act / assert with blank lines.
- `it.each` for the same behaviour across inputs.
- **Fakes over mocks**: a small class that `implements` the port type-checks
  and refactors; `vi.mock` of a module path does neither. Never mock a library you
  do not own — put an adapter in front of it and fake the adapter.
- Never fake timers or patch `Date` when you could inject a `Clock`.
- Test the exported contract, not internals. If something is hard to reach, it
  wants to be its own module.
- Type-level tests (`expectTypeOf`) for a non-obvious generic are cheap and prevent
  silent inference regressions.

---

## Tooling

```bash
tsc --noEmit
eslint . --fix
prettier --write .
vitest run
```

- **Single quotes** for text, and a template literal to put values into it. Prettier uses double
  quotes if you do not tell it: `{ "singleQuote": true }` in `.prettierrc`. An existing
  configuration stays as it is.
- **`assets/eslint.config.mjs` enforces this guide**: short names, casing, nested callbacks, functions
  that return functions, nested ternaries, `any`, casts, `!`, missing return types and
  floating promises. Copy it into a new project. In a project that has a configuration,
  propose the missing rules; do not change the configuration or add packages without a yes.
- `typescript-eslint` reads types through the TypeScript JavaScript API. Before you upgrade
  `typescript`, look at the range that it supports (8.77 supports versions below 6.1).
- Useful additions: `import/no-cycle` and `import/no-restricted-paths`
  (`eslint-plugin-import`), `unicorn/filename-case`, and `jsdoc/require-jsdoc` with `publicOnly`.
- Suppress narrowly and with a reason:
  `// eslint-disable-next-line @typescript-eslint/no-unsafe-assignment -- <why>`.
  Never a file-level disable, and never `@ts-ignore`, `@ts-expect-error` or `@ts-nocheck`: they
  hide each error on the line, also the next one. Only a test that passes a wrong type on
  purpose may use `@ts-expect-error`, with a reason.

---

## TypeScript-specific traps

- **Structural typing means excess properties pass** once through a variable. An
  interface is not a validator.
- **Two `interface` declarations with the same name in one scope merge**, silently.
  Use `interface` for object shapes and contracts, and `type` for unions and function types.
- **`readonly` is compile-time only** — it does not freeze anything at runtime.
- **`??` vs `||`**: `||` treats `0` and `''` as missing. Almost always `??`.
- **Floating promises and `forEach` with an async callback** — `forEach` ignores
  the returned promise entirely. Use `for...of` with `await`, or `Promise.all(map())`.
- **A function passed by name receives all the arguments of the callback.**
  `['10', '10', '10'].map(parseInt)` gives `[10, NaN, 2]`, because `parseInt` also receives the
  index. Write `.map((text) => Number(text))`. Passing your own function by name is fine if it
  has one parameter and exists for this purpose.
- **Text to number**: `Number(text)`, and then check `Number.isFinite`. `parseInt` and
  `parseFloat` accept `'12abc'`, and `+text` is easy to miss. `Number('')` is `0`, so check for
  an empty text first.
- **`for...in` over an array gives the indices, as strings.** Use `for...of`, and
  `Object.entries()` for an object.
- **To remove an event listener you need the same function again.** Here an arrow function in a
  `private readonly` field is correct: `private readonly closeOnEscape = (event: KeyboardEvent): void => { ... };`.
- **A field that only the constructor uses is a local variable** of the constructor.
- **`this` is lost when you pass a method as a value**, unlike in Python and C#. Not
  `router.post('/charge', chargeInvoice.execute)` but
  `(request) => chargeInvoice.execute(request)`. The `unbound-method` lint rule finds it.

---

## Read it again before you report done

Read the diff as a developer who opens the file for the first time and thinks in Python or C#.

- Read only the names, without the bodies. Do they tell the story? Search the diff for
  one-letter names, abbreviations, `data`, `result`, `item`, `handle` and `process`.
- Is there a callback with more than one expression, a function inside a function, or a
  chain of more than two calls? Give the steps names.
- Search for `any`, ` as `, `!.`, `Function` and `@ts-`. Only `as const`, import aliases and casts
  with a written reason stay.
- Does each exported name have a `/** ... */` comment that says something new?
- Does each comment say something that the code cannot?
- Can you say what each function does in one sentence, without "and"?
