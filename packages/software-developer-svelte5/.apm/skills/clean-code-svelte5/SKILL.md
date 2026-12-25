---
name: clean-code-svelte5
description: Idiomatic Svelte 5 for the clean-code-developer standard — runes over stores, logic in `.svelte.ts` modules instead of components, typed `$props` interfaces, snippets over slots, `$derived` before `$effect`, effects kept in the component and the loader while the rules stay pure, single-exit derivations, context as dependency injection, semantic HTML and simple CSS, and testing the logic outside the component. Use before writing or refactoring any Svelte 5 component or rune module, or its HTML and CSS.
type: reference
theme: code-craft
best_for:
  - "Writing Svelte 5 components that stay small and testable"
  - "Deciding between $derived, $effect and a plain function"
  - "Moving state and logic out of components into .svelte.ts modules"
---

## Purpose

The language-specific form of `subagents/clean-code-developer.md` for Svelte 5.
**Read `skills/clean-code-typescript/SKILL.md` first** — it governs every `.ts` and
`.svelte.ts` module here; this file covers only what is Svelte-specific.

Svelte 5 with runes. If the codebase still uses `export let`, `$:` and
`on:click`, it is Svelte 4 — match it, and say once that a migration would help.

---

## The architecture: three layers, and the component is the thinnest

This is MVVM, and Svelte 5 gives you a clean file extension for each layer:

| Layer | File | Contains | Tested |
| --- | --- | --- | --- |
| **Model / domain** | `.ts` | Pure functions, types, rules. No Svelte import at all. | Directly, no DOM |
| **View model / state** | `.svelte.ts` | `$state` / `$derived`, the state machine of a feature | Directly, with `$effect.root` |
| **View** | `.svelte` | Markup, styles, event wiring, `{@render}` | Sparingly, at the seam |

```
src/lib/checkout/
  domain/          pricing.ts  cart_rules.ts          # pure, no Svelte
  state/           cart.svelte.ts                     # runes, the view model
  ports/           payment_gateway.ts                 # interfaces
  adapters/        http_payment_gateway.ts
  components/      CartPanel.svelte  CartLine.svelte  # markup only
```

**A component that contains a rule is a rule you cannot unit-test.** Anything
past "render this, call that" belongs one layer down. A `.svelte` file past ~150
lines, or with a function longer than a few lines in its `<script>`, is a
refactor waiting to happen — extract to `.svelte.ts`, not to another component.

---

## Runes

### `$state`

```svelte
<script lang="ts">
  let count = $state(0);
  let filters = $state<Filters>({ status: InvoiceStatus.OPEN, query: '' });
</script>
```

- Deeply reactive by default (it is a Proxy), so `filters.query = 'x'` works.
- **`$state.raw` when the value is replaced wholesale, not mutated** — large
  arrays, fetched payloads, anything you always reassign. It skips the proxy and
  is materially faster.
- **`$state.snapshot(value)` before handing state to anything outside Svelte** —
  `structuredClone`, `JSON.stringify`, a charting library, an IndexedDB write.
  Passing the proxy out is the most common Svelte 5 bug in this list.

### `$derived` — reach for this before `$effect`

```svelte
<script lang="ts">
  let { lines }: Props = $props();

  const subtotal = $derived(sumLines(lines));                 // one expression
  const totals = $derived.by(() => computeTotals(lines, tax)); // multi-statement
</script>
```

`$derived` must be **pure**: no assignment to other state, no I/O, no `fetch`. If
your derivation needs a loop or a branch, that is `$derived.by` wrapping a *pure
function imported from a `.ts` file* — which is then testable on its own.

### `$effect` — the last resort

`$effect` exists to synchronise with something outside Svelte: a canvas, a
third-party widget, a subscription, `document.title`, an analytics call.

**Not for deriving state.** An effect that assigns to state is a `$derived` you
have not written yet, and it costs you a second render pass plus a class of
infinite loops.

```svelte
<!-- No -->
$effect(() => { total = price * quantity; });

<!-- Yes -->
const total = $derived(price * quantity);
```

Rules when you do need one:

- Return a cleanup function. Always, for subscriptions, timers and listeners. If there is nothing
  to clean up, use braces, because Svelte calls whatever function the effect returns.
- Read only what should re-trigger it; wrap the rest in `untrack`.
- Keep the body to a single call into a plain function. `$effect(() => { syncCanvas(canvas, model); })`
  is testable; ten lines of canvas code inside the effect is not.
- `$effect.pre` only when you genuinely need to run before DOM update.
- Effects do not run during SSR — never put logic there that the server needs.

### `$props`

```svelte
<script lang="ts">
  interface Props {
    readonly line: OrderLine;
    readonly compact?: boolean;
    readonly onRemove: (sku: Sku) => void;
    readonly children?: Snippet;
  }

  let { line, compact = false, onRemove, children }: Props = $props();
</script>
```

- **Always a named `Props` interface**, never inline `$props<{...}>()` soup, and
  never `[key: string]: any`. This is the "no untyped bag across a boundary" rule
  at the component boundary.
- Props are read-only. To send something up, take a callback prop (`onRemove`) —
  callbacks are the Svelte 5 idiom; `createEventDispatcher` is deprecated.
- `$bindable()` only where two-way binding is genuinely the simplest thing (form
  inputs, a controlled dialog). Everywhere else, one-way down + callback up.
- Rest props (`...rest`) only on a genuine wrapper component that forwards to an
  element.

### Snippets, not slots

```svelte
{#snippet row(line: OrderLine)}
  <CartLine {line} onRemove={handleRemove} />
{/snippet}

{#each lines as line (line.sku)}{@render row(line)}{/each}
```

Snippets are typed (`import type { Snippet } from 'svelte'`), can take arguments,
and can be passed as props — a typed, composable replacement for slots. They are
also the right tool for removing repetition *inside* one component before you
reach for a whole new file.

**Always key your `{#each}`** with a stable id. An unkeyed each block reuses DOM
nodes across reorders and produces state that belongs to the wrong row.

---

## Shared state: `.svelte.ts` modules

Runes work outside components in any `.svelte.ts` file. This is where feature
state lives — not in a component, and not in a legacy store.

```ts
// checkout/state/cart.svelte.ts
import { describeCheckoutError } from '../domain/checkout_errors';
import { computeTotals } from '../domain/pricing';
import { PaymentDeclinedError } from '../ports/payment_gateway';

export class Cart {
  lines = $state.raw<readonly OrderLine[]>([]);
  status = $state.raw<CheckoutStatus>({ kind: 'idle' });
  readonly totals = $derived(computeTotals(this.lines));

  constructor(
    private readonly gateway: PaymentGateway,
    private readonly clock: Clock,
  ) {}

  addLine(line: OrderLine): void {
    this.lines = [...this.lines, line];
  }

  async checkout(): Promise<void> {
    this.status = { kind: 'submitting' };
    try {
      const receipt = await this.gateway.charge(this.totals.grandTotal, this.clock.now());
      this.status = { kind: 'paid', receipt };
    } catch (error) {
      this.status = { kind: 'failed', message: describeCheckoutError(error) };
      if (!(error instanceof PaymentDeclinedError)) throw error;
    }
  }
}
```

Three things this gets right that the obvious version gets wrong:

1. **Export a class, not module-level state.** Module-level `$state` in
   SvelteKit is shared across every user on the server — a genuine data-leak bug,
   not a style preference. `new Cart(...)` plus context gives you per-session state.
2. **State is a public field, and collaborators are `private readonly`.** No `#lines` with a
   getter that only returns it. TypeScript has no `{ get; private set; }`, so this is a rule for
   people: components read the fields, and only the methods of the class write them. Do not
   destructure an instance: `const { lines } = cart` is a snapshot.
3. **The screen never stays on "submitting".** The gateway throws when it fails, so `checkout`
   sets a state in the `catch` too. It throws unknown errors again, so that they reach the log.

**In markup, call a method through an arrow with braces**:
`onclick={() => { void cart.checkout(); }}`. With `onclick={cart.checkout}`, `this` is the button.
`void` says that nobody waits for the promise.

If a `$derived` field reads a field that the constructor assigns, TypeScript reports
"used before its initialization". Use `$derived.by(() => ...)` there.

Use a class and not a function that returns an object of getters: the class has a name, a type
and visible fields. Declare classes and enums in `.ts` and `.svelte.ts` files: constructor
parameter properties and `enum` do not work in a `<script lang="ts">` without a preprocessor.

The same rule applies to arguments: **passing `count` into a function passes a
number, not a reactive binding.** Pass a getter (`() => count`) when the callee
must track it.

Legacy stores (`writable`, `$store`) still work and are still right for a few
things — RxJS interop, `$app/stores`, anything wanting the store contract. Do not
mix both for the same piece of state.

---

## Dependency injection: context, typed

Context is Svelte's DI container. Type the key so `getContext` is not a
stringly-typed cast:

```ts
// checkout/state/cart_context.ts
import { getContext, setContext } from 'svelte';

const CART_KEY = Symbol('cart');

export function setCart(cart: Cart): Cart {
  return setContext(CART_KEY, cart);
}

export function getCart(): Cart {
  return getContext<Cart>(CART_KEY);
}
```

From Svelte 5.40, one line replaces both functions and the key:
`export const [getCart, setCart] = createContext<Cart>();`.

- **The composition root is the root layout** (`+layout.svelte`) or the app entry:
  it constructs the concrete adapters and calls `setCart(new Cart(gateway, clock))`.
  Everything below just calls `getCart()`.
- `setContext` / `getContext` must run during component initialisation, not in a
  handler or an effect.
- **Components never construct their own dependencies** and never import an
  adapter directly. A component that calls `fetch` has hard-wired itself to one
  backend and made itself untestable.
- In SvelteKit, server data comes from `load` in `+page.ts` / `+page.server.ts` —
  those functions *are* the adapters. Parse the payload into a domain type there
  (zod), so no component holds a raw response.

---

## Effects rise, logic sinks

The three-layer table above *is* this rule, and Svelte 5 names the layers for
you. Effect altitude maps onto file extension: **`.ts` is pure, `.svelte.ts`
holds reactive state, `.svelte` and `+page.server.ts` hold the effects.**

```svelte
<!-- No — a rule, a fetch and a rune all in the component -->
<script lang="ts">
  let lines = $state<OrderLine[]>([]);
  let total = $state(0);

  async function addLine(sku: Sku) {
    const price = await (await fetch(`/api/price/${sku}`)).json();   // effect
    lines.push({ sku, price, quantity: 1 });                         // state
    total = sumLines(lines);                                         // rule
    if (total > FREE_SHIPPING_THRESHOLD) shipping = 0;                      // rule
  }
</script>
```

```ts
// domain/pricing.ts — pure, no Svelte import, testable with no DOM and no runes
export function priceCart(lines: readonly OrderLine[], policy: ShippingPolicy): CartTotals { ... }

// state/cart.svelte.ts — reactive state; derivations are pure calls into the domain
export class Cart {
  lines = $state.raw<readonly OrderLine[]>([]);
  readonly totals = $derived(priceCart(this.lines, SHIPPING_POLICY));    // rule, hoisted call

  constructor(private readonly gateway: PriceGateway) {}

  async addLine(sku: Sku): Promise<void> {                               // the effect lives here
    const price = await this.gateway.priceOf(sku);
    this.lines = [...this.lines, { sku, price, quantity: 1 }];
  }
}
```

- **`$derived` is the pure layer of the reactive system.** It must contain no
  assignment to other state, no `fetch`, no logging — and when it needs more than
  an expression, `$derived.by(() => pureFunction(a, b))`, not a body with logic
  in it.
- **`$effect` is the effect layer, and its body should be one call.**
  `$effect(() => { syncCanvas(canvas, model); })` keeps the drawing rules in a pure
  function you can test; ten lines inside the effect keeps them where nothing can
  reach them. An effect that assigns state is a `$derived` you have not written.
- **Event handlers are the top of the stack in a component.** `onclick` reads the
  event, calls one view-model method, and stops. No rules, no `fetch`, no
  arithmetic in the markup.
- **`load` in `+page.ts` / `+page.server.ts` is the adapter** — the effect
  altitude for server data. Parse there, hand a domain type down, and let nothing
  below it hold a raw response.
- **A rule that reads a rune is not pure.** Domain functions take
  `readonly OrderLine[]` and a policy as arguments; they never import from
  `.svelte.ts`. That is what makes them testable without `$effect.root`.
- **`localStorage`, `document`, `window`, `Date.now()` and analytics calls are
  effects** — and they do not exist during SSR. They belong in `$effect` or in an
  injected port, never in a derivation.

---

## One way out

**Prefer a single `return`.** The TypeScript guide's *One way out* section governs
every `.ts` and `.svelte.ts` file here; two things are Svelte-specific.

**In `$derived.by`, write one exit.** A derivation is an expression that produces
a value — that is the single-exit shape by definition, and a body with four
returns in it is hiding a function that should be in the domain layer.

```ts
// No — four exits inside a derivation
const badge = $derived.by(() => {
  if (!order) return Badge.NONE;
  if (order.status === OrderStatus.PAID) return Badge.PAID;
  if (order.isOverdue) return Badge.OVERDUE;
  return Badge.PENDING;
});

// Yes — the rule is a pure, exhaustive function in the domain; the rune calls it
export function badgeFor(order: Order | undefined): Badge { ... }   // domain/badges.ts

const badge = $derived(badgeFor(order));
```

**In the markup, the single exit is the expression.** `{#if}` / `{:else if}` /
`{:else}` chains and a `$derived` class string say the answer in one place;
building it up across several statements in `<script>` does not. A component
function with several `return`s in it is almost always a domain function that has
not moved yet.

---

## Constants and magic strings

Route paths, query keys, `localStorage` keys, CSS class names, event names and
status codes are all magic strings.

```ts
export const ROUTE = { cart: '/cart', checkout: '/checkout' } as const;
export const STORAGE_KEY = { cart: 'cart.v1' } as const;
```

Prefer a `class:` directive or a `$derived` class string over string concatenation
in the markup, and keep component-scoped `<style>` for anything not from the
design system — Svelte scopes it, so a local class needs no BEM ceremony.

---

## HTML and CSS

These are the rules of the Google HTML/CSS style guide that matter in a component.

```svelte
<!-- No -->
<div id="cartLine" class="cartLine red_text" onclick={removeLine}>
  <img src={line.photoUrl}>
  <span style="font-size: 20px">{line.name}</span>
</div>

<style>
  #cartLine { padding-top: 0px; padding-right: 8px; padding-bottom: 0px; padding-left: 8px; }
  div.red_text { color: #FF0000 !important; }
</style>

<!-- Yes -->
<article class="cart-line" class:sold-out={line.isSoldOut}>
  <img src={line.photoUrl} alt={line.photoDescription} />
  <h3 class="product-name">{line.name}</h3>
  <button type="button" onclick={removeLine}>Remove</button>
</article>

<style>
  .cart-line {
    padding: 0 8px;
  }

  .product-name {
    font-size: 1.25rem;
  }

  .sold-out {
    color: #f00;
  }
</style>
```

- **Use each element for its purpose.** A `<button>` does something, an `<a href>` goes
  somewhere, `<h1>` to `<h6>` are headings, `<ul>` is a list. Then the keyboard and the screen
  reader work without more code. A `<div>` with `onclick` has none of that.
- **Each `<img>` has an `alt`** that says what it shows, and `alt=""` if it is only decoration.
  Videos have captions.
- **A class name says what the element is for, not how it looks**: `sold-out`, not `red-text`.
  Lower case, words with a hyphen, short but not cryptic: `nav` and `author`, not `atr`.
- **Style by class only.** No `#id` selectors, no element name in front of a class
  (`.error`, not `div.error`), no `!important`, no `style="..."` for something that is not
  calculated.
- **An `id` only if something must point to it** (`for`, `aria-describedby`). Take it from
  `$props.id()`, so that two copies of the component do not have the same one. A fixed `id` has a
  hyphen, `user-profile`, because the browser makes a global variable of `userProfile`.
- **Short values**: shorthand properties (`padding: 0 8px`), no unit after `0`, a zero in front
  of `0.8em`, and three-digit colours if possible (`#ebc`).
- **Lower case and double quotes** in HTML, and `https:` for each external file.
- Not used here: Google also permits you to leave out optional end tags. Write them.

---

## Tests

vitest, with `vitest-browser-svelte` (or `@testing-library/svelte`) for the few
component tests. **Additive only** — never edit an existing test to make your
change pass.

**The point of the three-layer split is that most tests need no component:**

```ts
// domain — plain vitest, no Svelte at all
it('applies the bulk discount above the threshold', () => {
  expect(computeTotals(linesOf(12))).toEqual({ grandTotal: money(96), discount: money(24) });
});

// .svelte.ts — runes outside a component need an effect root
it('moves to submitting while the gateway is in flight', async () => {
  const cleanup = $effect.root(() => {
    const cart = new Cart(fakeGateway, fixedClock);
    cart.addLine(line);
    void cart.checkout();
    expect(cart.status.kind).toBe('submitting');
  });
  cleanup();
});
```

- Rune tests must live in a `.svelte.test.ts` file so the compiler processes the
  runes.
- `flushSync()` when you need to observe an effect synchronously.
- **Component tests assert rendering and wiring only** — "the remove button calls
  `onRemove` with the sku", "the empty state renders when there are no lines".
  Business assertions belong one layer down.
- Fake the port objects you inject through context; never mock `fetch` or a module
  path.

---

## Tooling

```bash
svelte-check --tsconfig ./tsconfig.json
eslint . --fix
prettier --write .
vitest run
```

- `.prettierrc` has `"singleQuote": true` and `prettier-plugin-svelte`: single quotes in the
  script, double quotes in the markup.
- `lang="ts"` on every `<script>`, and `svelte-check` in CI — it type-checks the
  markup, which `tsc` alone does not.
- `eslint-plugin-svelte` with `svelte/valid-compile`, plus the a11y warnings left
  **on**: Svelte's accessibility warnings are free review comments and should not
  be suppressed casually.
- Suppress narrowly, in place, with a reason:
  `<!-- svelte-ignore a11y_click_events_have_key_events -- <why> -->`.

---

## Svelte-5-specific traps

- **Destructuring `$state` loses reactivity.** `const { query } = filters` gives
  you a snapshot value. Read `filters.query` at the point of use.
- **Passing state to a function passes the value.** Pass `() => count` if the
  callee must react to it.
- **Exporting a reassigned `let` from a `.svelte.ts` module does not work** — the
  binding is not live to importers. Export a getter or an object.
- **Module-level `$state` in SvelteKit is shared across server requests.** Use a
  class + context. This is a security bug, not a style issue.
- **`$effect` that writes state it also reads** loops. If you meant a derivation,
  write `$derived`.
- **Proxies escaping into non-Svelte code** — `$state.snapshot` first, or use
  `$state.raw`.
- **`$effect` does not run on the server**, and neither does anything in
  `onMount`. Nothing the initial render depends on may live there.
- **`window` / `document` at module top level breaks SSR.** Guard with
  `browser` from `$app/environment`, or move it into an effect.
- **Unkeyed `{#each}`** reusing DOM across reorders.
- **`on:click` is Svelte 4.** Svelte 5 uses the plain attribute `onclick`.
- **`createEventDispatcher` is deprecated** — use callback props.
- **`bind:` overuse** turns a one-way data flow into a graph nobody can trace.
  One-way down, callback up, `$bindable` only where it truly reads better.
